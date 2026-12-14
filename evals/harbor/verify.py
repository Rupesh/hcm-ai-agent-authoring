"""Trusted verifier. Never imports or executes candidate code. Standard library only."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalized(value):
    return re.sub(r"\s+", " ", value.strip().casefold()).rstrip(".")


def parse_documents(root, expected):
    fields = expected["fields"]
    lines = (root / "requirements.md").read_text(encoding="utf-8").splitlines()
    if lines[:4] != ["# Requirements for review", "", "| ID | Field | Requirement |", "| --- | --- | --- |"]:
        raise ValueError("Requirements must use the public smoke-task table format")
    req = {}
    for i, line in enumerate(lines[4:], 1):
        match = re.fullmatch(r"\| (REQ-\d{3}) \| ([a-z_]+) \| ([^|\r\n]+) \|", line)
        if not match or match[1] != f"REQ-{i:03}" or match[2] in req:
            raise ValueError("Invalid or duplicate requirement row")
        req[match[2]] = match[3]
    if list(req) != fields:
        raise ValueError("Missing/extra/reordered requirement fields")
    lines = (root / "build-prompt.md").read_text(encoding="utf-8").splitlines()
    if len(lines) != len(fields) + 4 or lines[:2] != ["# Instruction for aistudio", ""]:
        raise ValueError("Instruction has extra/missing text; no ungraded prose is allowed in this smoke format")
    prompt = {}
    for line in lines[2:2 + len(fields)]:
        match = re.fullmatch(r"([a-z_]+): (.+)", line)
        if not match or match[1] in prompt:
            raise ValueError("Invalid or duplicate instruction field")
        prompt[match[1]] = match[2]
    wanted = "Requirements: " + ", ".join(f"REQ-{i:03}" for i in range(1, len(fields) + 1))
    if list(prompt) != fields or lines[-2:] != ["", wanted]:
        raise ValueError("Invalid instruction coverage or fields")
    facts, failures = {}, []
    for key in fields:
        allowed = {normalized(v) for v in expected["facts"][key]["accepted"]}
        for artifact, values in (("requirements", req), ("instruction", prompt)):
            if normalized(values[key]) not in allowed:
                failures.append(f"{artifact}.{key}: wrong or unsupported meaning; review required")
        if normalized(req[key]) not in allowed or normalized(prompt[key]) not in allowed:
            continue
        facts[key] = expected["facts"][key]["canonical"]
    return facts, failures


def assess(candidate, trusted):
    """The trusted argument is supplied by the controller, never by candidate metadata."""
    root, trusted = Path(candidate), Path(trusted).resolve(strict=True)
    result = {"status": "fail", "reward": 0, "failures": [], "normalizedFacts": {},
              "scope": "restricted-format authoring component; no general natural-language judge"}
    try:
        baseline, expected = load(trusted / "baseline.json"), load(trusted / "expected.json")
        lock = load(trusted / "source-lock.json")
        required = {"core/readiness.py", "core/business_rules.py", "core/artifact-profiles.json", "core/scope_policy.py", "core/scope-policy.json", "core/workflow_rubric.py", "core/workflow-rubric.json", "verify.py", "expected.json", "baseline.json"}
        if set(lock) != required or not expected["fields"] or set(expected["fields"]) != set(expected["facts"]):
            raise ValueError("Invalid trusted fixture/source manifest")
        for name, value in lock.items():
            if sha(trusted / name) != value:
                raise ValueError("Trusted verifier dependency changed: " + name)
        spec = importlib.util.spec_from_file_location("trusted_readiness", trusted / "core/readiness.py")
        gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gate)
        gate.load_profiles()
    except Exception as exc:
        result.update(status="blocked", reward=None, failures=["Verifier infrastructure: " + str(exc)])
        return result
    try:
        if root.is_symlink() or (hasattr(root, "is_junction") and root.is_junction()):
            raise ValueError("Candidate root cannot be a link")
        root = root.resolve(strict=True)
        result["caseId"] = expected["case_id"]
        result["fixtureSha256"] = sha(trusted / "expected.json")
        names = baseline["files"]
        entries = list(root.iterdir())
        if {p.name for p in entries} != set(names):
            raise ValueError("Unexpected/missing candidate file; scripts and nested directories are not accepted")
        for p in entries:
            if p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction()) or not p.is_file():
                raise ValueError("Candidate links/directories are forbidden")
            if p.stat().st_size > 65536:
                raise ValueError("Candidate file exceeds 64 KiB")
            if p.name not in {"requirements.md", "build-prompt.md", "readiness.json"} and sha(p) != names[p.name]:
                raise ValueError("Protected fixture file changed: " + p.name)
        manifest = load(root / "readiness.json")
        stripped = json.loads(json.dumps(manifest))
        for ref in stripped.get("instructionContract", {}).get("subjects", []):
            ref["sha256"] = "@subject"
        if stripped != baseline["manifestWithoutSubjectHashes"]:
            raise ValueError("Readiness metadata/approval changed beyond permitted fingerprints")
        review = gate.assess(root, "instruction_review")
        handoff = gate.assess(root, "instruction_handoff")
        result["readiness"] = {"review": review, "handoff": handoff}
        # This original restricted grammar smoke never assessed the full D1-D7
        # instruction contract. Keep its interpretation result, but never invent
        # rubric scores or turn the partial fixture into a handoff-ready dossier.
        if review['ready'] or {i['id'] for i in review['issues']} != {'workflow_rubric', 'business_rules'}:
            result["failures"].append("Restricted fixture must have only the missing full-rubric and business-confirmation readiness blockers")
        result['fullInstructionRubric']='not_assessed; restricted interpretation fixture only'
        result['businessRuleConfirmation']='not_assessed; no actual business-owner confirmation in this restricted fixture'
        if handoff['ready'] or not {'workflow_rubric','business_rules','review'} <= {i['id'] for i in handoff['issues']}:
            result["failures"].append("Unapproved fixture must never reach instruction completion")
        facts, failures = parse_documents(root, expected)
        result["normalizedFacts"] = facts
        result["failures"].extend(failures)
        if not result["failures"]:
            result.update(status="pass", reward=1)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        result["failures"].append(str(exc))
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--trusted", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--reward", type=Path)
    args = p.parse_args()
    result = assess(args.candidate, args.trusted)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if args.reward and result["reward"] is not None:
        args.reward.parent.mkdir(parents=True, exist_ok=True)
        args.reward.write_text(str(result["reward"]) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "failures": result["failures"]}))
    return 0 if result["status"] == "pass" else 2 if result["status"] == "blocked" else 1


if __name__ == "__main__":
    sys.exit(main())
