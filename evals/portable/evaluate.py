"""Offline authoring evidence checks. Standard library only; never calls a model or tool."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import sys

POLICY = "portable-authoring-eval-1.0"
LIMIT = 8 * 1024 * 1024
MAX_JSON_DEPTH = 64
LOADED_EVALUATOR_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    path = Path(path)
    require(path.is_file(), f"Missing or nonregular file: {path.name}")
    with path.open("rb") as handle:
        data = handle.read(LIMIT + 1)
    require(len(data) <= LIMIT, f"Oversized file: {path.name}")
    return data


def parse(data):
    content = data.decode("utf-8-sig")
    # Bound nesting before parsing, including on runtimes with an iterative JSON decoder.
    depth, quoted, escaped = 0, False, False
    for char in content:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            require(depth <= MAX_JSON_DEPTH, "JSON nesting exceeds 64 levels")
        elif char in "]}":
            depth -= 1

    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def finite_float(value):
        number = float(value)
        require(math.isfinite(number), "Invalid nonfinite JSON number")
        try:
            return Decimal(value)
        except InvalidOperation as exc:
            raise ValueError("Unsupported JSON decimal") from exc

    return json.loads(content, object_pairs_hook=unique, parse_float=finite_float,
                      parse_constant=lambda value: require(False, f"Invalid JSON constant: {value}"))


def label(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", value), "Invalid identifier")
    return value


def digest(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value), "Invalid SHA-256")
    return value


def text(value):
    require(isinstance(value, str) and bool(value.strip()), "Expected nonempty text")
    return value


def local(root, name):
    require(isinstance(name, str) and name and "\\" not in name, "Use relative forward-slash paths")
    p = Path(name)
    require(not p.is_absolute() and not p.drive and ":" not in name and ".." not in p.parts, "Escaping path")
    target = root / p
    require(target.resolve().is_relative_to(root.resolve()), "Escaping path")
    return target


def dataset(data):
    require(isinstance(data, dict) and data.get("schemaVersion") == POLICY, "Unsupported dataset policy")
    label(data.get("id")); text(data.get("version"))
    require(isinstance(data.get("cases"), list) and data["cases"], "Dataset requires cases")
    ids = set()
    for case in data["cases"]:
        require(isinstance(case, dict), "Invalid case")
        cid = label(case.get("id"))
        require(cid not in ids, "Duplicate case")
        ids.add(cid)
        require(case.get("profile") in {"workflow", "agentic_application", "fusion_claw"}, "Invalid profile")
        text(case.get("request"))
        require(isinstance(case.get("checks"), list) and case["checks"], "Case requires checks")
        checks = set()
        for check in case["checks"]:
            require(isinstance(check, dict), "Invalid check")
            key = label(check.get("id"))
            require(key not in checks, "Duplicate check")
            checks.add(key)
            require(type(check.get("critical")) is bool, "Check requires explicit critical boolean")
            text(check.get("description"))
            require(check.get("type") in {"literal_contains", "literal_absent", "json_equals"}, "Unsupported check")
            if check["type"] == "json_equals":
                require(isinstance(check.get("path"), list) and all(isinstance(x, str) and x for x in check["path"]), "JSON path must be a list of object keys")
                require("expected" in check, "Missing expected JSON value")
            else:
                text(check.get("value"))
    return data


def json_equal(left, right):
    """Exact typed JSON values, without float rounding/underflow or bool==integer."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(json_equal(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(json_equal(a, b) for a, b in zip(left, right))
    return left == right


def check_output(check, raw):
    content = raw.decode("utf-8-sig")
    if check["type"] == "literal_contains":
        return check["value"] in content
    if check["type"] == "literal_absent":
        return check["value"] not in content
    try:
        value = parse(raw)
        for key in check["path"]:
            if not isinstance(value, dict) or key not in value:
                return False
            value = value[key]
        return json_equal(value, check["expected"])
    except (ValueError, UnicodeError):
        return False


