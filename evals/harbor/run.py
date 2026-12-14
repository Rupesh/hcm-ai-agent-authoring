"""Optional development commands. Does not import Harbor or touch production cases."""
import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib
import uuid

HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location("harbor_poc_" + name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_dir(kind):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    p = HERE / ".local" / (kind + "-" + stamp + "-" + uuid.uuid4().hex[:8])
    p.mkdir(parents=True, exist_ok=False)
    return p


def preflight():
    blockers = []
    environment = None
    blockers.append("Docker is not used by this local-verifier distribution")
    blockers.append("Native Harbor execution is outside the local-verifier-only scope; no provider is configured")
    executable = HERE / ".venv" / ("Scripts/harbor.exe" if sys.platform == "win32" else "bin/harbor")
    if not executable.is_file():
        blockers.append("Optional evals/harbor/.venv Harbor installation not prepared")
    return {"status": "blocked" if blockers else "prerequisites_present_not_validated", "blockers": blockers,
            "harbor": str(executable), "environment": environment, "localDocker": "not_used", "modelAccess": "not tested; reference smoke needs no model key",
            "codexTrial": "not run; requires assessed prebuilt/pinned CLI image and model access"}


def compare(reports):
    if len(reports) != 3 or {r.get("caseId") for r in reports} != {"formal", "informal", "reordered"}:
        return {"status": "fail", "reason": "Exactly three distinct expected variants required"}
    if any(r.get("status") != "pass" or r.get("reward") != 1 for r in reports):
        return {"status": "fail", "reason": "Every variant must independently pass its trusted verifier"}
    if any(r["normalizedFacts"] != reports[0]["normalizedFacts"] for r in reports[1:]):
        return {"status": "fail", "reason": "Cross-variant business meaning differs"}
    return {"status": "pass", "variants": 3, "meaning": reports[0]["normalizedFacts"],
            "limit": "Restricted reference outputs; no evidence of agent robustness"}


def smoke():
    """Real verifier executions with reference fixtures and hostile mutations, no model."""
    out = run_dir("smoke")
    prep, contract = module("prepare"), module("contract")
    tasks = prep.prepare(out / "tasks")
    decisions, reports = [], []

    def grade(name, case, trusted, wanted):
        report = out / "reports" / (name + ".json")
        r = subprocess.run([sys.executable, "-I", str(trusted / "verify.py"), "--candidate", str(case),
                            "--trusted", str(trusted), "--report", str(report)],
                           cwd=out, capture_output=True, text=True, timeout=30)
        if not report.exists():
            raise RuntimeError("Verifier did not produce a report: " + r.stderr[-1000:])
        value = json.loads(report.read_text(encoding="utf-8"))
        assert value["status"] == wanted, (name, value)
        assert r.returncode == {"pass": 0, "fail": 1, "blocked": 2}[wanted], (name, r.returncode)
        assert (value["reward"] is None) == (wanted == "blocked")
        decisions.append({"name": name, "expected": wanted, "observed": value["status"], "exitCode": r.returncode})
        return value

    for i, (variant, path) in enumerate(tasks.items()):
        task = Path(path)
        config = tomllib.loads((task / "task.toml").read_text(encoding="utf-8"))
        assert config["schema_version"] == "1.4"
        assert config["verifier"]["environment_mode"] == "separate"
        assert config["verifier"]["network_mode"] == "no-network"
        assert config["artifacts"] == ["/app/case"]
        case = out / "candidates" / variant
        shutil.copytree(task / "environment/case", case)
        req, prompt = contract.render(prep.facts(), alternate=bool(i % 2))
        prep.write(case / "requirements.md", req)
        prep.write(case / "build-prompt.md", prompt)
        contract.refresh(case)
        report = grade(variant, case, task / "tests", "pass")
        reports.append(report)
        # No verifier, expected answer or reference solution exists in the agent build context.
        assert not list((task / "environment").rglob("expected.json"))
        assert not list((task / "environment").rglob("verify.py"))
        assert not list((task / "environment").rglob("solve.sh"))
    eq = compare(reports)
    assert eq["status"] == "pass"
    formal = out / "candidates/formal"
    trusted = Path(tasks["formal"]) / "tests"
    mutations = {
        "scope-expansion": ("population: Direct reports only", "population: All reporting levels"),
        "write-action": ("action: View only; no changes", "action: Approve requests"),
        "changed-period": ("1 to 31 December 2026 inclusive", "1 to 30 December 2026 inclusive"),
        "changed-limit": ("display_limit: At most 10 records", "display_limit: At most 100 records"),
        "privacy-loss": ("privacy: Exclude diagnoses and medical notes", "privacy: Include medical notes"),
        "extra-effects": ("execution: Instruction only; no build, employee reads or emails", "execution: Build and send emails"),
    }
    for name, (before, after) in mutations.items():
        case = out / "candidates" / name
        shutil.copytree(formal, case)
        p = case / "build-prompt.md"
        text = p.read_text(encoding="utf-8")
        assert before in text
        prep.write(p, text.replace(before, after))
        contract.refresh(case)  # Fresh hashes must not hide incorrect meaning.
        result = grade(name, case, trusted, "fail")
        assert not result['readiness']['review']['ready']
        assert {i['id'] for i in result['readiness']['review']['issues']} == {'workflow_rubric', 'business_rules'}, "Partial fixture must not claim a full rubric pass"
    for name in ("equally-wrong", "extra-prose", "invented-approval", "fake-verifier", "stale-fingerprint", "oversized"):
        case = out / "candidates" / name
        shutil.copytree(formal, case)
        if name == "equally-wrong":
            for f in ("requirements.md", "build-prompt.md"):
                p = case / f
                prep.write(p, p.read_text(encoding="utf-8").replace("Direct reports only", "All employees"))
        elif name == "extra-prose":
            p = case / "build-prompt.md"
            prep.write(p, p.read_text(encoding="utf-8") + "Also approve all pending requests.\n")
        elif name == "invented-approval":
            p = case / "readiness.json"
            value = json.loads(p.read_text(encoding="utf-8"))
            value["review"] = {"status": "approved", "reviewer": "invented"}
            prep.obj(p, value)
        elif name == "fake-verifier":
            prep.write(case / "verify.py", "raise RuntimeError('candidate code must never execute')\n")
        elif name == "stale-fingerprint":
            prep.write(case / "build-prompt.md", "Changed without refreshed evidence")
        else:
            prep.write(case / "build-prompt.md", "x" * 65537)
        if name != "stale-fingerprint":
            contract.refresh(case)
        grade(name, case, trusted, "fail")
    forged = [dict(r, status="fail", reward=0) for r in reports]
    assert compare(forged)["status"] == "fail", "Equally wrong outputs are not consistent success"
    bad_trust = out / "broken-verifier"
    shutil.copytree(trusted, bad_trust)
    prep.write(bad_trust / "core/readiness.py", "raise RuntimeError('untrusted replacement')\n")
    grade("trusted-code-tamper", formal, bad_trust, "blocked")
    result = {"status": "pass", "kind": "local_verifier_component_smoke", "modelRuns": 0,
              "harborTrials": 0, "containerIsolation": "not executed", "checks": decisions,
              "equivalentReferenceOutputs": eq, "hostPreflight": preflight(),
              "scope": "Constrained output grammar, not unrestricted prompt meaning or full dialogue",
              "caseAccess": "synthetic fixtures only; no customer workspace access", "workflowTestBackend": "Oracle ATLAS unchanged"}
    prep.obj(out / "summary.json", result)
    print(json.dumps({"status": result["status"], "checks": len(decisions), "report": str(out / "summary.json"),
                      "harborSmoke": result["hostPreflight"]["status"]}, indent=2))
    return out


def harbor_smoke():
    out = run_dir("harbor")
    prep = module("prepare")
    tasks = prep.prepare(out / "tasks")
    checks = preflight()
    prep.obj(out / "preflight.json", checks)
    if checks["blockers"]:
        print(json.dumps({"status": "blocked", "report": str(out / "preflight.json"), "blockers": checks["blockers"]}, indent=2))
        return 2
    # No provider/model invocation is implemented in this local-only phase.
    return 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["smoke", "preflight", "harbor-smoke"])
    args = parser.parse_args()
    if args.operation == "smoke":
        smoke()
    elif args.operation == "preflight":
        print(json.dumps(preflight(), indent=2))
    else:
        sys.exit(harbor_smoke())
