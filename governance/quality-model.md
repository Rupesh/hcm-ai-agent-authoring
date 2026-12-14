# HCM AI Agent authoring quality model

Policy: `hcm-authoring-quality-0.1`. This is an original project-specific model, not an imported skill, scoring table or governance script. It is an optional advisory human assessment of an authoring dossier. It is separate from the mandatory instruction-quality gate. The initial weights and review thresholds are governance choices to calibrate with representative trials, not empirically proven predictors of production quality.

## What is assessed

| Dimension | Weight | Review question and expected evidence |
| --- | ---: | --- |
| Business design | 25 | Are intended users, population, business rules, transfers/assignments, dates and allowed actions explicit and internally consistent? Inspect decisions, requirements and exclusions. |
| Fusion feasibility | 20 | Do supported capabilities and configuration establish the required population, schemas, paging, units and identifiers? Distinguish a catalog candidate from a usable contract/setup result. |
| Data permissions | 15 | Are requester grants, permitted records, recipient authority and minimum disclosure established without relying on role labels or credentials as proof? |
| Failure behavior | 15 | Are incomplete/no-record/no-qualifier, ambiguous input, overlap, dependency and notification retry/uncertain-result paths specified and testable? |
| Evaluation design | 15 | Do cases expose success, missing information, scope/access boundaries and dependency failure, with observable outcomes and honest execution states? Is requirement/risk coverage traceable? |
| Instruction usability | 10 | Can the code assistant act on an unambiguous, scoped, versioned instruction without guessing, depending on internal seeds or confusing discovery with build permission? |

Use ratings **0–4**: 0 means evidence demonstrates an unacceptable design, 1 major deficiencies, 2 material gaps, 3 adequate for the declared stage, 4 strong and challenged against the relevant boundaries. Each rating needs a named human review, date, rationale and fingerprinted evidence. A missing assessment is **null**, not 0. Do not generate ratings from file counts, document length, fluent text, unit-test totals or an assistant's desire to pass.

Points = dimension weight × rating / 4. Sum only when all six dimensions have valid reviewed evidence. Never renormalize around an unknown dimension or omit it from the denominator.

| Complete score | Meaning |
| --- | --- |
| 85–100 | REVIEW_CANDIDATE: document-quality threshold met; check all independent readiness/approval conditions |
| 65–<85 | NEEDS_REVISION |
| <65 | MAJOR_REWORK |
| Any dimension unassessed | UNASSESSED; score and band are null |
| Missing/stale/invalid evidence or review attribution | EVIDENCE_INVALID; no quality score/band |

A score is not a final pass, a runtime success rate or a release grade. Even 100 cannot override an unresolved critical readiness criterion or missing exact-version approval. The separate instruction and build gates still apply to their own criteria. The scorer validates recorded declarations and references, not the truth of the reviewer's statements or a cryptographic human identity.

## Evidence and case contract

Each use case has `quality-review.json`, referenced from state, and `quality-cases.json`. Structure is described by [the schema](../schemas/quality-review.schema.json); [the checker](../core/quality.py) enforces stage/version, fingerprints, required dimensions and case categories. Initial records are unassigned and unassessed.

Fingerprint the actual current requirements, specification and evaluation plan as reviewed subjects. For each assessed dimension record local evidence references with SHA-256, rationale and rating. A changed source or mismatched business version invalidates the current score instead of silently carrying it forward. No source content is executed by this checker.

The four minimum case categories are successful request, missing information, scope/access boundary and dependency failure. Each case needs an input, observable expected outcomes and an execution state. Use `not_run`, `pass`, `fail` or `blocked`; recorded execution/blocked results need fingerprinted evidence. Missing environments/permissions are blocked, never passed. Documented expected outcomes are not actual outputs. A failed or blocked case prevents review eligibility without converting the document score into a runtime-failure score.

This pre-prompt model assesses evaluation **design**. It may label a fully assessed dossier a review candidate while explicitly reporting its behavioral cases NOT_RUN. That is not evidence that those cases passed. Generated-workflow runtime/security/delivery tests are separately required after authorized building; avoid circular pre-build runtime requirements. Keep local unit tests of the governance software distinct from agent evaluation results.

## Change history and review

Before a substantive enhancement, preserve the prior review report and source fingerprints using `core/quality.py --snapshot quality-history/<new-name>.json`; snapshots use exclusive creation and are never overwritten. After the change, refresh evidence, record a new human assessment and identify the before snapshot with its hash. A merge records at least two predecessor reviews. Do not call an enhancement/merge a quality improvement without assessed before/after evidence; a prior unscored snapshot remains valuable history but cannot prove a numeric improvement. Do not relabel an enhancement as initial merely to avoid this comparison.

The instruction readiness/export path uses the seven documented instruction-quality checks, source fingerprints and exact-version business approval. It does not require this optional numeric human review; absence remains UNASSESSED, not a pass. The standalone scorer retains its original evidence rules. Updates to the model itself require a policy-version change, documented rationale and affected re-evaluation; retain old reports under their original policy so incomparable scores are not presented as measured improvement.

## Operating boundary

The separate [platform measurement proposal](measurement-plan.md) considers authoring effort, early completeness, adoption, operational friction and eventual business outcomes. It does not change this scoring policy, create automatic ratings or establish production value from a document score.

This introduces no Fusion calls, new OAuth implementation, skill installation, model grader or registry-to-matrix generator. It is a small local evidence-quality control suited to this framework. The user remains in one Codex conversation. The assistant may prepare evidence and leave ratings unknown; it must not fabricate a human review. Follow [the configuration manual](../docs/configuration-user-manual.md) for command use and [production readiness](../docs/production-readiness.md) for release evidence.


## Integration change - 2026-11-21

The numeric v0.1 scoring arithmetic and evidence rules are unchanged. Its previous use as a mandatory pre-instruction blocker is retired by instruction-quality-1.0. Technical feasibility/permission criteria stay pending until verified at the build stage; this model must not force functional users to rate APIs or make prompt preparation duplicate aistudio discovery. Preserve historical unscored reports without inventing a rescore or measured improvement.

## Separate workflow instruction rubric

The [workflow-specific D1-D7 assessment](../authoring/workflow-instruction-rubric.md) is a different, mandatory evidence contract for workflow instruction review. Its 0–2 ratings/32-point maximum are not combined with this six-dimension advisory human model or compared as the same metric. Existing quality.py arithmetic and historical records are unchanged; neither model replaces functional approval, native capability proof or ATLAS outcomes.
