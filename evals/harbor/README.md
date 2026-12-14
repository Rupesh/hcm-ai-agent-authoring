# Optional Harbor authoring-evaluation proof of concept

24 November 2026 dependency update: synthetic fixtures now carry a reviewed HCM scope declaration. The trusted verifier copies/pins scope_policy.py and scope-policy.json alongside readiness.py; none is candidate-writable verifier code. The baseline authoring gate does not grant designer authority or native execution. Earlier smoke records remain historical evidence. No Docker/remote trial is enabled by this update.

Implemented 22 November 2026. **Current authorized scope: local verifier smoke only.** Local Docker is unavailable by user constraint; no remote environment is available. Do not propose installing Docker/WSL as remediation. Harbor itself is not installed and no container, remote job, Codex/model trial, Fusion call or email has run.

Oracle ATLAS remains primary for built workflows/applications. This optional code is not imported by normal operation. Follow [evaluation ownership](../README.md) and [the tool boundary](../../docs/decisions/evaluation-tool-boundary.md).

## Implemented scope

- `prepare.py` assembles three disposable Harbor-format tasks: formal, informal and reordered versions of one complete synthetic manager-leave request. Other business facts, dates and permissions are identical.
- `contract.py` defines a public 14-field, closed-vocabulary output format. The actual requirements and build instruction are both parsed in full; extra instructions/prose are rejected. This is a restricted authoring-component exercise, not an unrestricted natural-language prompt evaluator or a full customer dossier review.
- `verify.py` checks hidden expected meaning, immutable fixture metadata, pending approval and a pinned copy of the real `core/readiness.py`. Candidate code is never imported or executed. Structural readiness and interpretation are graded separately.
- `run.py smoke` executes the verifier in isolated Python subprocesses using reference outputs and deliberate mutations. It compares variants only after each independently passes. These are verifier component executions, not Codex trials.
- Generated tasks explicitly select a separate verifier and declared artifacts. Expected answers, verifier code and reference solutions are absent from the agent image context. The package is checked locally; provider/container isolation has not been tested.

Remaining fixture documents and seven quality-check declarations are explicitly synthetic scaffolding, not evidence that an agent independently produced/reviewed six complete artifacts. Reference outputs are not model responses. Codex interpretation, free-form prose, adaptive clarification and human approval authenticity remain outside the smoke evidence.

## Run locally

From the framework root with Python 3.12 or later:

```powershell
python evals/harbor/run.py smoke
python evals/harbor/run.py preflight
```

The smoke writes fresh tasks, candidates and reports under ignored .local/ output. It uses standard-library Python without Harbor, Docker, model keys, FSCR or aistudio. A smoke pass includes expected negative/blocked outcomes. Retain the generated report for its exact source fingerprints; never place credentials or real HCM data in tasks/results.

## Trust and coverage

Three known-correct references must pass, including permitted output paraphrases. Twelve negative candidates must fail: scope expansion, writes, date/display-limit changes, privacy loss, extra effects, equally wrong requirements/instructions, conflicting extra prose, invented approval, candidate verifier code, stale fingerprints and oversized input. A changed trusted checker must be blocked with no valid reward. A structurally valid dossier can still fail interpretation.

The grader normalizes controlled fields in both actual normative documents against verifier-only expectations. It does not use whole-prompt equality or trust candidate self-reported meaning. The bounded grammar prevents ungraded prose hiding a conflicting instruction; it does not prove understanding of arbitrary prose. Unsupported vocabulary fails this format contract, not a universal semantic test.

The intended native boundary is a separate verifier image, transferring only `/app/case`. Trusted-source hashes detect accidental changes, not a party controlling the verifier image. Local subprocess checks do not establish container security. Provider isolation, image digests, model access and Codex tool/configuration parity remain unverified.

## Deferred native Harbor smoke

`run.py harbor-smoke` records preflight first. Under current constraints it is blocked; it does not install tools, start Docker, select an account or run a model. No remote trial is within the current local-only scope. Optional `.venv/` dependencies and generated `.local/` outputs are ignored and independent of production.

`requirements-dev.txt` pins the reviewed Harbor Git commit for future optional installation. Generated Linux build descriptions use a version-tagged Python base; digests/remote compatibility remain unverified. These describe a possible remote sandbox, not a requirement for local Docker. Future provider selection and native execution need their own scope and verified setup. The first native job is one reference-solution (`oracle`) trial, not an Oracle Fusion operation; a Codex trial additionally needs a pinned CLI environment and approved model access.

The proposed 36-trial benchmark, free-form semantic AI judge and production runtime integration are not implemented. Paused cases remain untouched.

## Workflow-rubric boundary — 24 November 2026

Trusted verifier dependencies now include workflow_rubric.py and workflow-rubric.json. The original restricted grammar fixture intentionally has no full D1-D7 assessment: smoke success means its narrowly expected interpretation/integrity outcomes matched, while instruction review/handoff remain blocked by workflow_rubric (and pending business approval). It must not synthesize a semantic score or relax unrelated readiness errors. Historical smoke results retain their original meanings. No full-rubric/independent model trial or Docker/provider execution is introduced here.

## Final business-rule checkpoint boundary — 15 December 2026

Trusted verifier dependencies also include business_rules.py. The restricted smoke fixture has no actual business-owner confirmation, so its exact expected readiness blockers now include business_rules as well as workflow_rubric (and pending instruction approval at handoff). Smoke success is limited to interpretation/integrity checks; it never creates confirmation or a handoff-ready dossier. Historical fixtures/results remain unchanged.
