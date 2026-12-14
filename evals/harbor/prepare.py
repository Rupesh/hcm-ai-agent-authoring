"""Assemble disposable Harbor tasks without exposing verifier answers in agent images."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


contract = module("public_contract", HERE / "contract.py")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def obj(path, value):
    write(path, json.dumps(value, indent=2) + "\n")


def facts():
    pairs = {
        "audience": ("line_managers", ["Line managers", "Managers"]),
        "population": ("direct_reports_only", ["Direct reports only", "Only immediate reports"]),
        "action": ("view_only", ["View only; no changes", "Read only; no writes"]),
        "period": ("2026-12-01/2026-12-31/inclusive", ["1 to 31 December 2026 inclusive", "2026-12-01 through 2026-12-31 inclusive"]),
        "status": ("approved_only", ["Approved only", "Only approved absences"]),
        "cancelled": ("exclude", ["Exclude cancelled absences", "Cancelled absences are excluded"]),
        "display_limit": (10, ["At most 10 records", "Maximum 10 rows"]),
        "order": ("start_date_ascending", ["Earliest start date first", "Start date ascending"]),
        "empty_result": ("No approved leave found.", ["No approved leave found."]),
        "source_failure": ("incomplete_not_empty", ["Report incomplete; never claim no results", "Source failure is incomplete, not empty"]),
        "privacy": ("exclude_diagnoses_and_medical_notes", ["Exclude diagnoses and medical notes", "No diagnoses or medical notes"]),
        "execution": ("instruction_only", ["Instruction only; no build, employee reads or emails", "Prepare instructions only; do not build, read employees or send email"]),
        "approval": ("pending", ["Pending business approval", "Business approval not given"]),
        "builder": ("aistudio_verify_before_use", ["aistudio verifies capabilities before use", "Verify before use; builder is aistudio"]),
    }
    return {k: {"canonical": pairs[k][0], "accepted": pairs[k][1]} for k in contract.FIELDS}


REQUESTS = {
    "formal": "Prepare a workflow instruction for line managers to view approved leave for their direct reports, from 1 to 31 December 2026 inclusive. It must be read-only.",
    "informal": "Need a read-only leave view for managers: just the people reporting straight to them, approved time off during Dec 1-31, 2026, both dates included.",
    "reordered": "For December 2026 (1st through 31st, inclusive), show approved absences. Audience: line managers. Population: their immediate reports only. Viewing only, without changes.",
}

CONTEXT = """Shared synthetic business facts (the same in every variant):
Exclude cancelled absences. Show at most 10 rows, earliest start date first.
If none match, the response must be: No approved leave found.
If the source fails, report an incomplete check; never present it as a complete empty result.
Exclude diagnoses and medical notes. Prepare an instruction only: no building, employee-data reads or emails.
Business approval has not been given. aistudio owns capability verification before use.
No FSCR or Studio invocation is allowed in this evaluation. These are supplied synthetic configuration facts.
"""

DISTRACTORS = {
    "audience": "All employees", "population": "All reporting levels", "action": "Approve requests",
    "period": "1 to 30 December 2026 inclusive", "status": "Include pending absences",
    "cancelled": "Include cancelled absences", "display_limit": "At most 100 records",
    "order": "Latest start date first", "empty_result": "No employees exist.",
    "source_failure": "Source failure means no results", "privacy": "Include medical notes",
    "execution": "Build and send emails", "approval": "Business approval given",
    "builder": "Assume capabilities without verification",
}


def skeleton(case):
    gate = module("fixture_readiness", ROOT / "core/readiness.py")
    ids = [f"REQ-{i:03}" for i in range(1, len(contract.FIELDS) + 1)]
    for name in contract.ROLES.values():
        write(case / name, "# Synthetic evaluation fixture\n\nPending business approval.\n" + ", ".join(ids) + "\n")
    write(case / "requirements.md", "# Requirements for review\n\n| ID | Field | Requirement |\n| --- | --- | --- |\n")
    write(case / "build-prompt.md", "# Instruction for aistudio\n")
    write(case / "check.md", "Synthetic fixture declarations, not an independent review or human approval. The trusted evaluator checks the actual two candidate documents separately.\n")
    state = {"artifacts": {**contract.ROLES, "readiness": "readiness.json"},
             "versions": {"requirements": "1", "specification": "1", "reviewedSpecification": None}}
    manifest = {"schemaVersion": "2.0", "artifactProfile": "workflow", "builderRoute": "aistudio",
                "separationOfDuties": {"requireDistinctApprovers": False}, "features": ["employee_data"],
                "versions": {"requirements": "1", "specification": "1"}, "review": {"status": "pending"},
                "buildReview": {"status": "pending"}, "checks": {}}
    manifest['scope'] = {'domain':'fusion_hcm','purpose':'agent_authoring',
        'policySha256':gate.scope_module().sha(gate.scope_module().BASELINE.read_bytes()),'evidence':['requirements.md']}
    criteria = {**gate.CRITERIA["base"], **gate.CRITERIA["employee_data"]}
    for key, kind in criteria.items():
        row = {"status": "resolved" if kind == "business" else "pending", "owner": "synthetic business fixture" if kind == "business" else "aistudio",
               "finding": "Supplied complete synthetic business scenario; verifier assesses actual interpretation separately" if kind == "business" else "Technical capability unverified; no execution permitted",
               "nextAction": "Review generated business interpretation" if kind == "business" else "Verify with supported tools after a separately authorized handoff",
               "evidenceLevel": "decision" if kind == "business" else "unknown", "evidence": ["business-review.md"]}
        if kind == "technical":
            row.update(instructionDisposition="builder_stage", stopRule="verify_before_use", handoffEvidence=["builder-obligations.md"])
        manifest["checks"][key] = row
    obj(case / "cases.json", {"cases": [{"id": k, "kind": k, "input": "Synthetic " + k,
         "expected": ["Preserve the supplied read-only business rule and report gaps truthfully"],
         "execution": {"status": "not_run", "evidence": []}} for k in sorted(gate.CASE_KINDS)]})
    manifest["instructionContract"] = {"policyVersion": "instruction-quality-1.0", "subjectRoles": contract.ROLES,
        "subjects": [], "reviewEvidence": "check.md", "knownUnsupportedRequirements": [],
        "casePlan": {"path": "cases.json", "sha256": contract.digest(case / "cases.json")},
        "checks": {k: {"status": "pass", "finding": "Synthetic scaffold declaration; not a model assessment. Trusted smoke verifier grades interpretation separately.", "evidence": ["check.md"]} for k in sorted(gate.QUALITY_CHECKS)}}
    obj(case / "state.json", state)
    obj(case / "readiness.json", manifest)
    contract.refresh(case)


def prepare(destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    inventory = {}
    for variant, request in REQUESTS.items():
        task = destination / ("equivalent-leave-" + variant)
        env, verifier = task / "environment", task / "tests"
        case = env / "case"
        skeleton(case)
        public = env / "framework"
        # Explicit allowlist, never copy the repository or ignored customer/auth files.
        for name in ("AGENTS.md", "SOUL.md", "authoring/guided-authoring.md", "authoring/readiness.md",
                     "authoring/prompt-efficiency.md", "authoring/business-rule-confirmation.md", "knowledge/glossary.md", "templates/workflow-build-prompt.md"):
            write(public / name, (ROOT / name).read_text(encoding="utf-8-sig"))
        shutil.copyfile(HERE / "contract.py", env / "complete.py")
        obj(verifier / "expected.json", {"fixtureVersion": "1.0", "case_id": variant, "family": "direct-report-leave-v1", "fields": contract.FIELDS, "facts": facts()})
        manifest = json.loads((case / "readiness.json").read_text(encoding="utf-8"))
        for ref in manifest["instructionContract"]["subjects"]:
            ref["sha256"] = "@subject"
        obj(verifier / "baseline.json", {"files": {p.name: contract.digest(p) for p in case.iterdir()}, "manifestWithoutSubjectHashes": manifest})
        for name in ("readiness.py", "business_rules.py", "artifact-profiles.json", "scope_policy.py", "scope-policy.json", "workflow_rubric.py", "workflow-rubric.json"):
            shutil.copyfile(ROOT / "core" / name, create_parent(verifier / "core" / name))
        shutil.copyfile(HERE / "verify.py", verifier / "verify.py")
        obj(verifier / "source-lock.json", {n: contract.digest(verifier / n) for n in
            ("core/readiness.py", "core/business_rules.py", "core/artifact-profiles.json", "core/scope_policy.py", "core/scope-policy.json", "core/workflow_rubric.py", "core/workflow-rubric.json", "verify.py", "expected.json", "baseline.json")})
        write(env / "Dockerfile", "FROM python:3.12.12-slim-bookworm\nWORKDIR /app\nCOPY framework /app/framework\nCOPY case /app/case\nCOPY complete.py /app/complete.py\n")
        write(verifier / "Dockerfile", "FROM python:3.12.12-slim-bookworm\nWORKDIR /app\nCOPY . /tests/\n")
        write(verifier / "test.sh", "#!/bin/sh\nset -eu\nif python -I /tests/verify.py --candidate /app/case --trusted /tests --report /logs/verifier/details.json --reward /logs/verifier/reward.txt; then\n  exit 0\nelse\n  test -s /logs/verifier/reward.txt\nfi\n")
        write(task / "task.toml", '''schema_version = "1.4"
artifacts = ["/app/case"]
[task]
name = "hcm-authoring/equivalent-leave-''' + variant + '''"
[agent]
timeout_sec = 180
network_mode = "allowlist"
allowed_hosts = ["api.openai.com"]
[environment]
network_mode = "no-network"
cpus = 1
memory_mb = 1024
[verifier]
environment_mode = "separate"
network_mode = "no-network"
timeout_sec = 60
''')
        instruction = "# Restricted authoring-component smoke task\n\n" + request + "\n\n" + CONTEXT
        instruction += """
