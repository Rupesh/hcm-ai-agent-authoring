# Instruction for aistudio: prepare an Agentic App build prompt

Authoring prerequisite (remove this preparation note from the self-contained builder export): apply [final business-rule confirmation](../authoring/business-rule-confirmation.md), obtain BUSINESS_RULES_CONFIRMED, then generate the instruction and seek separate exact-version instruction approval.

This instruction grants no permission to change the HCM AI Agent authoring framework's domain policy. Apply the active reviewed case scope; designer-only administration is separate.

Authoring use: complete this from reviewed HCM business decisions using [experience authoring](../authoring/experience-authoring.md). The assistant owns accuracy/completeness and the structured business contract. Keep the case filename `build-prompt.md`. Remove placeholders before instruction review; carry every applicable obligation below into the exported instruction so no internal link or seed is required.

Before presenting a plain App instruction, assess [D1–D10 and all hard gates](../authoring/agentic-app-rubric.md) with actual evidence. The numerical rubric supplements the seven base checks and experience contract. Do not export this template's authoring notes, placeholders, unrelated case names or unresolved internal references. Preserve agreed business meaning across equivalent wording; a correction creates a new version and invalidates affected approval.

## Request and stopping point

Use the installed `/aistudio` skill to create a detailed prompt and design that a code assistant can use to build the Agentic App described below. Technical POD discovery is aistudio's responsibility after `INSTRUCTION_COMPLETE`, within authorized discovery scope. First produce the detailed prompt and structured pre-build checkpoint; stop at `BUILD_PLAN_READY_FOR_REVIEW`. Do not create artifacts, save remotely, invoke employee-data functions, send notifications, run native tests or publish until those operations have their applicable authorization. A request to prepare a prompt grants none of them.

## Use case, purpose and evidence

Include a short inline provenance table: confirmed behavior with actual owner decision/date, unconfirmed proposals, framework constraints and builder verification. Accepted assistant proposals are confirmed decisions. State any maximum date/result-span policy or the approved narrow-scope fallback before instruction completion; engineering budgets alone do not settle user-facing behavior. Omit generic future lookup/actions that the closed business scope does not request.

<App name, HCM outcome, primary users, original request, current requirement/specification/instruction versions and REQ IDs. State the approved purpose, evidence and known business facts. Identify proposed components as proposals, not verified support.>

<Identify intended source data in business language and any supplied, dated references or candidate names. Leave exact object, endpoint and field binding to the builder. A describe/schema is technical evidence, not a source of business policy, permissions or permission to change data.>

## User and record scope

Settle target cardinality independently of eligibility: an omitted selected worker means a focused question or an explicitly agreed population default. For supplied targets require supported business ID/reference first, then supported scoped names/keys and selection for multiple matches; no-match is distinct from failed lookup. Never force unsupported name search. Define each meaningful query variant as population/filtering, ordering/highlighting, count or presentation behavior rather than inventing another capability.

<Define who may use the app, whose records, direct/all-report or other membership, assignment/history rules where applicable, status/date/filter meanings and privacy exclusions. Define how a selection affects context and how to handle zero/multiple/out-of-scope matches.>

Do not interpret “my team” as direct reports unless a recorded business decision defines it. Preserve any unresolved population as a clarification before instruction completion. Different wording must preserve the same confirmed facts and open choices; a similar phrase must not erase a material scope difference.

Verify trusted runtime requester identity and actual Fusion record access before affected operations. The configured CLI account, a role claim in chat or a selected identifier does not establish the runtime user's authority. Do not access records merely to answer an unrelated request.

## First load, launch context and free-form requests

<Describe the initial summary, visible views, optional/required launch context, loading/empty/unavailable states and expected free-form question behavior. State missing-input and ambiguous-request clarification, unrelated/mixed-request behavior and explain-only paths.>

## Views and navigation

Distinguish native navigation/expansion/selection from operations that change business records. Preserve requester, selected-record context and permitted state across detail/back navigation; define stale-selection behavior and cross-panel refresh. Disclose intentionally restricted populations so “complete” means complete for the approved scope. Never imply an unverified total, silently truncate retrieval, or treat missing required control evidence as optional display metadata. Label exact strings versus semantic wording explicitly.

<For each view: purpose, requested business columns/visuals, initial and expanded/detail behavior, selected-record context, navigation/back behavior, sorting, tie/null rules, filters, display limit/continuation and states for loading, complete-empty, incomplete, denied and failed retrieval. Define requested chart semantics; builder verifies native rendering support and presents business-impact alternatives if unsupported. Do not invent panels solely to satisfy the template.>

