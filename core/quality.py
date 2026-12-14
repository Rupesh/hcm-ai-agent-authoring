"""Assess an evidence-backed, human-authored HCM authoring quality review.

This does not generate ratings or execute evaluations. It checks the recorded
review, source fingerprints and case design, then computes a weighted score.
"""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import sys

WEIGHTS = {"business_design": 25, "fusion_feasibility": 20,
           "data_permissions": 15, "failure_behavior": 15,
           "evaluation_design": 15, "instruction_usability": 10}
CASE_KINDS = {"successful_request", "missing_information", "scope_or_access_boundary", "dependency_failure"}


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def inside(root, value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise ValueError("Use a relative local evidence path")
    path = Path(value)
    target = (root / path).resolve()
    if path.is_absolute() or ".." in path.parts or not target.is_relative_to(root) or not target.is_file():
        raise ValueError("Missing evidence or path outside the review workspace")
    return target


def fingerprint(root, ref):
    if not isinstance(ref, dict):
        raise ValueError("Evidence needs path and sha256")
    path = inside(root, ref["path"])
    expected = ref.get("sha256")
    if not isinstance(expected, str) or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Missing or stale evidence fingerprint")


def band(score):
    if score >= 85:
        return "REVIEW_CANDIDATE"
    if score >= 65:
        return "NEEDS_REVISION"
    return "MAJOR_REWORK"


def assess_quality(workspace):
    root = Path(workspace).resolve()
    issues, unassessed, scored, executions = [], [], {}, []
    versions = {}
    try:
        state = read_json(root / "state.json")
        versions = state.get("versions", {})
        record = read_json(inside(root, state["artifacts"]["quality-review"]))
        if record.get("schemaVersion") != "1.0" or record.get("policyVersion") != "hcm-authoring-quality-0.1":
            raise ValueError("Missing/unsupported quality review policy")
        if record.get("stage") != "pre_prompt":
            raise ValueError("This model assesses pre-prompt quality only")
        for key in ("requirements", "specification"):
            if not state["versions"].get(key) or record.get("versions", {}).get(key) != state["versions"][key]:
                issues.append("Quality review is stale/missing for " + key)
        subject = record.get("subjectEvidence", [])
        if not isinstance(subject, list) or not subject:
            issues.append("Reviewed subject fingerprints are required")
        else:
            for ref in subject:
                fingerprint(root, ref)
            required_subjects = {record.get("evaluationPlan")}
            required_subjects.update(state["artifacts"][key] for key in ("requirements", "workflow-spec") if key in state["artifacts"])
            if not required_subjects.issubset({ref["path"] for ref in subject}):
                issues.append("Reviewed subject must fingerprint the requirements, specification and evaluation plan")
        dimensions = record.get("dimensions", {})
        if not isinstance(dimensions, dict) or set(dimensions) != set(WEIGHTS):
            raise ValueError("All six HCM quality dimensions must be present exactly once")
        for name, weight in WEIGHTS.items():
            row = dimensions[name]
            rating = row.get("rating")
            if rating is None:
                unassessed.append(name)
                continue
            if type(rating) is not int or not 0 <= rating <= 4:
                issues.append("Invalid rating for " + name)
                continue
            evidence = row.get("evidence", [])
            if not row.get("rationale", "").strip() or not isinstance(evidence, list) or not evidence:
                issues.append("Reviewable rationale/evidence required for " + name)
                continue
            for ref in evidence:
                fingerprint(root, ref)
            scored[name] = {"rating": rating, "weight": weight, "points": weight * rating / 4}
        if not unassessed:
            reviewer = record.get("reviewer", {})
            if reviewer.get("mode") != "human" or not reviewer.get("name", "").strip():
                issues.append("An actual named human scoring review is required")
            try:
                date.fromisoformat(reviewer.get("date", ""))
            except (ValueError, TypeError):
                issues.append("Review date is required")
        change = record.get("change", {})
        if change.get("kind") not in {"initial", "enhancement", "merge"}:
            issues.append("Declare initial/enhancement/merge review")
        elif change["kind"] != "initial":
            before = change.get("before", [])
            minimum = 2 if change["kind"] == "merge" else 1
            if not isinstance(before, list) or len(before) < minimum:
                issues.append("Before-review snapshots required for the change")
            else:
                for ref in before:
                    fingerprint(root, ref)
                    previous = read_json(inside(root, ref["path"]))
                    if previous.get("assessmentState") != "ASSESSED" or type(previous.get("score")) not in (int, float):
                        issues.append("Before snapshot has no completed score; change cannot claim a scored comparison")
        cases = read_json(inside(root, record["evaluationPlan"]))
        if cases.get("schemaVersion") != "1.0" or not isinstance(cases.get("cases"), list):
            raise ValueError("Invalid quality evaluation plan")
        seen, kinds = set(), set()
        for case in cases["cases"]:
            case_id, kind = case.get("id"), case.get("kind")
            if not case_id or case_id in seen or kind not in CASE_KINDS:
                issues.append("Evaluation case identity/category missing or invalid")
            seen.add(case_id)
            kinds.add(kind)
            if (not isinstance(case.get("input"), str) or not case["input"].strip()
                    or not isinstance(case.get("expected"), list) or not case["expected"]
                    or any(not isinstance(x, str) or not x.strip() for x in case["expected"])):
                issues.append("Explicit input and expected outcomes required")
            status = case.get("execution", {}).get("status")
            if status not in {"not_run", "pass", "fail", "blocked"}:
                issues.append("Invalid evaluation evidence state")
            if status in {"pass", "fail", "blocked"}:
                ev = case["execution"].get("evidence", [])
                if not ev:
                    issues.append("Executed/blocked result requires evidence")
                for ref in ev:
                    fingerprint(root, ref)
            executions.append(status)
        if not CASE_KINDS.issubset(kinds):
            issues.append("Evaluation design lacks a required success/clarification/boundary/dependency case")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        issues.append(str(exc))
    score = round(sum(d["points"] for d in scored.values()), 2) if not issues and not unassessed and len(scored) == 6 else None
    execution_state = ("FAIL" if "fail" in executions else "BLOCKED" if "blocked" in executions
                       else "PASS" if executions and all(s == "pass" for s in executions)
                       else "NOT_RUN" if not executions or all(s == "not_run" for s in executions) else "PARTIAL")
    eligible = score is not None and score >= 85 and execution_state not in {"FAIL", "BLOCKED"}
    return {"policyVersion": "hcm-authoring-quality-0.1", "versions": versions, "assessmentState": "EVIDENCE_INVALID" if issues else "UNASSESSED" if unassessed else "ASSESSED",
            "score": score, "band": band(score) if score is not None else None,
            "unassessedDimensions": unassessed, "dimensions": scored, "issues": issues,
            "evaluationExecution": execution_state, "reviewEligible": eligible,
            "limit": "Pre-prompt document quality only. No automatic ratings, runtime certification or override of readiness/approval."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--snapshot", help="Optional new JSON snapshot under workspace/quality-history/")
    args = parser.parse_args()
    result = assess_quality(args.workspace)
    if args.snapshot:
        root = args.workspace.resolve()
        target = (root / args.snapshot).resolve()
        if not target.is_relative_to(root / "quality-history") or target.suffix != ".json":
            parser.error("Snapshot must be a new JSON file under workspace/quality-history")
        target.parent.mkdir(parents=True, exist_ok=True)
        state = read_json(root / "state.json")
        source = inside(root, state["artifacts"]["quality-review"])
        with target.open("x", encoding="utf-8") as stream:
            json.dump({**result, "sourceReview": read_json(source),
                       "sourceReviewSha256": hashlib.sha256(source.read_bytes()).hexdigest()}, stream, indent=2)
    print(json.dumps(result, indent=2))
    return 0 if result["reviewEligible"] else 2


if __name__ == "__main__":
    sys.exit(main())
