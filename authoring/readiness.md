# Instruction completion and build readiness

Apply [scope control](scope-control.md) first. Current checks require domain/purpose, active policy fingerprint and reviewed subject evidence; scope joins the approval digest. Legacy cases need explicit new-version review. This supersedes earlier workflow-digest compatibility for dossiers adding scope: old digests remain reproducible, but legacy cases cannot bypass the current gate.

Policy: `instruction-quality-1.0`; readiness manifest `2.0`. This replaces the earlier combined gate. The authoring framework delivers a complete instruction for the assigned technical builder to prepare an implementation plan/build prompt. For workflow and agentic-application profiles the current builder is `aistudio`. It does not finish technical discovery or implement artifacts before completing that instruction. See the generic [lifecycle and duties](lifecycle.md) and registered profiles in core/artifact-profiles.json.

## Ownership and stopping point

The functional user decides business purpose, users, record boundaries, actions, business rules, results and exceptions. Ask focused questions only when an answer changes that behavior. Offer the optional configuration checkpoint, then use FSCR for selected setup facts only within the recorded user choice and supported routes; declining is valid. Do not turn intake into API, endpoint, schema or function design discussions. Optional prior technical evidence is context, not a compulsory research phase.

The assigned technical builder owns technical discovery, supported business-object/function selection and creation, field/schema/pagination binding, artifact authoring and validation (aistudio for current workflow/application work). Builder/security/integration owners verify actual access, recipient disclosure and email setup. Reuse read-only package repositories with writable project outputs. Resolve technical facts internally; return to the business user only when a discovered limitation requires a real business choice. A known unsupported requirement cannot be hidden as ordinary deferred work.

## Instruction gate

Plain Agentic Apps additionally require the [D1–D10 App rubric](agentic-app-rubric.md): 90% plus passing hard gates and no unresolved Critical/Major findings. Instruction obligations and actual builder design evidence are assessed separately. Existing App dossiers require explicit resumed review; Fusion Claw and Workflow retain their separate policies. Preparation never manufactures review scores or approval.

Inventory consequential business choices early. Preserve sources, decisions and corrections. Select applicable employee-data, absence-metric and notification features. All selected **business** criteria must be resolved with decision evidence, including transfers/assignments, metric/window/episode rules, recipient/content, empty/partial/failure/retry outcomes and scope guardrails. Unresolved business rules block completion.

Choose the artifact profile and compatible logical builder route internally from the requested outcome. Common and profile-specific business criteria are mandatory; domain/feature details apply only where relevant. Conversion/reporting/integration profiles currently support authoring only, not a verified executable backend.

Every selected technical criterion must either be actually verified with appropriate evidence or remain explicitly pending with `instructionDisposition=builder_stage`, `stopRule=verify_before_use`, a responsible technical builder owner, finding, next action and `handoffEvidence`. Delegation is not evidence of capability. These pending obligations do not block instruction review/export. They continue to block the relevant technical build/execution readiness.

First complete [final business-rule confirmation](business-rule-confirmation.md) and require BUSINESS_RULES_CONFIRMED for Workflow/App/Claw. Then generate the instruction and prepare six fingerprinted subjects: requirements, shared specification, self-contained instruction (`build-prompt.md` is the retained compatibility filename), acceptance tests, plain-language business review and builder obligations. Fingerprint a minimum case plan covering success, missing information, scope/access boundaries and dependency failure; never record an execution pass without actual evidence. Record the seven checks in `instructionContract`: business clarity, decision consistency, requirement coverage, acceptance outcomes, builder handoff, execution boundaries and self-contained usability. Each needs an actual documented finding, evidence and pass status. The checker validates declarations, file fingerprints and requirement-ID coverage; it is not an independent semantic evaluator. Do not manufacture findings or human approval. A passing checklist is not a numeric quality score or runtime pass.

## Observable markers

| Check | Passing marker | Meaning |
| --- | --- | --- |
| `--purpose instruction_review` | `INSTRUCTION_READY_FOR_REVIEW` | Business choices, current instruction checklist, traceability and explicit technical obligations are complete; present the business review |
| `--purpose instruction_handoff` | `INSTRUCTION_COMPLETE` | The functional owner approved the exact current instruction/specification version and instruction scope; the instruction is ready for aistudio |
| `--purpose build` | `BUILD_READY` | Separate technical prerequisites and exact technical build-scope approval are evidenced; this is not proof artifacts were built, tests passed or publication was approved |

