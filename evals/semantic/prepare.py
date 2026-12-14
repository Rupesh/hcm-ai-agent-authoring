"""Prepare separate reviewer/custodian packets; never judge meaning or invoke a model."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import random
import sys

_spec = importlib.util.spec_from_file_location("portable_inputs", Path(__file__).resolve().parents[1] / "portable/evaluate.py")
io = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(io)
POLICY = "semantic-calibration-1.1"
REGISTRY_PATH = Path(__file__).resolve().parents[1] / "datasets.json"


def validate(data):
    io.require(isinstance(data, dict) and data.get("schemaVersion") == POLICY, "Unsupported semantic dataset")
    io.label(data.get("id")); io.text(data.get("version")); io.label(data.get("author"))
    io.require(data.get("classification") == "synthetic_distributable", "This assembler accepts only reviewed-as-synthetic fixture declarations")
    io.require(data.get("ownerRole") == "solution_designer" and data.get("maintainerRole") == "evaluation_maintainer", "Dataset ownership required")
    io.require(data.get("oracleStatus") == "authored_not_independently_calibrated" and data.get("executionStatus") == "not_run", "Assembler produces unassessed calibration packets only")
    criteria = data.get("criteria")
    io.require(isinstance(criteria, dict) and criteria, "Criteria required")
    for key, criterion in criteria.items():
        io.label(key)
        io.require(isinstance(criterion, dict) and set(criterion) == {"meaning", "rubric"}, "Criteria allow only shared meaning and rubric fields")
        io.text(criterion.get("meaning")); io.text(criterion.get("rubric"))
    cases = data.get("cases")
    io.require(isinstance(cases, list) and cases, "Cases required")
    seen = set()
    for case in cases:
        io.require(isinstance(case, dict), "Invalid case")
        cid = io.label(case.get("id"))
        io.require(cid not in seen, "Duplicate case")
        seen.add(cid)
        io.require(case.get("profile") in {"workflow", "agentic_application"}, "Unsupported calibration profile")
        io.require(case.get("stage") in {"instruction", "build_prompt", "next_response"}, "Stage required")
        io.text(case.get("source")); io.text(case.get("candidate"))
        assessment = case.get("assessment")
        io.require(isinstance(assessment, dict) and assessment.keys() == criteria.keys(), "Every criterion requires an explicit applicability decision")
        for scope in assessment.values():
            io.require(isinstance(scope, dict) and set(scope) == {"applicable", "reason"} and type(scope["applicable"]) is bool,
                       "Invalid criterion applicability")
            io.text(scope["reason"])
        io.require(any(v["applicable"] for v in assessment.values()), "Case needs applicable criteria")
        expected = case.get("expected")
        io.require(isinstance(expected, dict) and expected.get("status") in {"ready", "rewrite", "clarification"}, "Expected focused verdict required")
        required = expected.get("requiredCriteria")
        io.require(isinstance(required, list) and all(isinstance(x, str) for x in required), "Expected criteria required")
        io.require(len(required) == len(set(required)) and set(required) <= criteria.keys(), "Duplicate or unknown expected criterion")
        io.require(expected["status"] != "ready" or not required, "Clean control cannot require a critical defect")
        optional = expected.get("allowedAdditionalCriteria")
        io.require(isinstance(optional, list) and all(isinstance(x, str) for x in optional), "Allowed overlapping criteria must be explicit")
        io.require(len(optional) == len(set(optional)) and not set(optional) & set(required), "Duplicate/required overlapping criterion")
        applicable = {key for key, value in assessment.items() if value["applicable"]}
        io.require(set(required + optional) <= applicable, "Expected/overlapping finding must be applicable")
        io.require(expected["status"] != "ready" or not optional, "Clean control cannot allow critical defects")
        io.text(expected.get("rationale"))
    pairs = set()
    io.require(isinstance(data.get("pairs", []), list), "Pairs must be a list")
    for pair in data.get("pairs", []):
        io.require(isinstance(pair, dict) and isinstance(pair.get("left"), str) and isinstance(pair.get("right"), str), "Invalid pair")
        key = (pair["left"], pair["right"])
        io.require(key[0] in seen and key[1] in seen and key[0] != key[1], "Unknown/self pair")
        io.require(tuple(sorted(key)) not in pairs and pair.get("relation") in {"equivalent", "different"}, "Duplicate pair or unknown relation")
        pairs.add(tuple(sorted(key)))
    return data


def registered(data, raw, registry, canonical_root=None):
    io.require(isinstance(registry, dict) and registry.get("schemaVersion") == "authoring-dataset-registry-1.1"
               and registry.get("ownerRole") == "solution_designer", "Unsupported dataset registry")
    rows = registry.get("datasets")
    io.require(isinstance(rows, list) and rows, "Registry entries required")
    seen, selected = set(), None
    fields = {"id", "version", "path", "purpose", "ownerRole", "maintainerRole", "classification", "sha256"}
    for row in rows:
        io.require(isinstance(row, dict) and set(row) == fields, "Invalid registry entry")
        identifier = io.label(row["id"])
        io.require(identifier not in seen, "Duplicate registry ID")
        seen.add(identifier)
        io.text(row["version"]); io.text(row["purpose"]); io.digest(row["sha256"])
        # Validate paths even when checking a frozen registry snapshot without live files.
        io.local(canonical_root or Path.cwd(), row["path"])
        io.require(row["ownerRole"] == "solution_designer" and row["maintainerRole"] == "evaluation_maintainer"
                   and row["classification"] == "synthetic_distributable", "Unsupported registry role/classification")
        if identifier == data["id"]:
            selected = row
    io.require(selected is not None and selected["version"] == data["version"], "Dataset is not the registered version")
    io.require(selected["purpose"] == "focused_semantic_calibration" and selected["sha256"] == io.sha(raw), "Registered dataset fingerprint/purpose mismatch")
    if canonical_root is not None:
        io.require(io.sha(io.read(io.local(canonical_root, selected["path"]))) == selected["sha256"], "Canonical dataset changed without registration")
    return selected


def materials(data, mapping):
    """Derive public/private records from authoritative bytes; no files or judgments."""
    ids = {case["id"] for case in data["cases"]}
    io.require(isinstance(mapping, dict) and mapping.keys() == ids, "Mapping must cover the dataset exactly")
    io.require(all(isinstance(v, str) for v in mapping.values()) and
               set(mapping.values()) == {f"R{i:03}" for i in range(1, len(ids) + 1)}, "Mapping IDs must be unique neutral labels")
    manifest = {"schemaVersion": POLICY, "status": "prepared_not_reviewed", "criteria": data["criteria"], "cases": [],
                "limit": "Focused calibration only; ready is not instruction approval. Filesystem separation requires custodian-managed permissions."}
    contract = {"schemaVersion": POLICY, "authors": [data["author"]], "criticalCriteria": list(data["criteria"]), "cases": {}, "pairs": [],
                "datasetId": data["id"], "datasetVersion": data["version"], "oracleStatus": data["oracleStatus"], "executionStatus": "not_run"}
    template = {"reviewer": None, "cases": [], "pairs": []}
    files = {}
    for case in sorted(data["cases"], key=lambda c: mapping[c["id"]]):
        rid, refs = mapping[case["id"]], {}
        for name in ("source", "candidate"):
            relative = f"{rid}/{name}.md"
            content = (case[name] + "\n").encode("utf-8")
            files[relative] = content
            refs[name], refs[name + "Sha256"] = relative, io.sha(content)
        context = {"profile": case["profile"], "stage": case["stage"], "assessment": case["assessment"]}
        manifest["cases"].append({"id": rid, **context, **refs})
        contract["cases"][rid] = {**context, "source": "packet/" + refs["source"], "candidate": "packet/" + refs["candidate"],
                                  "sourceSha256": refs["sourceSha256"], "candidateSha256": refs["candidateSha256"],
                                  "status": case["expected"]["status"], "requiredCriteria": case["expected"]["requiredCriteria"],
                                  "allowedAdditionalCriteria": case["expected"]["allowedAdditionalCriteria"]}
        template["cases"].append({"id": rid, "status": "not_run", "features": [], "findings": [], "evidence": []})
    for pair in data.get("pairs", []):
        task = {"left": mapping[pair["left"]], "right": mapping[pair["right"]]}
        manifest.setdefault("pairs", []).append(task)
        contract["pairs"].append({**task, "relation": pair["relation"]})
        template["pairs"].append({**task, "relation": None, "reason": "", "quotes": []})
    return manifest, contract, template, files


def save(path, value):
    data = value if isinstance(value, bytes) else (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        io.require(handle.write(data) == len(data), "Short packet write")
        handle.flush()
        os.fsync(handle.fileno())


def prepare(dataset_path, reviewer_path, custodian_path):
    preparer_hash = io.sha(Path(__file__).read_bytes())
    io.require(io.sha(Path(io.__file__).read_bytes()) == io.LOADED_EVALUATOR_SHA256, "Input helper changed after import")
    raw = io.read(dataset_path)
    data = validate(io.parse(raw))
    registry_raw = io.read(REGISTRY_PATH)
    registered(data, raw, io.parse(registry_raw), REGISTRY_PATH.parent)
    reviewer, custodian = Path(reviewer_path).resolve(), Path(custodian_path).resolve()
    io.require(not reviewer.is_relative_to(custodian) and not custodian.is_relative_to(reviewer), "Reviewer/custodian directories must be disjoint")
    io.require(not reviewer.exists() and not custodian.exists(), "Use two fresh output directories")
    cases = list(data["cases"])
    random.SystemRandom().shuffle(cases)
    mapping = {case["id"]: f"R{i:03}" for i, case in enumerate(cases, 1)}
    reviewer.mkdir(parents=True, exist_ok=False)
    custodian.mkdir(parents=True, exist_ok=False)
    manifest, contract, template, files = materials(data, mapping)
    contract.update(datasetSha256=io.sha(raw), registrySha256=io.sha(registry_raw),
                    preparerSha256=preparer_hash, inputHelperSha256=io.LOADED_EVALUATOR_SHA256)
    for name, content in files.items():
        save(reviewer / name, content)
        save(custodian / "packet" / name, content)
    save(custodian / "dataset.json", raw)
    save(custodian / "registry.json", registry_raw)
    save(custodian / "key.json", {"mapping": mapping, "datasetSha256": io.sha(raw), "expected": {c["id"]: c["expected"] for c in cases}})
    manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    contract["reviewerManifestSha256"] = io.sha(manifest_bytes)
    template["reviewerManifestSha256"] = io.sha(manifest_bytes)
    save(reviewer / "review-template.json", template)
    save(custodian / "reviewer-manifest.json", manifest_bytes)
    # Pending/final records are preparation markers, never semantic evaluation results.
    save(custodian / "contract.json.pending", contract)
    save(reviewer / "manifest.json.pending", manifest_bytes)
    io.require(io.sha(Path(__file__).read_bytes()) == preparer_hash and
               io.sha(Path(io.__file__).read_bytes()) == io.LOADED_EVALUATOR_SHA256, "Packet tooling changed during preparation")
    (custodian / "contract.json.pending").rename(custodian / "contract.json")
    (reviewer / "manifest.json.pending").rename(reviewer / "manifest.json")
    save(custodian / "preparation.json.pending", {"schemaVersion": POLICY, "state": "prepared_not_reviewed",
         "contractSha256": io.sha(io.read(custodian / "contract.json")), "reviewerManifestSha256": io.sha(manifest_bytes),
         "keySha256": io.sha(io.read(custodian / "key.json")), "datasetSha256": io.sha(raw), "registrySha256": io.sha(registry_raw)})
    (custodian / "preparation.json.pending").rename(custodian / "preparation.json")
    return {"status": "prepared_not_reviewed", "cases": len(cases), "pairs": len(contract["pairs"]), "datasetSha256": io.sha(raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--reviewer-output", type=Path, required=True)
    parser.add_argument("--custodian-output", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.dataset, args.reviewer_output, args.custodian_output)))
        return 0
    except (ValueError, OSError, UnicodeError, TypeError, KeyError, AttributeError, RecursionError, OverflowError) as exc:
        print(f"Packet preparation blocked: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
