"""Validate semantic packet provenance and compare recorded judgments; no semantic inference."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import sys


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


HERE = Path(__file__).resolve().parent
P = module("semantic_preparation", HERE / "prepare.py")
V = module("recorded_trial_comparison", HERE.parent / "workflow/verify_trials.py")
io = P.io
LOADED_TOOLS = {str(p): io.sha(p.read_bytes()) for p in [Path(__file__), Path(P.__file__), Path(V.__file__), Path(io.__file__)]}


def check_tools():
    io.require(all(io.sha(Path(p).read_bytes()) == value for p, value in LOADED_TOOLS.items()), "Comparison tooling changed after import")


def bundle(root):
    """Reconstruct the expected prepared contract from pinned source, never its scores."""
    check_tools()
    root = Path(root).resolve(strict=True)
    raw = {name: io.read(root / name) for name in (
        "dataset.json", "registry.json", "key.json", "reviewer-manifest.json", "contract.json", "preparation.json")}
    values = {name: io.parse(value) for name, value in raw.items()}
    data = P.validate(values["dataset.json"])
    P.registered(data, raw["dataset.json"], values["registry.json"])
    key, contract, seal = values["key.json"], values["contract.json"], values["preparation.json"]
    io.require(isinstance(key, dict) and set(key) == {"mapping", "datasetSha256", "expected"}, "Invalid private key shape")
    io.require(key["datasetSha256"] == io.sha(raw["dataset.json"]) and
               key["expected"] == {c["id"]: c["expected"] for c in data["cases"]}, "Private key differs from dataset")
    manifest, expected, _, files = P.materials(data, key["mapping"])
    expected.update(datasetSha256=io.sha(raw["dataset.json"]), registrySha256=io.sha(raw["registry.json"]),
                    preparerSha256=LOADED_TOOLS[str(Path(P.__file__))], inputHelperSha256=LOADED_TOOLS[str(Path(io.__file__))],
                    reviewerManifestSha256=io.sha(raw["reviewer-manifest.json"]))
    io.require(values["reviewer-manifest.json"] == manifest, "Reviewer manifest profile/stage/applicability/content mismatch")
    io.require(contract == expected, "Prepared contract/bindings mismatch; legacy records need fresh preparation")
    expected_seal = {"schemaVersion": P.POLICY, "state": "prepared_not_reviewed",
                     "contractSha256": io.sha(raw["contract.json"]), "reviewerManifestSha256": io.sha(raw["reviewer-manifest.json"]),
                     "keySha256": io.sha(raw["key.json"]), "datasetSha256": io.sha(raw["dataset.json"]), "registrySha256": io.sha(raw["registry.json"])}
    io.require(seal == expected_seal, "Missing/changed final preparation seal")
    for relative, content in files.items():
        io.require(io.read(io.local(root, "packet/" + relative)) == content, "Prepared source/candidate differs from dataset")
    return root, contract, {name: io.sha(value) for name, value in raw.items()}


def normalize_pair_quotes(observation):
    """Lossless representation conversion, never a change to review judgments."""
    io.require(isinstance(observation, dict), "Review must be an object")
    normalized = copy.deepcopy(observation)
    pairs = normalized.get("pairs", [])
    io.require(isinstance(pairs, list), "Review pairs must be a list")
    changes = []
    for pair in pairs:
        io.require(isinstance(pair, dict), "Invalid pair observation")
        quotes = pair.get("quotes")
        io.require(isinstance(quotes, list) and len(quotes) == 2, "Each pair requires two quotations in left/right order")
        for index, side in enumerate(("left", "right")):
            quote = quotes[index]
            if isinstance(quote, dict):
                keys = set(quote)
                io.require(keys in ({"id", "quote"}, {"case", "quote"}), "Labelled pair quotes require exactly id/quote or case/quote")
                identity = "id" if "id" in quote else "case"
                io.require(isinstance(pair.get(side), str) and quote[identity] == pair[side], "Pair quote label does not match its left/right case")
                io.text(quote["quote"])
                quotes[index] = quote["quote"]
                changes.append({"left": pair["left"], "right": pair["right"], "side": side,
                                "from": identity + "_quote_object", "to": "string", "case": pair[side]})
            else:
                io.text(quote)
    return normalized, changes


def assess(root, observation, reviewer_packet):
    root, contract, fingerprints = bundle(root)
    receiver = Path(reviewer_packet).resolve(strict=True)
    received_raw = io.read(receiver / "manifest.json")
    io.require(io.sha(received_raw) == contract["reviewerManifestSha256"] and
               observation.get("reviewerManifestSha256") == contract["reviewerManifestSha256"],
               "Received/review-declared manifest differs from prepared packet")
    received = io.parse(received_raw)
    for row in received["cases"]:
        for role in ("source", "candidate"):
            io.require(io.sha(io.read(io.local(receiver, row[role]))) == row[role + "Sha256"], "Received source/candidate changed")
    normalized, changes = normalize_pair_quotes(observation)
    result = V.assess(root, contract, normalized)
    for row in observation["cases"]:
        expected = contract["cases"][row["id"]]
        allowed = set(expected["requiredCriteria"] + expected["allowedAdditionalCriteria"])
        found = [finding.get("criterion") for finding in row.get("findings", [])]
        io.require(all(isinstance(c, str) for c in found) and len(set(found)) == len(found), "Duplicate/invalid finding criterion")
        for criterion in found:
            scope = expected["assessment"].get(criterion)
            if scope is None or not scope["applicable"] or criterion not in allowed:
                result["failures"].append({"id": row["id"], "field": "unexpected_finding_requires_adjudication", "criterion": criterion})
    result["status"] = "fail" if result["failures"] else "pass"
    result.update(kind="recorded_semantic_calibration_comparison", oracleStatus=contract["oracleStatus"],
                  semanticAccuracy="not_established", independence="not_authenticated", approval="not_granted",
                  nativeExecution="not_run", datasetId=contract["datasetId"], datasetVersion=contract["datasetVersion"],
                  preparedInputSha256=fingerprints, reviewerPacketManifestSha256=io.sha(received_raw),
                  evidenceNormalization={"pairQuoteConversions": changes, "semanticFieldsChanged": False,
                                         "originalObservationModified": False},
                  verifierSha256=LOADED_TOOLS[str(Path(__file__))])
    check_tools()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True, help="Private custodian directory")
    parser.add_argument("--observations", required=True, help="Frozen review relative to run")
    parser.add_argument("--reviewer-packet", type=Path, required=True, help="Frozen actual received reviewer packet")
    parser.add_argument("--output", required=True, help="Fresh JSON result relative to run")
    args = parser.parse_args()
    try:
        root = args.run.resolve(strict=True)
        observed = io.read(io.local(root, args.observations))
        result = assess(root, io.parse(observed), args.reviewer_packet)
        result.update(observationsSha256=io.sha(observed), snapshotState="complete")
        output = io.local(root, args.output)
        pending = output.with_name(output.name + ".pending")
        io.require(not output.exists() and not pending.exists(), "Use a fresh result filename")
        P.save(pending, result)
        pending.rename(output)
        print(json.dumps({"status": result["status"], "semanticAccuracy": "not_established"}))
        return 0 if result["status"] == "pass" else 1
    except (ValueError, OSError, UnicodeError, TypeError, KeyError, AttributeError, RecursionError, OverflowError) as exc:
        print(f"Semantic record comparison blocked: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
