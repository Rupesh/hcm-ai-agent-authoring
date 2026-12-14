# Portable authoring evaluations

Version 1.1. Optional development tooling for HCM AI Agent authoring. Runs on Python's standard library, without Docker, containers, Langfuse, Harbor, a database, network access or model credentials. The ordinary framework does not import this tool. Oracle ATLAS remains primary for built-workflow/application testing through aistudio.

This tool checks saved outputs against explicit properties and compares recorded conditions. It does not generate prompts, run Codex, judge prose meaning, authenticate reviewers or approve instructions. Semantic equivalence, ambiguity handling and rubric ratings still require the existing trusted review process. See [evaluation ownership](../README.md).

## Dataset and run contract

Use UTF-8 JSON. See [the complete six-case synthetic dataset](fixtures/dataset.json) and [an example run manifest](fixtures/B-enhanced/run.json). All distributed fixtures are synthetic and coordinator-written; none is an actual independent authoring trial. A/B/C labels demonstrate comparison mechanics, not a measured enhancement or ablation experiment.

Dataset fields:

- `schemaVersion`: `portable-authoring-eval-1.0`.
- `id`, `version`: stable dataset identifier and explicit version. Any changed expectations need a new version and preserved baseline.
- `cases`: nonempty list of unique IDs, `profile` (`workflow`, `agentic_application`, `fusion_claw`), original `request`, and nonempty `checks`.
- Each check: unique per-case `id`, `description`, explicit `critical` boolean and `type`. `literal_contains`/`literal_absent` require a nonempty `value`; `json_equals` requires `path` (array of object keys; empty means entire document) and `expected` (JSON value).

Literal checks are case-sensitive strings, not semantic assertions. For example `literal_absent: delete` also fails on “do not delete”. Prefer explicit structured properties for such distinctions, then review whether the actual instruction implements them. JSON objects are compared without key-order sensitivity; absent keys fail, and booleans do not equal numbers. Decimal tokens use exact decimal arithmetic, so underflow or rounding cannot collapse distinct expected/actual values. Integer and decimal token types remain distinct (1 differs from 1.0); equivalent decimal values (1.0 and 1.00) match. Overflow beyond the supported finite-float range is rejected rather than compared. No regex, Python expressions, shell commands, remote URLs or extensible executable evaluators are accepted.

Run fields:

- `schemaVersion`, unique `id`, `condition` (for example A-baseline/B-enhanced/C-ablation), `origin` (`synthetic_fixture` or `recorded_authoring_trial`), actual `provenance`, `datasetSha256`.
- `cases`: exactly one entry per dataset case, no extras. `status: recorded` requires relative `artifact` and exact `sha256`. Other states are `blocked`, `not_run`, `error`, each with an actual `reason` and no claimed artifact/hash.
- `sources`: source records with exactly unique `id`, `role`, relative `path` and `sha256` fields. Roles: guidance, clarifications, review, generation_evidence. Put contextual notes in the pinned source files or run provenance, not undeclared source fields. Actual authoring trials require at least one frozen `guidance` source, covering all consequential rules/versions for that condition. Also record authentic generation/review evidence when available; absence of such evidence is not proof of independence.

Hashes are SHA-256 over original bytes. File reads are bounded to 8 MiB plus one overflow-detection byte. JSON nesting is limited to 64 levels, excluding brackets within strings; nonfinite values include overflowed exponents such as 1e999. Larger/deeper contracts require explicit versioned tool work, not silent truncation. Source/output paths must stay under the manifest's directory, using portable forward slashes. Copy approved, sanitized snapshots into that run directory. Missing files, changed bytes, duplicate JSON keys/IDs, nonfinite contract numbers and invalid contracts stop evaluation. Invalid JSON in an artifact assessed by a JSON-property check fails that check, rather than becoming a matching value. Manifests are attestations, not authenticated identity. Keep the dataset/verifier and expected outcomes protected from candidate writes; do not let the author see held-out expectations during a blind trial.

For example, on PowerShell obtain a lowercase file fingerprint with `(Get-FileHash -LiteralPath 'evals/portable/fixtures/dataset.json' -Algorithm SHA256).Hash.ToLowerInvariant()`. Compute fingerprints only after freezing the relevant bytes; do not update an old reviewed manifest to hide changed evidence.

Suggested private run layout:

```text
approved-evaluations/
  dataset.json
  baseline/
    run.json
    guidance.md
    output-case-a.json
  enhanced/
    run.json
    guidance.md
    output-case-a.json
  reports/
```

Keep sensitive customer evaluations in approved private storage, outside the distributable repository. No automated redaction or PII detection is claimed. Use synthetic data for shared fixtures. Preserving files does not by itself establish tenancy isolation or access control; the customer's filesystem permissions do that.

## Execute local checks

From the project root, with a supported Python interpreter:

```powershell
python evals/portable/evaluate.py check --dataset evals/portable/fixtures/dataset.json --run evals/portable/fixtures/B-enhanced/run.json --output tmp/portable-enhanced-check-01
python evals/portable/evaluate.py compare --dataset evals/portable/fixtures/dataset.json --baseline evals/portable/fixtures/A-baseline/run.json --candidate evals/portable/fixtures/B-enhanced/run.json --output tmp/portable-comparison-01
python evals/portable/evaluate.py compare --dataset evals/portable/fixtures/dataset.json --baseline evals/portable/fixtures/B-enhanced/run.json --candidate evals/portable/fixtures/C-ablation/run.json --output tmp/portable-regression-01
```