Legacy command purposes `review` and `handoff` are aliases for the instruction checks. Manifest 1.0 fails with a migration message; do not silently reinterpret old approvals. Missing/stale required subjects, failed quality checks, absent delegation, known unsupported requirements or unresolved business rules fail closed. Pending instruction approval returns `INSTRUCTION_AWAITING_APPROVAL`. Other instruction defects return `INSTRUCTION_NEEDS_WORK`.

`export` always checks instruction handoff and writes a new file under the use-case `handoff/` directory without overwrite. No service, build or email runs. Instruction approval is not build approval. Keep review.instructionScope/business_owner and buildReview.buildScope/technical_reviewer separate. Approval subjectDigest covers the six subjects, case plan, selected features, artifact profile, builder route and separation policy; changing these requires new approval. The starter requires distinct named instruction/build approvers; case-specific separation policy must be explicitly reviewed. Platform controls still own real identity and permissions. Silence, an earlier partial answer and a request to prepare an instruction do not approve its new exact version.

## Builder handoff and build boundary

The instruction asks aistudio to discover and verify capabilities, prepare its detailed build prompt/design and stop with `BUILD_PLAN_READY_FOR_REVIEW`. It carries complete business rules, acceptance outcomes, permissions requirements and execution limits. Only after the applicable review/authorization may it create artifacts using its supported commands. New BO/function creation follows its declared creation gates. Never modify either package repository or invent unsupported commands/fields.

Technical blockers stay in a builder appendix with owner and required evidence. An actual unsupported capability, permission failure or business conflict is reported accurately in business language. Do not claim support from an object name or configuration assumption. Do not create artifacts, query employee data, send email or publish merely to obtain an instruction completion marker.

## Quality, tests and change control

For new workflow instructions, [prompt-efficiency review](prompt-efficiency.md) supplies concrete review topics for the existing seven checks. Its [record](../templates/workflow-prompt-review.md) covers intent/inputs/scope, reuse, lean design, effects, outputs and tests. Business gaps still block instruction completion; proposed topology budgets and capability verification remain builder-owned obligations. This guidance does not change manifest policy/version, retroactively invalidate approved cases or create an extra completion marker. The checker validates declarations and fingerprints; it does not automatically prove prompt efficiency or workflow correctness.

The separate [artifact quality gate](../integrations/aistudio/quality.md) checks assessed workflow/BO contracts before native validation/save and after successful saves. Keep it separate from INSTRUCTION_COMPLETE, business approval, runtime evidence and BUILD_READY. It adds no API questions or technical scoring burden for functional users. Other profiles need their own assessed builder contracts.

The deterministic seven-check contract is mandatory for instruction completion. The optional numerical human review in `core/quality.py` remains a separate advisory assessment; its null ratings stay unassessed and never become an automatic pass or an artificial blocker requiring a functional user to score APIs. Its scoring rules are unchanged. If an enterprise deployment adopts additional human QA sign-off, record that explicit policy separately.

Preserve before/after versions. Changes invalidate instruction fingerprints and affected exact-version approval. Reconcile requirements, instruction and acceptance cases. Component tests of the gate are distinct from conversational evaluations and generated-workflow runtime tests. Run the latter at their appropriate authorized stage; authored cases remain not run.


## Hardened export and separate technical subjects

Assessment/export pins the instruction to the exact fingerprint-verified bytes, using immutable cached inputs and a sealed snapshot. A directory alias retarget cannot select a new instruction after the check. A committed export contains the exact verified instruction snapshot and returns a content-hash/approved-digest receipt. Publication is staged, flushed and atomic without clobbering an existing name; unsupported filesystems fail closed. Caller receipt capture and interruption recovery are described in manual section 21. OS/filesystem power-loss durability is not claimed.

BUILD_READY requires a buildContract (build-review-1.0) with the actual plan and reviewed artifact hashes, exact technical evidence and approval-evidence hashes and dependency versions, plus state.buildContext/environment/identityScope and actual execution modes. buildReview.subjectDigest is computed with build_subject_digest, distinct from the business instruction digest. Technical scope/evidence/context changes invalidate technical review without reopening unchanged instruction approval. Old build approvals cannot be silently upgraded by copying the instruction digest. Pending build review still permits instruction completion with explicit builder obligations.