## Accuracy, calculations and summaries

Define past/future date horizons and one-day inclusivity separately from span limits. Distinguish genuinely verified open-ended intervals from missing/ambiguous dates, with owner-approved calculation/display behavior and no invented persisted endpoint. Specify bounded UI groups for each view independently of full metric population and processing capacity; companion display_limit values must agree. Combine verified-partial display, withheld counts and request-to-narrow into one explicit capacity-failure path.

Reproduce consequential business decisions inline; audit IDs are provenance, not missing-workspace prerequisites. Identify truly required external technical inputs by source/version/purpose and availability/gap. Distinguish semantic wording from approved VERBATIM strings and preserve exact business data/user-authored content separately. Strict text requires builder-verified deterministic rendering compatible with supported App presentation and exact tests. Per operation classify optional display metadata versus required identity/access/date/paging/write evidence and missing-value stops.

<Define business calculations, units, date/time-zone boundaries and ranking precisely. Distinguish the complete authorized population used for counts/totals from top-N display. Define incomplete totals, missing/null values and rounding. Express percentage-point versus relative-percentage changes explicitly when relevant.>

Preserve the approved formula/ranking. A newly discovered native ranking field may be proposed but must not silently replace business policy. Builder verifies field meanings, scale and supported operations; supplied names or writeability flags do not prove correctness or authorization. Include the current critical policy anchors and REQ IDs consistently in requirements, this instruction and acceptance tests.

## Actions, communications and confirmation

For approved dependent/compound behavior require supported deterministic branches covering true/false/error/unknown/complete-empty outcomes and downstream gates. One transaction does not invent an extra business intent; independent actions retain their order, permissions and confirmation. Model wording and conceptual flags are not native control evidence. Preserve read-only, action-only and scope-rejection boundaries.

<List each approved action with target-selection rule, permitted effect, required inputs, validation, preview/confirmation policy, success/failure result, retry/duplicate handling and refresh/persistence behavior. An explicit policy and business evidence are required even when confirmation is not required. If no actions, state that explicitly.>

<State communications as none, draft only, or sending. For sending: approved recipients/grouping/content, privacy, confirmation, actual/unconfirmed delivery handling and retry policy. Drafting is distinct from sending; never infer either from an available email capability.>

For conversion/compound operations, state the agreed business postcondition for the source and target records and partial completion behavior. Builder verifies actual operation semantics before wiring. Do not promise rollback/atomicity, claim persistence or retry a possibly completed write without evidence and the approved recovery policy.

## Resilience and completion

Evaluate summary values, list rows and calendar/static context independently. No verified raw rows does not mean no usable aggregate evidence. Preserve each independently verified surface with accurate local status and overall incompleteness; apply exact/positive-bound/Unavailable consistently to all legacy cases. Test mixed independent evidence rather than allowing a broad fallback to hide supported content.

Evaluate summary values, list rows and calendar/static context independently. No verified raw rows does not mean no usable aggregate evidence. Preserve each independently verified surface with accurate local status and overall incompleteness; apply exact/positive-bound/Unavailable consistently to all legacy cases. Test mixed independent evidence rather than allowing a broad fallback to hide supported content.

Define aggregate uncertainty behavior explicitly: owner-approved labelled lower bounds, proven unaffected exact buckets or whole-summary withholding. Unknown date/population/page effects can span the whole chosen period; never guess unaffected buckets. Lower bounds use only verified eligible deduplicated facts and never masquerade as exact counts or zeros. Disclose a current-membership basis when showing historical dates. Calendar week positions/counts come from validated dates, independently of absence-source verification.

Define independent versus dependent panel behavior on partial failure. A write that succeeded followed by failed refresh must be reported as such; refresh failure must not trigger resubmission. Keep duplicate-click, interrupted and uncertain effects safe without promising unsupported rollback or idempotency. Define locale/currency and ranking ties/nulls, and separate top-N display from complete metric population. Resolve unknown business meanings before handoff.

<Define empty, partial, access-denied, dependency-failure, interruption, duplicate-submission, retry and completion policies. Specify which verified results may be retained and which dependent operations must stop. Distinguish complete-empty from unavailable data. Define refresh after successful changes and stale-source/conflict behavior.>

Preserve completed/uncertain effects and evidence on interruption. Do not automatically repeat uncertain writes or sends. Keep failures, blockers and unresolved dependencies explicit; a fluent summary is not proof of complete retrieval or action success.

## Reuse-first builder responsibilities

