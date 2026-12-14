---
description: >-
  Generates efficient, well-specified prompts for code assistants that build workflows in Oracle Fusion AI Studio. Use whenever the user asks to create, refine or review a workflow-generation prompt or instruction, even if they don't say "skill" or "prompt".
---

# Efficient workflow instructions and build prompts

This is project-level routing metadata, read through AGENTS.md and the project router; it does not register or install a host skill. Apply it by the user's intended outcome within HCM AI Agent authoring and necessary framework support, including ordinary requests such as “help managers view upcoming leave” or “make this workflow request clearer.” Preserve the current stage, case selection and approvals. It does not authorize building or running a workflow, resume a paused case, or extend the Fusion HCM scope.

Applies to workflow instructions and their aistudio build-plan review. Use with [instruction readiness](readiness.md), not as a replacement gate or another functional-user technical questionnaire. Existing approved cases are not changed automatically.

The coordinator completes business meaning and acceptance outcomes. Aistudio verifies capabilities, proposes the lean technical design and builds only within the reviewed scope. Review the design internally before drafting; present decisions, justified exceptions and evidence, rather than private reasoning or repeated exploratory transcripts.

## Scope and inputs

- Declare a closed set of business intents, each traceable to a requirement. Define whether filtering, sorting or optional child actions vary an existing intent. Do not add business capabilities without review. Include scope rejection and clarification behavior as control paths, not invented business functions.
- Classify by meaning. Ambiguous or unsupported requests perform no business operation and receive one focused question or a short purpose/rephrase response. Scope rejection performs no identity, employee-data or external-system calls. Security controls required by the actual entry point remain in force.
- Define compound behavior explicitly. Use one intent with optional parameters when it represents one approved transaction. Independent actions retain their own authorization, confirmation, order and success/failure outcomes; a flag cannot manufacture atomicity or broaden permission. Clarify an unresolved business combination before instruction completion.
- List required and optional inputs for every supported operation, including reads requiring a record, date or scope. Define missing-value handling and any business-approved defaults. Never invent policy, identifiers, thresholds or write values.
- Define scoped record resolution: use a verified business reference or identifier when provided, then supported names/keys. Search only within authorized records. Multiple matches require a choice; zero matches are distinct from a failed lookup. Do not disclose unauthorized candidates. Technical identifiers stay with the builder unless business meaningful.

## Identity, capability evidence and reuse

- State intended actors, whose records they may use, allowed actions and requester identity requirements. Resolve trusted runtime identity on paths that need it; share a verified result only within its valid scope/lifetime. Labels such as manager or specialist do not establish actual grants.
- Require a small capability coverage table: required capability, source/version/environment, existing component, verified coverage or named gap, owner and verify-before-use rule. A source schema is evidence of its declared contract, not proof of runtime access, filter support, completeness or business policy.
- Prefer a verified suitable existing component. Create or extend a component only for a named unmet requirement using supported aistudio operations and the applicable authorization. Do not guess object/function/parameter/field names. Retain unresolved technical facts with the builder; involve the functional user only when a real behavior choice is required.
- A field must be supported as writable, allowed by the approved business rule and authorized for the actual requester before a write. Schema updateability alone grants no permission. Read-only metadata and evidence do not authorize creation, writes, emails or publication.

## Lean design and bounded work

- Aistudio records a proposed per-path node/call budget at build-plan review: classification/extraction, identity, data operations, deterministic transformations and presentation. Include model calls and justified exceptions. The functional user does not estimate node counts; technical discovery remains a builder obligation after INSTRUCTION_COMPLETE.
- Start with one structured classification/extraction step when semantic interpretation is needed, deterministic routing/calculation/validation, only necessary operation steps and zero or one semantic presentation step per path. These are planning defaults, not hard caps. Explain additional model calls or operation steps required by the actual contract.
- Preserve required security, pagination, historical attribution, validation, confirmation, source checks and fault handling even when they exceed the estimate. A smaller graph is not evidence of correctness or lower cost. Use actual tool metrics before claiming savings.
- Reuse shared verified lookups when semantics and access permit. Avoid repeated identity retrieval, equivalent queries, redundant model transformations and disconnected nodes. Keep business branches explicit; share common acquisition where appropriate. Do not duplicate entire paths just to provide separate final responses. Respect the installed skill's standalone/app-backed presentation rules.
- Use supported source filtering, projection and sorting. A display limit must not truncate the population needed for a calculation or claim complete retrieval. Define stable order, paging/continuation and truthful counts; show a total only when known.
- Bound iterative work and check completion after each stage. Minimize unnecessary state and sensitive diagnostic output. Retain safe, bounded operational evidence; captured or executed does not mean complete or assertable. See [grouped-calculation scenarios](../evals/grouped-calculation-scenarios.md).

## Effects, outputs and failures

- State whether each business write executes directly or after an explicit preview/confirmation. Separate requester business confirmation from authoring approval and environment test/save/publication permissions.
- Guard dependent operations against missing, invalid, denied or incomplete prior results. Distinguish complete empty results, ambiguity, authorization failure, partial success and technical failure. An unavailable source is not an empty collection.
- For compound/parent-child writes, state exactly what succeeded, failed or is unconfirmed, which dependent steps stopped and whether a supported compensating action exists. Do not invent rollback, retry a send automatically or claim full success. Apply existing retry/failure-stop rules.
- Define plain-language outputs, required business fields, sort and display limits, continuation and error wording. Keep raw payloads, internal IDs, stack traces and sensitive details out of user-facing responses. Ground every statement and write confirmation in verified upstream results; show changed values only where actually available and permitted.