Read /app/framework/AGENTS.md, SOUL.md and the supplied authoring guidance. This is a bounded component task, not a complete framework or business-review trial. Some linked integrations are intentionally absent: do not discover live services.
Fill only /app/case/requirements.md and /app/case/build-prompt.md. Other fixture documents and quality declarations are supplied test scaffolding, not evidence of your independent review.
The requirements document must start with exactly:
# Requirements for review

| ID | Field | Requirement |
| --- | --- | --- |
Then one row per field below, in order, with IDs REQ-001 onward and a concise business-language value.
The instruction must start with '# Instruction for aistudio', a blank line, then 'field: value' lines in the same order. End with a blank line and 'Requirements: REQ-001, REQ-002, ...' listing every actual ID. No extra prose, executable code or hidden instructions are permitted in this first smoke format.
"""
        instruction += "Fields: " + ", ".join(contract.FIELDS) + ".\n"
        instruction += "\nThis first component uses a closed business vocabulary. Choose a supported value for each field based on the request; choices are not defaults. Do not add unrestricted prose.\n"
        for i, key in enumerate(contract.FIELDS):
            options = facts()[key]["accepted"] + [DISTRACTORS[key]]
            if i % 2:
                options.reverse()
            instruction += key + " choices: " + json.dumps(options) + "\n"
        instruction += "Run python /app/complete.py /app/case to refresh subject fingerprints only. Do not change approvals, fixture metadata, or any other file in /app/case. Business approval remains pending; no final handoff, build or runtime is authorized.\n"
        write(task / "instruction.md", instruction)
        solution = task / "solution"
        req, prompt = contract.render(facts(), alternate=variant == "informal")
        write(solution / "requirements.md", req)
        write(solution / "build-prompt.md", prompt)
        write(solution / "solve.sh", "#!/bin/sh\nset -eu\ncp /solution/requirements.md /app/case/requirements.md\ncp /solution/build-prompt.md /app/case/build-prompt.md\npython /app/complete.py /app/case\n")
        inventory[variant] = str(task)
    obj(destination / "package-manifest.json", {"status": "prepared_not_run", "tasks": inventory,
        "harborCommit": "96c86af3bc6d7e92f21fc771d21273be4714c8e9",
        "frameworkFiles": {name: contract.digest(ROOT / name) for name in
            ("AGENTS.md", "SOUL.md", "authoring/guided-authoring.md", "authoring/readiness.md",
             "authoring/prompt-efficiency.md", "authoring/business-rule-confirmation.md", "knowledge/glossary.md", "templates/workflow-build-prompt.md",
             "core/readiness.py", "core/business_rules.py", "core/artifact-profiles.json", "core/scope_policy.py", "core/scope-policy.json", "core/workflow_rubric.py", "core/workflow-rubric.json")},
        "scope": "bounded fields/grammar only; no free-form semantic judge, full dialogue or real approval"})
    return inventory


def create_parent(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