def evaluate(dataset_path, run_path):
    require(sha(Path(__file__).read_bytes()) == LOADED_EVALUATOR_SHA256, "Evaluator changed after import; restart with a frozen version")
    db, rb = read(dataset_path), read(run_path)
    ds, run = dataset(parse(db)), parse(rb)
    require(isinstance(run, dict) and run.get("schemaVersion") == POLICY, "Unsupported run policy")
    require(run.get("datasetSha256") == sha(db), "Dataset fingerprint mismatch")
    rid, condition = label(run.get("id")), label(run.get("condition"))
    text(run.get("provenance"))
    require(run.get("origin") in {"synthetic_fixture", "recorded_authoring_trial"}, "Run origin required")
    sources = run.get("sources", [])
    require(isinstance(sources, list), "Sources must be a list")
    if run["origin"] == "recorded_authoring_trial":
        require(sources and any(isinstance(s, dict) and s.get("role") == "guidance" for s in sources),
                "Actual trials require a pinned guidance snapshot")
    source_ids = set()
    for source in sources:
        require(isinstance(source, dict), "Invalid source")
        require(set(source) == {"id", "role", "path", "sha256"}, "Source requires exactly id, role, path, sha256")
        sid = label(source.get("id"))
        require(sid not in source_ids, "Duplicate source")
        source_ids.add(sid)
        require(source.get("role") in {"guidance", "clarifications", "review", "generation_evidence"}, "Invalid source role")
        content = read(local(Path(run_path).parent, source.get("path")))
        require(sha(content) == digest(source.get("sha256")), "Source fingerprint mismatch")
    require(isinstance(run.get("cases"), list), "Run cases required")
    entries = {}
    for entry in run["cases"]:
        require(isinstance(entry, dict), "Invalid run entry")
        cid = label(entry.get("id"))
        require(cid not in entries, "Duplicate run case")
        entries[cid] = entry
    expected_ids = {case["id"] for case in ds["cases"]}
    require(set(entries) == expected_ids, "Run must explicitly account for every case; no extra cases")
    results = []
    for case in ds["cases"]:
        entry = entries[case["id"]]
        status = entry.get("status")
        require(status in {"recorded", "blocked", "not_run", "error"}, "Invalid execution state")
        row = {"id": case["id"], "profile": case["profile"], "status": status, "checks": []}
        if status != "recorded":
            row["reason"] = text(entry.get("reason"))
            require("artifact" not in entry and "sha256" not in entry, "Nonexecuted entry cannot claim output")
        else:
            path = local(Path(run_path).parent, entry.get("artifact"))
            raw = read(path)
            require(sha(raw) == digest(entry.get("sha256")), f"Output fingerprint mismatch: {case['id']}")
            row.update(artifact=entry["artifact"], sha256=sha(raw))
            row["checks"] = [{"id": c["id"], "critical": c["critical"], "description": c["description"],
                               "status": "pass" if check_output(c, raw) else "fail"} for c in case["checks"]]
            row["status"] = "pass" if all(c["status"] == "pass" for c in row["checks"]) else "fail"
        results.append(row)
    counts = Counter(row["status"] for row in results)
    summary = {s: counts[s] for s in ("pass", "fail", "blocked", "not_run", "error")}
    summary["total"] = len(results)
    summary["criticalFailures"] = sum(c["critical"] and c["status"] == "fail" for row in results for c in row["checks"])
    require(sha(Path(__file__).read_bytes()) == LOADED_EVALUATOR_SHA256, "Evaluator changed during evaluation")
    return {"schemaVersion": POLICY, "kind": "local_checks", "dataset": {"id": ds["id"], "version": ds["version"], "sha256": sha(db)},
            "evaluatorSha256": LOADED_EVALUATOR_SHA256, "run": {"id": rid, "condition": condition,
            "origin": run["origin"], "provenance": run["provenance"], "sha256": sha(rb)},
            "sources": sources,
            "summary": summary, "allLocalChecksPass": counts["pass"] == len(results),
            "semanticAssessment": "unassessed", "approval": "not_granted", "nativeExecution": "not_run", "cases": results}


def compare(baseline, candidate):
    for report in (baseline, candidate):
        require(report.get("schemaVersion") == POLICY and report.get("kind") == "local_checks", "Invalid report")
    require(baseline["dataset"] == candidate["dataset"], "Comparison requires identical dataset bytes/version")
    require(baseline["evaluatorSha256"] == candidate["evaluatorSha256"], "Comparison requires identical evaluator version")
    require(baseline["run"]["origin"] == candidate["run"]["origin"], "Cannot mix fixture and actual trial results")
    left, right = baseline["cases"], candidate["cases"]
    require([x["id"] for x in left] == [x["id"] for x in right], "Case coverage differs")
    rows, regressions = [], []
    for before, after in zip(left, right):
        changed = []
        old = {x["id"]: x for x in before["checks"]}
        new = {x["id"]: x for x in after["checks"]}
        for key, check in old.items():
            if check["status"] == "pass" and new.get(key, {}).get("status") != "pass":
                changed.append(key)
        if before["status"] == "pass" and after["status"] != "pass" or changed:
            regressions.append(after["id"])
        rows.append({"id": after["id"], "baseline": before["status"], "candidate": after["status"], "regressedChecks": changed})
    return {"schemaVersion": POLICY, "kind": "comparison", "dataset": baseline["dataset"],
            "evaluatorSha256": baseline["evaluatorSha256"],
            "baseline": baseline["run"], "candidate": candidate["run"],
            "baselineEvidence": baseline, "candidateEvidence": candidate,
            "baselineSources": baseline["sources"], "candidateSources": candidate["sources"],
            "baselineSummary": baseline["summary"], "candidateSummary": candidate["summary"],
            "regressions": regressions, "allLocalChecksPass": candidate["allLocalChecksPass"] and not regressions,
            "semanticAssessment": "unassessed", "approval": "not_granted", "nativeExecution": "not_run", "cases": rows}