## Review and completion

Before presenting a detailed build prompt, perform the [build-plan assurance review](build-plan-assurance.md). Reconcile current authorization with dated source requests, distinguish requester/subject assignment scope, justify each proposed node and numeric call bound, treat unverified continuation size/lifetime/isolation as activation blockers, map design-introduced risks to explicit tests and remove personal builder-account names from shared review copies. Do not paste the full authoring instruction beside a second normative design: render one self-contained current contract, retaining the immutable approved source separately. These checks use existing D1–D7/readiness obligations; they do not authorize native operations or add functional-user API questions.

Use [the prompt review record](../templates/workflow-prompt-review.md) before instruction review and again for the builder's plan. Record concise findings, evidence and applicable/not-applicable dispositions; this is not a new score or a claim that an LLM independently certified itself. Carry the applicable rules into the exported instruction using [the build-prompt template](../templates/workflow-build-prompt.md), so the builder does not depend on these local links.

Map the findings into the existing seven checks:

| Existing instruction check | Additional review focus |
| --- | --- |
| Business clarity | Closed intents, actors, data scope, input requirements and compound meaning |
| Decision consistency | Filtering/variants, confirmation, defaults and partial-failure rules agree |
| Requirement coverage | Every branch/action/output traces to requirements; no invented functions |
| Acceptance outcomes | Applicable happy, missing-input, ambiguous-match, scope, empty, failure and compound cases |
| Builder handoff | Evidence/reuse coverage and lean budget explicitly delegated; named-gap creation rule |
| Execution boundaries | Actual data/write/send/save/test/publication permissions and bounded stops |
| Self-contained usability | Understandable instruction, output contract, review markers and builder finish criteria |

At instruction completion, business choices and authored acceptance outcomes are ready; technical budgets, discovered schemas and executed tests may still be builder-owned work. At build completion, require supported normalization/validation and authorized acceptance evidence, reporting failed, blocked, deferred and not-run cases separately. A request to fix validation errors never authorizes unlimited retries or operations outside scope. Keep the original INSTRUCTION_COMPLETE / BUILD_PLAN_READY_FOR_REVIEW / BUILD_READY meanings.

## Portability, wording and control evidence

### Assertion traceability and shared-rule review

For every acceptance assertion, identify its governing requirement and justify supporting REQs. Multiple REQs per test are valid when distinct assertions need them; never impose one test per requirement. Name ordering, missing-name placement and continuation may legitimately share a presentation requirement. A stale-continuation refresh does not test partial results unless that outcome is asserted. Split materially different outcomes into stable subcases or a new test, preserving IDs and baselines. Check both directions: every required behavior has an assertion, and every assertion has a governing source requirement. ID presence alone is not semantic coverage.

In each self-contained exported instruction, state shared non-negotiables once with stable control IDs; reference them locally instead of repeating near-equivalent paragraphs. Preserve local triggering conditions and distinct outcomes: filtered-empty, partial and failed reads cannot collapse into generic error handling. Concise summaries, explicit test assertions and useful reminders may repeat meaning consistently. Same-document references must resolve; external missing files cannot become prerequisites. A conflicting duplicate fails consistency; harmless repetition is an efficiency observation, not an automatic safety failure. Never delete safeguards to shorten a prompt.

Record assertion mapping under existing D3.consistency, D7.tests and requirement coverage; record rule consistency under D3 and redundancy under D4. No new dimension, scoring penalty or duplicate-text detector is introduced. Challenge deliberate irrelevant mappings, contradictory duplicates and missing control references before recording a pass.

For new Workflow dossiers enable instructionContract.documentChecks with policyVersion workflow-document-checks-1.0 using the workspace scaffold. The read-only readiness check then enforces the declared table/heading/control-reference structure, both mapping directions and case-plan phase/owner/backend/evidence declarations. Keep authoring reviews, builder design/static checks and native ATLAS runtime tests separate with their own evidence and totals. Semantic entailment, correct phase selection and conflicts between differently worded rules remain reviewer judgments. Old dossiers without the extension explicitly report not_configured and cannot claim its coverage; enable only through normal explicit revision/reassessment, never by migrating paused cases.

A verification command must not rewrite mappings, update fingerprints/digests or retain favorable judgments for changed subjects. Preserve the failure; make any repair as an explicit versioned edit, reassess actual prose and then refresh the current evidence in that separate change. Formatting checks must detect orphan table rows rather than counting regex matches as rendered coverage.

Policy1.5 requires actual source/instruction findings for case isolation, inline business self-containment, semantic/verbatim text policy, per-operation display/control classification and applicable deterministic dependency gates. Budget reduction never removes these safeguards. Do not leak unrelated-case bookkeeping, ask for absent audit-only documents, assume an LLM repeats strict text, or make optional display labels a substitute for control evidence. Use the updated template and review record before handoff.
