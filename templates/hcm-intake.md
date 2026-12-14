# HCM intake template

Use with [guided authoring](../authoring/guided-authoring.md). Populate from the request and evidence first; this is an assistant's working format rather than a form the user must complete in full.

## Original request and context

- Request: <verbatim wording>
- Source/date: <speaker or document and date>
- Desired outcome and audience: <known facts or unresolved>
- Artifact boundary: <standalone workflow, app-backed workflow, application, or unresolved>
- Relevant available evidence: <policy, documented guideline, or authorized capability evidence; source/version and what it establishes. Internal seed files are optional learning references only.>

## Business understanding

| Topic | Current interpretation | Basis and status | Gap or decision ID |
| --- | --- | --- | --- |
| Who uses it and whose records | <population and relationship boundaries> | <explicit, sourced, proposed, unknown> | <reference> |
| Requester versus subject assignments | <separately settle which requester/manager assignments and which worker assignments qualify when that changes membership> | <explicit business decision or unresolved; native bindings delegated> | <reference> |
| What it can do | <read, guide, propose, submit; exclusions> | <basis> | <reference> |
| Request variations and combinations | <filters within a request; optional versus independent actions; order/confirmation if relevant> | <basis> | <reference> |
| Required information and record choice | <values needed for each operation, approved defaults, no match or several matches> | <basis> | <reference> |
| Rules and periods | <definitions, dates, thresholds, units> | <basis> | <reference> |
| Results and exceptions | <normal, empty, ambiguous, error, access cases> | <basis> | <reference> |
| Result presentation | <business fields, order, display size/continuation, known versus unknown totals> | <basis> | <reference> |
| How to tell it worked | <observable acceptance examples> | <basis> | <reference> |

## Next clarification round

Check unbounded inputs early: for a user-chosen date range or full-population summary, ask for a fixed business span limit or an explicit narrow-scope fallback when supported processing capacity prevents completeness. The functional user chooses that observable behavior; aistudio verifies actual technical capacity later. No arbitrary numeric cap or silent truncation.

Also settle long-summary presentation independently of source completeness, allowed past/future/one-day periods, and treatment of explicitly verified open-ended versus unexplained missing dates. Reuse prior partial-result decisions to define one consistent capacity-limit/narrowing response. Do not silently apply a list's group size to every other view or count a calculation bound as a stored end date.

Before asking, complete [the critical readiness inventory](../authoring/readiness.md) and initialize `readiness.json` for the applicable features. In employee-data/absence/notification requests, identify transfers/multiple assignments, ongoing/cross-boundary/overlap rules, minimum email content and all empty/error/retry outcomes immediately. Register technical retrieval, permissions and notification verification as aistudio build obligations with owners and verify-before-use stops. Show the business agenda now and ask it in small rounds. Unresolved business choices require clarification; delegated technical work does not block a complete instruction.

First classify each gap as a business decision, customer setup fact for FSCR, or Studio capability question. For user-selected setup checks use [the FSCR context route](../integrations/fscr/context.md) and record the target context, selected skill, evidence reference, result status, and date. A declared configuration is not the same as observed evidence; unavailable lookups remain open.

Assume both packages are read-only and OAuth-configured. For requested checks use supported authorized discovery rather than asking functional users for credentials, APIs, or retrievable configuration facts. A skipped FSCR checkpoint must not be replaced by a technical questionnaire. Only ask for a missing environment choice or business scope when it cannot be established from available context.

<One to three independent consequential questions; neutral choices/examples, supported recommendation if applicable. Record which pending decisions block later questions. If there are no material gaps, proceed to synthesis.>

For each question, record its design impact and basis: user-request gap, policy/reference, verified capability, or assistant interpretation. The question must be explainable without a seeded workflow.

## Decision record for decisions.md

| ID | Question and answer | Interpretation and scope | Source/date | Status | Replaces | Affected requirements |
| --- | --- | --- | --- | --- | --- | --- |
| DEC-001 | <faithful answer> | <precise behavior> | <evidence> | <resolved, open, superseded> | <ID or none> | <REQ IDs or pending> |

For each open item record impact, owner or owner needed, and next action. For corrections preserve history, update dependents, and mark affected reviews stale.


## Instruction completion boundary

Follow [the separate instruction and build gates](../authoring/readiness.md). Business users review behavior and acceptance outcomes, not APIs. INSTRUCTION_READY_FOR_REVIEW becomes INSTRUCTION_COMPLETE only after exact-version approval. Aistudio owns technical discovery, supported function creation and detailed build-prompt preparation; pending builder obligations do not imply instruction failure or build readiness.

## Optional configuration checkpoint — required opportunity

Offer early in plain language: “Would you like to check any existing Fusion setup that should shape this request? For example, <relevant candidate checks>. You can request your own checks, use FSCR guidance only, or skip FSCR.” Do not assert the example routes exist before verification.

- Actual offer or already explicit check request, source/date and relevant examples:
- User's own setup questions and affected business decisions:
- Choice: pending / declined / reference_only / setup_checks_requested:
- Exact answer/source; existing choice reused on resume:
- Declared FSCR reference and connected activity, consistent with choice:
- Selected question IDs, dispositions, evidence or dependency, owner/next action:
- Setup-versus-business conflicts and their dispositions:

Maintain case-local fscr-intake.json from [the scaffold](fscr-intake.json) and [checkpoint contract](../authoring/fscr-configuration-checkpoint.md). A blank scaffold records no offer or consent. Do not make the user fill technical fields. Declining may earn full grade; unavailable supported checks stay unverified, never passed. Missing business meaning still needs resolution, while builder technical work remains delegated.

An initial explicit refusal may be recorded as offer origin user_declined and choice declined with the actual quotation; do not ask again or invent an assistant offer. Guidance/check choice changes require dated evidence and preserved history.

Checkpoint evidence provenance: identify whether choice comes from explicit current input or an existing dated decision. A continue/result/conflict/review question alone is not new consent. If the excerpt lacks a choice, retain unknown/pending and no completed grade. A diagnostic pending score is not instruction approval.