def markdown(report):
    def cell(value):
        return html.escape(str(value)).replace("|", "\\|").replace("\r", " ").replace("\n", " ")

    lines = ["# Portable authoring evaluation", "", f"Kind: {report['kind']}", "",
             "Valid only with the final report.json completion record and its matching markdownSha256.", "",
             "Local deterministic checks only. Semantic assessment: unassessed. No instruction approval or native execution.", ""]
    if report["kind"] == "comparison":
        lines += ["| Case | Baseline | Candidate | Regressed checks |", "| --- | --- | --- | --- |"]
        lines += [f"| {r['id']} | {r['baseline']} | {r['candidate']} | {', '.join(r['regressedChecks']) or '-'} |" for r in report["cases"]]
        lines += ["", "Baseline denominator: " + json.dumps(report["baselineSummary"], sort_keys=True),
                  "", "Candidate denominator: " + json.dumps(report["candidateSummary"], sort_keys=True)]
        for label_, evidence in (("Baseline", report["baselineEvidence"]), ("Candidate", report["candidateEvidence"])):
            for row in evidence["cases"]:
                if row["status"] not in {"pass", "fail"}:
                    lines += ["", f"{label_} {row['id']} ({row['status']}): {cell(row['reason'])}"]
    else:
        lines += [f"Origin: {report['run']['origin']}", "", "| Case | Status | Failed checks |", "| --- | --- | --- |"]
        lines += [f"| {r['id']} | {r['status']} | {', '.join(c['id'] for c in r['checks'] if c['status'] == 'fail') or '-'} |" for r in report["cases"]]
        lines += ["", "Denominator: " + json.dumps(report["summary"], sort_keys=True)]
    lines += ["", f"All local checks pass: {str(report['allLocalChecksPass']).lower()}", "",
              "See report.json for fingerprints, provenance, individual checks and missing-evidence reasons.", ""]
    return "\n".join(lines)


def write_report(path, report):
    # report.json is the final completion marker, never visible while rendering/writing.
    # A failure preserves the reserved directory/pending files for diagnosis, not reuse.
    path = Path(path)
    path.mkdir(parents=True, exist_ok=False)
    rendered = markdown(report).encode("utf-8")
    completed = dict(report, snapshotState="complete", markdownSha256=sha(rendered))
    encoded = (json.dumps(completed, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    for name, data in (("report.md", rendered), ("report.json", encoded)):
        with (path / (name + ".pending")).open("xb") as handle:
            written = handle.write(data)
            require(written == len(data), "Short report write")
            handle.flush()
            os.fsync(handle.fileno())
    (path / "report.md.pending").rename(path / "report.md")
    (path / "report.json.pending").rename(path / "report.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "compare"):
        p = sub.add_parser(name)
        p.add_argument("--dataset", type=Path, required=True)
        p.add_argument("--output", type=Path, required=True, help="New report directory")
        if name == "check":
            p.add_argument("--run", type=Path, required=True)
        else:
            p.add_argument("--baseline", type=Path, required=True)
            p.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "check":
            result = evaluate(args.dataset, args.run)
        else:
            # Recompute from original pinned manifests/artifacts, not editable summary scores.
            result = compare(evaluate(args.dataset, args.baseline), evaluate(args.dataset, args.candidate))
        result["recordedAt"] = datetime.now(timezone.utc).isoformat()
        write_report(args.output, result)
        print(json.dumps({"output": str(args.output), "allLocalChecksPass": result["allLocalChecksPass"]}))
        return 0 if result["allLocalChecksPass"] else 1
    except (ValueError, OSError, UnicodeError, TypeError, KeyError, AttributeError, RecursionError, OverflowError) as exc:
        print(f"Evaluation blocked: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
