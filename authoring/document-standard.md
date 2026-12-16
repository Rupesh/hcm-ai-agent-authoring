# Document generation standard 1.0

Workflow, Agentic App and Fusion Claw share this presentation standard. The coordinator runs it locally. Functional users receive a readable index and the relevant review documents without installation or commands.

## Case layout

Keep one private case directory per revision. Resolve sources through state.json and readiness.json. Keep requests, decision evidence, assessments and responses private. Reserve the business-review role for the functional instruction review. Keep any earlier requirements summary separate. New business-rule preparation uses confirmation policy 1.2.

Generated copies live under `documents/<first 16 characters of the business snapshot digest>/<stage>/`. Use the returned directory and index.md to locate a review. Do not infer the active version from a filename. Each set includes a manifest.json with the complete snapshot, case, versions, stage and file hashes.

| File | Purpose | Available from |
|---|---|---|
| index.md | Document links, traceability and approval scope | Business review |
| business-rules.md | Decisions, proposals, open questions, builder work and decision requested | Business review |
| requirements.md | Business outcomes by requirement ID | Business review |
| workflow-spec.md | Specification for the selected path | Business review |
| business-review.md | Functional review of the instruction | Instruction review |
| acceptance-tests.md | Cases and expected results | Instruction review |
| builder-obligations.md | Deferred technical responsibilities | Instruction review |
| build-prompt.md | Detailed instruction for review | Instruction review |

Every Markdown file begins with its role title and document details in the same order. Case, authoring path, requirements version, specification version, business rule version and stage status are mandatory. Confirmed rules and approved instruction copies identify the reviewer and date. The rules page distinguishes original proposals from intake decisions. Other documents use Content then Review scope. Keep all substantive source text below the source title. Use one-line rules and question text. The index always lists documents, traceability and approval scope in that order.

## Coordinator sequence

1. Use the [business confirmation process](business-rule-confirmation.md). Standard preparation emits the business set and pins the formal review. Present that exact review before recording an owner response. Confirmed requirements alone never authorize instruction approval.
2. After business confirmation, complete the instruction, associated evidence and rubric. Run `python -B core/readiness.py generate --workspace CASE --purpose instruction_review`. The instruction directory is published for owner review only after the checks succeed. Present the functional review and detailed instruction. Capture the exact version decision.
3. After instruction approval run `python -B core/readiness.py generate --workspace CASE --purpose instruction_handoff`. The approved directory summarizes both decisions. Use the normal readiness export for the builder. The original approved instruction remains the export source.
4. Use `check` for read-only verification. Generation can restore missing files and accepts identical copies. Changed, extra or linked outputs block validation. Failed generation can leave incomplete files. Do not distribute a failed set. Preserve changes separately and generate a fresh revision for changed sources.

## Identifier and validation rules

Use distinct BR-001 rule IDs and REQ-001 requirement table rows. Map every requirement to a rule or an explicit builder delegation. Every acceptance heading or table row begins with a distinct AT-001 ID followed by the mapped requirements on that line. A lowercase test suffix is allowed. Each requirement needs coverage. Test descriptions must include the observable outcome. Keep the same IDs in functional summaries and the builder instruction. Never create a second numbering sequence for a conversational summary.

For frozen two-column workflow requirements, documentChecks.acceptanceIndex can pin a case-relative copy with only an appended acceptance column. The workflow validator compares the original rows and reverse mappings. Existing profile-specific checks and approval evidence remain required.

Records created under policy 1.1 retain their original review and approval checks. Generate separate presentation copies in order if requested. No old reply is transferred to a new approval. The standard controls layout, references and integrity. Semantic accuracy and authorization remain human review responsibilities.