Instruction contract subjectRoles binds all six document roles to their reviewed paths, must match state.artifacts, and participates in subject_digest. A file-set match alone cannot authorize role reassignment. Legacy approvals require actual renewed review after adding this binding.


## Builder ownership after instruction completion

After INSTRUCTION_COMPLETE, aistudio owns all workflow/application capability discovery, supporting local artifacts and build validation. Do not invoke FSCR or route technical gaps back to FSCR in that stage. The approved instruction carries the established business/configuration facts; aistudio verifies what it needs through its own supported routes. Reopen authoring only for a genuine business requirement change, with a new version and review.

## Application and outcome companion (24 November 2026)

The agentic_application profile now requires [the experience contract](experience-authoring.md), fingerprinted through instructionContract.experienceContract. The autonomous_outcomes feature adds Fusion Claw business and delegated technical criteria. core/experience.py enforces completeness, critical-fact anchors, effect/mode consistency and conditional acceptance coverage within the same snapshot/export boundary. These checks supplement the seven findings, not independent semantic or runtime proof. New application subject digests require real renewed review of legacy app instructions. Existing workflow profile/digests and completion markers are unchanged.

## Workflow D1-D7 evidence extension — 24 November 2026

The workflow profile now requires instructionContract.workflowRubric (case-relative path/hash). [The contract](workflow-instruction-rubric.md) defines instruction-stage source-grounded judgments, conditional applicability and score/evidence rules. Readiness reports workflowRubric separately; missing/invalid/unresolved assessment produces a workflow_rubric issue. The assessment reference joins the workflow approval digest; record, source, context or rubric drift requires actual reassessment and affected exact-version approval. Preserve old baselines; do not auto-migrate paused cases. D4/D6 assess explicit builder obligations here, not native verification. The older six-dimension numerical model remains separate/advisory; the seven base instruction checks remain mandatory. This supersedes earlier statements that no additional workflow-specific evidence is required.

## Optional configuration opportunity during intake

### Read-only Workflow document checks

New Workflow scaffolds declare instructionContract.documentChecks = {"policyVersion":"workflow-document-checks-1.0"}. On configured cases, instruction_review and instruction_handoff enforce [structural document checks](../core/workflow_documents.py) on already fingerprint-checked subjects and the pinned case plan. The declaration joins the instruction approval digest. The checker validates both mapping directions, matching AT headings/case IDs, contiguous table rows, defined/unique controls and per-case phase/owner/backend/evidence metadata. It never edits mappings, updates hashes, carries forward semantic judgments or invokes packages. Check phase classification and assertion entailment through actual prose review. No score/marker changes.

Use authoring/authoring-review, builder/aistudio-static and runtime/oracle-atlas as phase/backend pairs, with explicit evidenceOwner and requiredEvidence. Do not conflate static/design and authoring checks with native runtime results. Legacy dossiers without the declaration report not_configured; that is no evidence of these checks. Explicit revision/reassessment is required to enable the extension, and no paused case is migrated. A failed check is preserved; repairs and subsequent actual reassessment are a separate versioned change, followed by ordinary exact-version approval.

Apply [the FSCR checkpoint](fscr-configuration-checkpoint.md) before final business review. The opportunity and recorded disposition are required; FSCR use is optional. Declined and guidance-only choices can earn full credit. Workflow rubric policy 1.4 requires a pinned fscr_intake source and D2.fscr_intake finding; unassessed scaffolds may precede the offer. A valid declined checkpoint must not be treated as missing technical evidence or make the user use FSCR. Unresolved business conflicts still block completion. This adds workflow evidence enforcement only; it does not add a marker, modify application/outcome validators or grant package permissions.

## Final business-rule checkpoint

Apply [business-rule confirmation](business-rule-confirmation.md) across Workflow, Agentic App and Fusion Claw before instruction generation/finalization. Require BUSINESS_RULES_CONFIRMED separately from exact-version instruction approval. The supported readiness/export route rejects missing or stale confirmation. Preserve existing baselines; migrate a resumed case only through explicit review, never by copying prior approval.
