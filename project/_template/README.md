# Authoring workspace starter

New Workflow dossiers enable instructionContract.documentChecks policy workflow-document-checks-1.0. Populate the declared contiguous Markdown REQ/AT tables, acceptance headings, same-document control references and case-plan phase/evidence metadata before review. The scaffold is incomplete until actual case content replaces its examples. Remove the Workflow-only extension when explicitly creating another artifact profile; its separate review contract still applies. Legacy/paused dossiers are not silently migrated. Use the read-only readiness check, never a case-specific repair script as verification.

Classify the actual request under [scope control](../../authoring/scope-control.md), replace the scope hash placeholder with the active policy fingerprint and link reviewed subject evidence. Missing legacy scope blocks handoff; a template default/chat role claim grants no designer authority. Keep policy authority outside the case.

Copy this folder to `project/<customer-context>/<use-case>/` when starting a new local case. Replace identity placeholders in `state.json`; keep stage `intake` until the actual work advances. This is document workspace creation, not Studio or FSCR initialization.

Create the following artifacts as their stages require them:

| File | Source or purpose |
| --- | --- |
| `request.md` | Original request and [intake format](../../templates/hcm-intake.md) |
| `decisions.md` | Stable decisions, provenance, corrections, and dependencies |
| `requirements.md` | Observable REQ IDs and acceptance criteria |
| `workflow-spec.md` | Shared design using [specification/review](../../templates/workflow-spec-review.md) |
| `review.md` | Exact reviewed versions, actual reviewer/decision, unresolved proposals |
| `build-prompt.md` | [Workflow prompt format](../../templates/workflow-build-prompt.md) |
| `acceptance-tests.md` | AT IDs, synthetic inputs, expected results, evidence, not-run status |

Links above are relative to this starter; rebase them when copying into a deeper customer/use-case folder. For `project/<customer-context>/<use-case>/state.json`, set its `$schema` to `../../../schemas/project-state.schema.json`. Keep artifact references relative to the new workspace. Validate against [the state schema](../../schemas/project-state.schema.json).

Create `evidence/`, `runs/`, and `studio/` only when needed. Use supported package output paths. Preserve approved baselines and update state after meaningful changes. Start with empty artifact references rather than claiming files or approvals exist.

## Readiness manifest

Use manifest 2.0 and populate the six instruction subjects plus instruction-check.md. Technical criteria are aistudio obligations until verified. Approval needs current subjectDigest and instructionScope; keep buildReview separately pending.


## Instruction completion boundary

Follow [the separate instruction and build gates](../../authoring/readiness.md). Business users review behavior and acceptance outcomes, not APIs. INSTRUCTION_READY_FOR_REVIEW becomes INSTRUCTION_COMPLETE only after exact-version approval. Aistudio owns technical discovery, supported function creation and detailed build-prompt preparation; pending builder obligations do not imply instruction failure or build readiness.


The [generic lifecycle and separation of duties](../../authoring/lifecycle.md) reuse the same instruction markers across workflow/application, conversion, reporting and integration profiles. Builders own implementation detail; business owners approve meaningful outcomes. Future authoring profiles do not claim an executable backend.

## Managed builder preflight

Retain [builder-control.json](builder-control.json) when copying this starter. Its empty investigations array means no active investigation is registered. Before changes/runs, the managed aistudio launcher requires current instruction handoff, a compatible profile/mode and this index. Register consequential failure ledgers by case-relative path and SHA-256; stopped/invalid ledgers block native invocation. See [bounded investigation](../../integrations/builder-investigation.md). Auth recovery, metadata and local validation remain available; passing preflight grants no execution permission.

Managed native calls automatically create their ignored studio/.hcm-native-outcomes/ journal; no starter journal or manual registration is needed. Preserve its automatic failure records and use evidence-backed technical reconciliation rather than clearing them. See [native outcomes](../../integrations/native-outcomes.md).

## Choosing an application or outcome instruction

For new/resumed plain Apps enable instructionContract.assertionChecks with policyVersion app-assertion-checks-1.0 after preparing real assertion IDs/outcomes/REQ rationales. Each case-plan assertions list mirrors its expected outcomes; case-level requirementIds is the union of justified assertion mappings. Authored acceptance uses case headings, individual assertion headings and exact mapping/outcome/rationale text. This is an App structural extension, not the Workflow documentChecks flag or an automatic migration of paused cases. Semantic entailment and authorization remain review responsibilities.

For new/resumed plain Apps enable instructionContract.assertionChecks with policyVersion app-assertion-checks-1.0 after preparing real assertion IDs/outcomes/REQ rationales. Each case-plan assertions list mirrors its expected outcomes; case-level requirementIds is the union of justified assertion mappings. Authored acceptance uses case headings, individual assertion headings and exact mapping/outcome/rationale text. This is an App structural extension, not the Workflow documentChecks flag or an automatic migration of paused cases. Semantic entailment and authorization remain review responsibilities.

For a plain Agentic App also follow [D1–D10 App assurance](../../authoring/agentic-app-rubric.md). Remove Workflow-only rubric/documentChecks declarations, prepare the experience contract and actually assess a fresh App review. Pin it as instructionContract.appRubric before review/export. After aistudio discovery/design, prepare a separate build-stage assessment under buildContract.appRubric. Use the manual's prepare/check steps; generated scaffolds are unassessed. Keep fscr-intake.json and actual choice evidence. Fusion Claw remains on its separate current contract.

The default workspace remains a workflow starter. For an application, follow [experience authoring](../../authoring/experience-authoring.md), select agentic_application and prepare its companion from the application business-contract template. For Fusion Claw add autonomous_outcomes and use the outcome template. Do not copy placeholder values as decisions or reuse another case's approval. Keep technical discovery delegated and use the corresponding self-contained instruction template; no existing customer case is migrated automatically.

## Workflow rubric review record

After preparing all six instruction subjects and request/decision evidence, initialize and actually assess [the workflow D1-D7 record](../../authoring/workflow-instruction-rubric.md). Replace the readiness workflowRubric hash placeholder with its actual current hash; never copy a prior approval. The scaffold is unassessed, not a passing review. For application/outcome or authoring-only profiles remove this workflow-only reference and follow their applicable contract instead. Legacy workflows need explicit resumed review; no automatic migration.

Copy fscr-intake.json with this starter. Its not_offered/pending values intentionally block a favorable workflow assessment. Offer [the optional setup checkpoint](../../authoring/fscr-configuration-checkpoint.md), persist actual evidence and honor the choice. Skipping FSCR is valid and can earn full credit. Pin the completed checkpoint and referenced decision evidence in the workflow review; do not infer consent from copied defaults.

## Final business-rule checkpoint

Apply [business-rule confirmation](../../authoring/business-rule-confirmation.md) across Workflow, Agentic App and Fusion Claw before instruction generation/finalization. Require BUSINESS_RULES_CONFIRMED separately from exact-version instruction approval. The supported readiness/export route rejects missing or stale confirmation. Preserve existing baselines; migrate a resumed case only through explicit review, never by copying prior approval.

Use the [optional Spec Kit review checkpoint](../../authoring/spec-kit-review.md) before final confirmation. Keep the starter decision pending until the owner responds.