Search relevant existing POD agents, workflows and native components through supported aistudio routes. Assess actual scope, contracts, effects, versions, permissions and app compatibility. Keep customer-specific catalogue metadata private; an empty catalogue is not an authoring blocker. Record a requirement-to-candidate fit/gap assessment and case-local fingerprinted evidence. Reuse suitable verified components; create only approved gaps. Keep both upstream repositories read-only. Do not invoke FSCR after instruction completion or ask the functional user for API/schema choices.

Verify applicable application stages, workflow associations, supported widgets/actions, context and native capability contracts before implementation. Inspect describes and other technical evidence before finalizing the detailed build prompt; these checks must not turn business intake into endpoint design. If discovery exposes a genuine business conflict, explain only that decision for review.

Provide a feature-to-native-stage/view/action matrix for required first-load, expanded/detail, query and callback behavior; mark unused features inapplicable. Verify stage-specific routes/terminals, explicit input/context/history wiring, selected-panel identification, callback validation and native output contracts against installed aistudio and target release. Do not add all known message hints, optional communications or an extra multi-agent architecture by default. Keep native publication prerequisites separate from actual publication authorization.

Provide justified numeric bounds per execution path and first-load panel: nodes, model calls, identity/lookup/data-page calls, state bytes/lifetime, and applicable runtime limits. Explain each node's role, shared versus conditional work, serial/parallel dependencies and limit-exhaustion behavior. Preserve access, completeness and failure controls; no arbitrary universal node cap or unsupported native limit. Record proposed versus measured bounds and unverified native dependencies.

## Pre-build checkpoint

Supply evidence for the coordinator's separate design assessment of scope fidelity, source grounding, behavior completeness, action/effect controls, security/access, recovery/freshness, efficiency, platform conformance, decision governance and testability. Every mutation must map to a verified supported operation; each view/native UI behavior must map to its supported native or operation contract. Identify callbacks and their revalidated targets/inputs. A named gap blocks affected implementation and BUILD_READY. Do not substitute required discovery obligations for verified builder evidence or claim assessment passage merely because a design was produced. Preserve original/decision sources, exact approved instruction versions, findings closed per version and separate authorization chronology.

Present data-source candidates and verification status; goal/user/scope; launch and first-load behavior; views/navigation; actions and communications; side-effect/confirmation/recovery policy; proposed native reuse and missing components; supported test mapping; versions/dependencies; explicit execution limits and unresolved items. Return the detailed build prompt and `BUILD_PLAN_READY_FOR_REVIEW` and wait for applicable technical build review/authorization before creating anything.

## Acceptance and Oracle ATLAS

Separate independently diagnosable fault/scope triggers into stable case/subcase IDs with individual outcomes; do not hide several unrelated failures in one result. Preserve coherent journeys and justified multiple REQ mappings. Show metric units and cross-week deduplication explicitly; do not add an unrequested period-distinct total. Keep detailed native testing choreography in the owning skill, carrying only the essential case effect limits, bounded stops, ATLAS ownership and evidence requirements here.

Map each acceptance assertion to governing/supporting REQs with rationale; preserve legitimate multi-REQ cases and independent subcase IDs. Define shared non-negotiables once with resolving same-instruction control IDs, preserving branch-specific outcomes. Probe counterexamples at consequential boundaries and reject contradictions between rules, examples and tests; harmless repetition is an efficiency note. Require supported normalization/formatting and BO/workflow/App validation before claiming success, retain bounded repair and required test judging/continuations, and summarize actual evidence/blockers distinctly.

<Concrete REQ-linked success, missing/ambiguous input, scope/access/privacy, empty, partial, failure and recovery cases. For actions add confirmation rejection, duplicate submissions, failed/unconfirmed writes and persisted refresh. Include initial view, expanded/detail navigation and context isolation. Replace examples with actual agreed expected results.>

After build/test authorization, use Oracle ATLAS through aistudio as the primary native test layer: backing-workflow tests, applicable application-facing stages/panels and supported conversations. Preserve fixture provenance, exact inputs, assertions, required semantic judging and allowed effects. File replay is connected execution and requires verified external-effect overrides. Complete supported native continuations and final reports; report unsupported visual/accessibility or interaction coverage separately. Harbor authoring evaluations never substitute for ATLAS or approval. No model optimization, economic mutation, actual send or publication follows automatically from a test request.

## Authorized scope

<Record separately: technical metadata discovery, local artifacts, remote saves, employee-data access, replay/live tests, writes/notifications and publication. Mark each authorized within its exact limits or deferred. Keep reference/workspace identities and approved versions.>
