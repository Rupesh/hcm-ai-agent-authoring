"""Offline builder-attempt assessment; grants no execution permissions."""

import argparse
import json
from pathlib import Path


def assess(ledger):
    """Assess one technical boundary. Evidence references are declarations, not proof."""
    if not isinstance(ledger, dict):
        raise ValueError("Ledger must be an object")
    for key in ("builderRoute", "artifactProfile", "boundaryId"):
        if not isinstance(ledger.get(key), str) or not ledger[key].strip():
            raise ValueError(f"Missing {key}")
    attempts = ledger.get("attempts")
    if not isinstance(attempts, list):
        raise ValueError("attempts must be a list")
    seen = set()
    for attempt in attempts:
        if not isinstance(attempt, dict):
            raise ValueError("Attempt must be an object")
        identifier = attempt.get("id")
        if not isinstance(identifier, str) or not identifier.strip() or identifier in seen:
            raise ValueError("Attempt IDs must be nonempty and unique")
        seen.add(identifier)
        if attempt.get("kind") not in {"initial", "diagnostic", "repair", "preflight"}:
            raise ValueError("Unknown attempt kind")
        if attempt.get("outcome") not in {"pass", "fail", "blocked", "not_run"}:
            raise ValueError("Unknown attempt outcome")
        if attempt.get("sideEffectState") not in {"none", "possible", "confirmed"}:
            raise ValueError("Explicit side-effect state required")
        refs = attempt.get("evidenceRefs")
        if not isinstance(refs, list) or not refs or any(
            not isinstance(ref, str) or not ref.strip() for ref in refs
        ):
            raise ValueError("Every attempt requires evidence references")

    def result(status, reason):
        return {"status": status, "reason": reason, "boundaryId": ledger["boundaryId"],
                "attemptCount": len(attempts), "grantsExecutionPermission": False}

    if any(a["sideEffectState"] != "none" for a in attempts):
        return result("reconcile", "Possible or confirmed side effects: no automatic rerun")
    runtime = [a for a in attempts if a["kind"] != "preflight"]
    if not runtime:
        return result("needs_evidence", "No runtime compatibility observation")
    failures = [a for a in runtime if a["outcome"] == "fail"]
    # A failed repair cannot be erased by appending another attempt to this ledger.
    # Resumption requires a separately linked investigation with material new evidence.
    if any(a["kind"] == "repair" for a in failures) or len(failures) >= 3:
        return result("blocked", "Investigation limit reached; prepare technical handoff")
    if any(sum(a["kind"] == kind for a in runtime) > 1 for kind in ("diagnostic", "repair")):
        return result("blocked", "Only one diagnostic and one repair cycle per investigation")
    if runtime[-1]["outcome"] == "pass":
        return result("observed_pass", "Scoped observation only; approvals remain separate")
    if runtime[-1]["outcome"] in {"blocked", "not_run"}:
        return result("needs_evidence", "Blocked or unrun is not a pass")
    return result("bounded_triage", "At most one diagnostic and one evidence-backed repair")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        output = assess(json.loads(args.ledger.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, TypeError) as error:
        print(json.dumps({"status": "invalid", "reason": str(error),
                          "grantsExecutionPermission": False}))
        return 2
    print(json.dumps(output, indent=2))
    return 0 if output["status"] == "observed_pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
