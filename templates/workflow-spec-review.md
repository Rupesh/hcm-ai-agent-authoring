# Workflow specification and review template

Use with [guided authoring](../authoring/guided-authoring.md). Save the full design as `workflow-spec.md` and the review outcome as `review.md` in the worked example. Populate the build prompt from this specification rather than independently reinterpreting the request.

## Identity and status

- Use case and version: <name, version>
- Requirements version: <version/path>
- Review status: <draft, in review, approved, needs revision>
- Source request and decisions: <paths>
- Boundary and intended mode: <standalone/app-backed/application; local-only or reviewed connected scope>

## Business design

- Outcome and users: <business purpose>
- Record boundary and allowed actions: <whose records; what may happen>
- Agreed terminology: <definitions with organization/use-case scope and decision IDs>
- Inputs, branches, outputs: <conditions and expected behavior>
- Closed intents and variants: <REQ mapping; filters/optional actions; compound meaning, sequence and separate confirmation where needed>
- Input and resolution contract: <required/optional values for each operation; approved defaults; scoped record selection; missing/ambiguous/empty behavior>
- Presentation: <required business fields, sort/display limits/continuation; truthful counts; no raw technical payloads>
- Rules, periods, thresholds, and units: <precise confirmed values or open items>
- Exceptions and human intervention: <ambiguity, no data, denial, failure, review/confirmation>
- Exclusions: <explicitly disallowed or omitted behavior>
- App experience if applicable: <first load, views, navigation, user actions; otherwise not applicable>

## Plain language walkthrough

<A synthetic normal example and a boundary/failure example. Explain what happens and what does not happen in business terms. Include confirmation and the distinction between submission and final business approval when relevant.>

## Traceability

| Original statement/source | Decision | Requirement | Prompt section | Acceptance test or explicit disposition |
| --- | --- | --- | --- | --- |
| <source> | DEC-001 | REQ-001 | <section> | AT-001, or exclusion/open dependency |

## Technical dependencies

FSCR checkpoint choice: <offered/user-requested, pending/declined/reference-only/scoped checks, actual source and decision IDs; grade the opportunity/choice, never willingness>.

Customer configuration evidence: <within the selected scope, FSCR selected workflow/skill, target environment and release, authenticated role/scope, retrieval time, evidence reference, and freshness. If not retrieved, state why and its impact. Keep customer-sensitive evidence in the authorized untracked evidence workspace.>

| Requirement | Capability/source evidence | Verification status | Open dependency | Owner and next action | Build impact |
| --- | --- | --- | --- | --- | --- |
| REQ-001 | <versioned reference> | <observed locally, runtime verified, unverified, unsupported> | <gap or none> | <owner/action> | <blocked or unaffected> |

## Functional review record

- Reviewer/date: <actual person and date, or pending>
- Version presented: <exact specification and requirements versions>
- Decision: <pending, approved, needs revision; partial approval must identify its scope>
- Scope accepted: <business behavior, exclusions and instruction scope; build scope reviewed separately>
- Corrections and open items: <IDs and affected artifacts>
- Evidence of acceptance: <reply/document reference; never fabricate>

Before handoff, account for every consequential answer and every requirement. Business approval does not turn an unverified capability into a supported one. Use [the build prompt template](workflow-build-prompt.md) for the technical handoff.

## Instruction-review entry condition

Run instruction_review after resolving critical business choices, checking instruction quality/traceability and delegating technical work to aistudio with verify-before-use stops. Technical setup/schema/paging facts may remain pending builder obligations. Present business behavior and acceptance examples, not endpoint choices. Record exact-version instruction approval with subjectDigest; export through instruction_handoff. Do not treat instruction approval as build/runtime authorization. Numerical human scoring remains optional advisory evidence.

## Instruction completion boundary

Follow [the separate instruction and build gates](../authoring/readiness.md). Business users review behavior and acceptance outcomes, not APIs. INSTRUCTION_READY_FOR_REVIEW becomes INSTRUCTION_COMPLETE only after exact-version approval. Aistudio owns technical discovery, supported function creation and detailed build-prompt preparation; pending builder obligations do not imply instruction failure or build readiness.