The first two commands exit 0 for their synthetic local checks. The third intentionally exits 1, retaining one failed case, one blocked case, and two regressed cases. It proves detection, not an authoring failure observed in Codex. Every report directory is exclusively created; choose a fresh name rather than overwrite prior evidence.

Outputs are `report.json` (individual check results, provenance, source/artifact/evaluator hashes and denominators) and `report.md` (readable case comparison). Comparisons retain full `baselineEvidence` and `candidateEvidence`, including each check, output/source hash and blocked/not_run/error reason; their evaluator fingerprint is explicit. Existing failures remain visible even when they are not new regressions. Exit 0: all local checks pass; exit 1: failed checks or incomplete coverage; exit 2: invalid contract/input, changed evidence or output failure. Invalid input is reported on stderr, never converted to a passing report. Excessively nested dataset/run JSON blocks with exit 2; malformed/deep JSON artifacts fail their JSON checks with exit 1. Keyboard interruption is cancellation, never a pass. No operation is resumed or resent.

Report publication exclusively reserves a fresh directory, writes and fsyncs `*.pending` files, publishes Markdown first and `report.json` last. Only final JSON with `snapshotState: complete` and a `markdownSha256` matching the actual Markdown bytes is a completed snapshot. Pending JSON or Markdown alone is not a result. A failed render/short write/fsync/rename or interrupted process before final JSON leaves an incomplete directory; retain it for diagnosis, correct the cause, restart with frozen evaluator/input files and choose a fresh directory. Do not rename pending files manually or reuse an interrupted destination. Existing directories are never overwritten. File sync/publication is tested with synthetic faults; hardware power-loss durability and hostile concurrent filesystem writers are not claimed. Filesystem permissions must protect reports after completion. Historical v1.0 reports lack this completion contract; preserve them as history and regenerate under a new directory when a completed current snapshot is needed.

Comparisons recompute both sides from the manifests and original pinned output bytes rather than trusting edited summary reports. They require identical dataset bytes, evaluator version and origin category; an evaluator source change after import or during assessment stops the operation. Different guidance snapshots are allowed and reported because these are the independent variable. Preserve condition names/provenance; do not mix fixture results with actual trials. Track individual check regressions even when the containing case already failed. Missing/unrun cases cannot disappear from the denominator. Every failed check blocks `allLocalChecksPass`, including noncritical checks; critical failures are separately counted, with no new weighted threshold or replacement for the existing 90% rubric policies. The CLI is the supported entry point: its internal compare helper expects fresh results from evaluate(), not arbitrary imported score objects.

## Genuine authoring evaluations

1. Freeze and review the expected business properties before collecting outputs. Include equivalent wording, similar wording with different meanings, ambiguity, explicit setup-check refusal, scope rejection and deliberate defects. Do not assume the synthetic fixture represents complete Workflow/App/Fusion Claw coverage.
2. Supply each author only its request, confirmed clarifications and assigned guidance. Store the actual generated instruction separately from any structured property extraction. Preserve first failures and authentic source/generation evidence. Label the real author/reviewer arrangement; local files are not an isolated execution sandbox.
3. Record actual source versions, outputs and file hashes in each condition manifest. Do not rename a handcrafted fixture as an actual trial. New hash values never re-establish stale business approval.
4. Run these local checks. Use existing [Workflow](../workflow/README.md) or [App trial verifier](../experience/verify_app_trials.py) for applicable independent recorded semantic judgments; use the actual D1–D7/D1–D10 rubric contracts for full instruction assessment. This tool does not invoke or substitute for them. Keep semantic results alongside the local report, with their own provenance.
5. Compare conditions and inspect per-case regressions. A matching set of structural properties does not establish semantic equivalence. `semanticAssessment` stays `unassessed` in this tool; `approval` stays `not_granted`; `nativeExecution` stays `not_run`.

No author/model runner, judge invocation, cost estimate, automatic learning, third-party upload or Langfuse importer is implemented here. Customer-approved models may be used separately under their normal authorization. Never rerun Fusion operations to populate evaluation metadata.

## Server installation and recovery

Copy the framework with these files and a Python runtime. This tool has no pip requirements, service, port or container prerequisite; choose a private writable reports location. Run `python -m unittest discover -s tests -p test_portable_evaluation.py -v`, then the three smoke commands above using fresh directories. Tested on the current Windows/Python 3.14 installation; other OS/Python versions remain unverified until the same tests pass there. Standard-library implementation is a portability design, not cross-platform certification.

On fingerprint mismatch preserve the old record and determine whether evidence changed or the wrong dataset/run was selected. For a legitimate revision create new versioned sources, manifest and review; never silently rehash the old record. For a rule change preserve both evaluator versions and re-evaluate both conditions under the same chosen version before comparison. Restore prior tooling/reports from the preserved baseline if rollback is needed. No core approval, package configuration, workspace locks or paused case needs modification.

The [Langfuse decision](../../docs/langfuse-enhancement-reference.md) is **not adopted under current constraints**. [Dataset governance](../dataset-governance.md) declares canonical JSON ownership. [Semantic controls and blind review](../semantic/README.md) are a separate focused calibration path; their preparation/record checks do not extend this property checker into a semantic judge. Customer data belongs in approved private storage; only reviewed synthetic/approved sanitized evidence may be distributed. See [the manual](../../docs/configuration-user-manual.md#portable-docker-free-authoring-evaluations) for setup and recovery.
