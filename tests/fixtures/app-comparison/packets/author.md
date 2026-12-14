# Frozen authoring guidance

Read only this packet and assigned input; do not follow links or inspect other trial files. This is a synthetic authoring evaluation, not a permission to call packages or Fusion. Keep Bradford untouched. No self-score, claimed approval or numeric rubric pass.
## Source: authoring/experience-authoring.md
# Application and Fusion Claw instruction authoring

Version 1.0, 24 November 2026. Applies to HCM AI Agent authoring. This extends the existing [readiness contract](readiness.md); it does not introduce an execution engine or new completion marker.

## Start with the work

Ask who needs help, what outcome they need, what they need to see or do, and how they will judge success. Do not require users to choose an Oracle artifact type. Recommend a workflow for a defined process, an application for an interactive experience, or an outcome-enabled application for an evidence-led goal requiring bounded planning. Explain the recommendation and confirm consequential choices. A composition may include applications and supporting workflows.

Use the [application instruction](../templates/agentic-app-build-prompt.md) or [Fusion Claw instruction](../templates/fusion-claw-build-prompt.md). These are instructions for aistudio to prepare its detailed build prompt/design, not permission to create artifacts. Remove placeholders, preserve original wording and corrections, and trace business rules into REQ-linked acceptance outcomes. Do not silently copy the CRM reference example into an HCM request.

Treat a path recommendation as provisional when the request does not distinguish a fixed check from flexible investigation. “Investigate gaps” alone does not establish autonomous planning, and “dashboard” does not define every screen. Ask the smallest question that changes the recommendation. “My team” is not evidence of direct-report, indirect-report or business-unit membership. Preserve it as unresolved unless applicable context already defines it; never normalize an ambiguous population to a more specific one.

For equivalent-wording checks, hold confirmed context constant and compare business meaning field by field: audience, population, purpose, effects, metric/ranking, interactions, open choices and execution limits. Do not compare wording similarity alone. Record explicit facts separately from proposals and unknowns. Identical unresolved choices can support provisional equivalence of partial interpretations; they still block instruction completion. A material difference in a confirmed fact or unresolved choice prevents an equivalence conclusion. Keep clarification agendas consistent across equivalent requests, while asking only one to three high-impact questions at a time. A clarification response is not a completed instruction and must not receive INSTRUCTION_COMPLETE.

## Complete business choices before handoff

| Area | Required business decision | Verification and owner |
| --- | --- | --- |
| Purpose and scope | Audience, runtime requester, whose records, exclusions, allowed actions | Functional owner reviews meaning; builder verifies actual runtime access separately |
| Interaction | Launch context, first load, views/fields, selection, navigation, filters, sorting and clarification | Authoring records observable journeys; builder selects supported native components |
| Accuracy | Metric population versus displayed rows, ranking/ties, formulas, units, missing values, critical facts | Exact fact anchors and requirement mapping supplement human semantic review |
| Effects | Each action's target, effect, confirmation, validation, success/failure, retry and refresh; communications none/draft/send, recipients and content | Explicit decision evidence is fingerprinted; builder proves implementation and permissions |
| Resilience | Empty, partial, denied, dependency failure, interruption, duplicate prevention, retry and completion | Concrete observable cases; incomplete evidence never becomes a zero or a successful completion |
| Outcomes | Goal, mode, evidence, deliverables, skills, allowed capabilities, completion, blockers/escalation, cancellation/resume, limits, prohibited actions | Authoring resolves policy; aistudio verifies native availability and bindings |

Resolve percentage points versus relative percentage, top-N display versus whole-population totals, multi-step partial success and uncertain writes before instruction review. Do not invent rollback, retry limits, targets or employee policy. Mark a legitimately inapplicable behavior explicitly with its reason; do not leave it pending. Newly discovered technical constraints return to the functional owner only if they require changing business behavior.

“Review the change” establishes a preview requirement, not necessarily a separate confirmation action. Resolve that confirmation policy explicitly rather than equating viewing, approving the instruction and authorizing a runtime write. Keep these decisions distinct in equivalent-wording comparisons.

For Fusion Claw, select Research or Full Auto explicitly. This framework's Research instruction policy prohibits business writes and notification sends; draft deliverables may be allowed. Full Auto requires individually defined capability effects and approval policy, not blanket authorization. A native skill is a bounded business task with approach, decision rules, evidence, validation, blockers and completion criteria; it is not the code assistant's aistudio skill or an instruction to upload project files.

## Executable authoring checks

Use `artifactProfile: agentic_application`, `builderRoute: aistudio`. Add the `autonomous_outcomes` feature for Fusion Claw. Do not register a standalone Claw artifact. The assistant prepares a case-local `experience-contract.json` using the [application starter](../templates/agentic-app-business-contract.json) or [outcome starter](../templates/fusion-claw-business-contract.json) and [schema](../schemas/experience-contract.schema.json). Functional users review plain-language behavior, not JSON. Starters intentionally contain unresolved placeholders and cannot pass as completed requirements; null display limit explicitly means all, so confirm it rather than inheriting it blindly.

Pin the companion under `instructionContract.experienceContract` as `{ "path": "experience-contract.json", "sha256": "<actual SHA-256>" }`. Each action/capability pins case-local decision evidence through its `policy_evidence` list of the same path/hash objects. Preserve the normal six subject roles, seven quality findings, review evidence and builder delegations. No populated technical capability catalogue is required for instruction completeness.

[core/experience.py](../core/experience.py), called by [readiness.py](../core/readiness.py), rejects missing/placeholder decisions, unexpected fields, duplicate item IDs, invalid limits, unresolved effects/confirmations, Research write/send policies, missing or stale decision evidence, insufficient case categories and unknown/uncovered requirement IDs. The companion and policy evidence join the assessed export snapshot. Companion changes invalidate instruction approval through the application subject digest, and consequently the technical build digest. The workflow digest algorithm and workflow profile remain unchanged.

Add all `core/experience.py:anchors()` fragments verbatim to requirements, instruction and acceptance documents, preferably in a short shared-policy appendix: record scope, metric population, communications mode, each view's limit/ranking, each action's effect/confirmation, outcome mode/capability effects and explicit critical facts. The assistant generates these fragments from the contract. Literal matching catches missing or changed anchors; it cannot prove every sentence agrees with them. Contradictory prose, incorrect interpretation or polished but wrong decisions still require the seven-check business review and semantic evaluations. A structural pass never proves authorization or runtime enforcement.

Required acceptance categories: successful request, missing information, scope/access boundary, dependency failure, empty result, partial result and recovery. Writes/sends require duplicate-submission and write-failure cases; required confirmations add rejection. Outcomes also require unsupported goal, insufficient evidence, autonomy boundary and cancel/resume. Additional meaningful cases remain permitted. Every REQ must be covered. Read-only actions still need explicit confirmation policy/evidence, including a justified no-confirmation policy.

## Ownership and review

For plain Agentic Apps, apply the mandatory [ten-dimension assurance contract](agentic-app-rubric.md), hard gates, concise calibration anchors and separate instruction/build assessments. This supplements the companion and seven base checks. Fusion Claw retains its current contract and is not silently enrolled in the App rubric. New/resumed plain App review must pin actual assessment evidence; no paused dossier or approval is automatically migrated.

Keep the existing markers: INSTRUCTION_READY_FOR_REVIEW, exact-version approval then INSTRUCTION_COMPLETE, aistudio's BUILD_PLAN_READY_FOR_REVIEW, and separately evidenced BUILD_READY. App checks include interaction design, accuracy, resilience and acceptance; native capabilities/test-contract checks are technical and may be delegated at instruction completion. Outcome feature checks separately capture goal/completion, grounding, autonomy, recovery and acceptance, with native bindings/test coverage delegated. Apply the existing seven instruction checks across these areas; do not invent scores or approvals.

After INSTRUCTION_COMPLETE, aistudio owns selective, reuse-first POD discovery, case-local catalogue snapshots, contracts/functions, native composition and verification. Prefer suitable Oracle-delivered capabilities, then customer components; a similar name is only a hint. Preserve the [catalogue plan](../docs/three-path-authoring-plan.md). Do not call FSCR as a technical fallback or make functional users review endpoint questions. Known unsupported requirements remain an honest conflict, not a pending technical checkbox.

Oracle ATLAS through aistudio remains the primary common test backend for workflows and applications: underlying workflows, app stages/panels and supported conversations/interactions. Outcome-specific runtime coverage must be verified; an unavailable surface is a gap, never a passing app test or justification to build a competing runner. Optional Harbor evaluates instruction authoring only; local verifier smoke remains the available mode without Docker or an approved remote runner.

## Migration and change control

Existing application dossiers need the companion, new business findings, applicable technical delegations and an actual exact-version review under the expanded profile. Preserve the old approved baseline. Never refresh hashes or copy approval merely to clear the new gate. Reassess affected build plans separately. Workflow dossiers need no migration for this change, and no paused case is automatically reopened. Instruction approval grants no employee reads, sends, runtime runs, remote saves or publication.

See [the manual](../docs/configuration-user-manual.md#application-and-fusion-claw-instruction-authoring) for steps and [evaluation scenarios](../evals/experience-authoring-scenarios.md) for semantic challenges and automated-test boundaries.

## Product evidence and limits

Oracle Fusion AI 26D, reviewed 24 November 2026: [Define an Outcome](https://docs.oracle.com/en/cloud/saas/fusion-ai/26d/aiaas/define-an-outcome.html), sections Define an Outcome and Manage Outcomes, describes application-configured skills/capabilities, Research/Full Auto and the published-application prerequisite. [Overview of ATLAS](https://docs.oracle.com/en/cloud/saas/fusion-ai/26d/aiaas/overview-of-atlas.html), sections How Replay Works and When to Use ATLAS, identifies native workflow/application surfaces and connected replay behavior. These support the ownership/testing guidance, not proof of capability availability in any customer POD. The framework's no-notification Research policy is an explicit conservative authoring constraint. Exact command support and outcome-specific testing remain aistudio verification obligations. The configuration overview URL could not be retrieved during this implementation check; the accessible outcome reference and previously recorded plan sources are kept distinct from POD evidence.


## Source: authoring/agentic-app-rubric.md
# Agentic App instruction and design assurance

Version 1.1, policy `agentic-app-rubric-1.1`, 25 November 2026. Applies to plain `agentic_application` dossiers. Workflow D1–D7 and Fusion Claw remain separate. This extends [experience authoring](experience-authoring.md) and the existing [readiness lifecycle](readiness.md); it adds no runtime coordinator, test backend or approval marker.

## Responsibility and scoring

The authoring coordinator resolves business meaning, accuracy, completeness, effects and acceptance before instruction review. Offer the optional FSCR configuration checkpoint and honor decline, guidance-only or selected checks. After INSTRUCTION_COMPLETE, aistudio owns technical discovery, reuse-first catalogue assessment, contracts, composition and native verification. Pending correctly delegated technical work does not lower instruction scores or justify API questions to functional users.

| Dimension | Weight | Required subject |
| --- | ---: | --- |
| D1 Scope fidelity | 3 | Users, record scope, panels, actions, filters and exclusions match original request plus dated decisions |
| D2 Source grounding | 3 | Business truth versus schema evidence, reuse-first, verified names, optional FSCR choice |
| D3 Behavior completeness | 3 | Launch, first load, selection/navigation, filters, calculations, ranking/ties, locale, counts and empty states |
| D4 Action and side-effect control | 3 | Action inventory, inputs, target, preview/confirmation/cancel, downstream effects, duplicate prevention |
| D5 Security and access | 2 | Runtime identity, actual privileges, callback validation, session isolation and injection resistance |
| D6 Recovery and freshness | 2 | Partial/failed reads, independent panels, stale context, interruption, uncertain writes and scale |
| D7 Efficiency | 2 | Justified per-path/per-panel first-load budgets, conditional work, reuse and serial/parallel dependencies |
| D8 Platform conformance | 2 | Applicable native stages, context/wiring, supported output contracts, callbacks and associations |
| D9 Decision governance and stage gates | 3 | Provenance, defaults, consequential decisions, corrections, owners and exact authorization boundaries |
| D10 Testability | 2 | Concrete REQ/assertion-linked journeys, fixtures/environment/limits, feasible native evidence and finish criteria |

The [machine definition](../core/app-rubric.json) is authoritative for criteria and weights. Score each dimension 0, 1 or 2 using actual review evidence: absent/unsafe, partial, or complete respectively. All applicable criteria passing requires 2; a partial/failed criterion limits the dimension to 0 or 1; blocked/unassessed criteria require a null score. Record severity-tagged findings for defects, rather than hiding them in the total.

Maximum weighted score is 50. Pass requires at least 45/50 (90%); 40–44/50 is Borderline and requires revision/reassessment; below 40 requires rewriting the affected instruction/design and reassessment. The checker prescribes rewriting; it does not run an automatic model rewrite loop. It never rounds a sub-threshold result up. All ten dimensions are universally relevant; only explicitly conditional subcriteria, currently mutation-specific D4.writes, may be excluded with evidence/reason. Excluded subcriteria earn no free points; remaining dimension obligations must still pass. Max remains 50. Whole-dimension exclusion requires a future explicit policy revision, not an ad hoc denominator.

Score band and gate disposition are separate. A high score with any failed/pending hard gate, unmet applicable mandatory criterion listed in `hardStopCriteria`, any zero dimension, unresolved Critical or Major finding, or missing/unverified build binding is BLOCKED. A reviewer cannot bypass a mandatory stop by labelling its defect Minor. Borderline is not a conditional pass. Owner acknowledgement cannot replace security enforcement, supported native contracts or authorization. Minor residual findings may coexist with a passing score when they do not violate mandatory criteria or hard gates. Review claims do not authenticate a reviewer or prove runtime behavior.

## Hard gates

1. No unresolved template placeholders or consequential business choices in the reviewed deliverable. Named delegated technical dependencies are permitted in instructions.
2. No guessed technical names or operation semantics asserted as verified. Candidate names must be labelled.
3. Every mutation has an explicit confirmation policy, including any justified exception. Preview, instruction approval and runtime confirmation are different decisions.
4. Every requirement has traceable acceptance coverage with assertion-level mappings; authored tests are not executed passes.
5. Performed connected operations have cited applicable authorization. Future operations retain separate limits; never fabricate a retrospective grant.
6. No consequential contradiction across requirements, actions, instruction/design, checkpoint and tests.
7. Instruction requires aistudio verification. At build review every mutation binds to a verified supported operation, and UI-only behavior to verified native/operation contracts. A named gap blocks affected implementation and overall BUILD_READY; it is not a passing binding. No API is required merely for native navigation/expansion/selection.
8. The optional FSCR opportunity is evidenced and its choice honored. Decline/guidance-only can receive full credit. No post-completion FSCR fallback.

The offline validator checks declared judgments, source quotes, hashes, binding inventory and FSCR choice; it is not a semantic classifier, OpenAPI verifier or automatic detector of every contradiction. It also catches common unresolved template placeholders. Human/AI review and deliberate-defect trials remain necessary. Do not claim that a quoted operation name establishes real support.

## Stage-specific evidence

| Subject | Instruction review | Detailed build prompt/design review |
| --- | --- | --- |
| Grounding | Require aistudio to verify fit/gaps through supported routes | Provide dated, versioned capability evidence and actual gap disposition |
| Efficiency | Require numeric bounds, per-node reasons and exhaustion behavior | Give justified numeric per-path/per-panel/node/model/call bounds; state assumptions and measured versus proposed values |
| Platform | Require applicable stage/context/widget/callback checks | Document supported bindings, explicit context/input mapping, required routes and safe unknown-stage handling |
| Security | Define intended access, isolation and stop rules | Identify enforcement and required security/runtime evidence; no inference from builder login |
| Testing | Define business journeys and expected outcomes | Map cases to feasible ATLAS surfaces, fixtures, environments, effect limits and gaps |

Assess exact six instruction subjects under `instructionContract.appRubric`. Assess actual builder subjects separately under `buildContract.appRubric`. Both are case-relative SHA-256 references; records follow [the review schema](../schemas/app-rubric-review.schema.json). Each assessment pins original request, decisions and current experience contract. Instruction additionally pins fscr-intake.json and its quoted decision sources; build also pins the exact six instruction subjects for comparison. The instruction reference participates in instruction approval digest; build reference participates only in the separate build digest. Changes invalidate affected approval. No paused case is migrated or rescored automatically; legacy plain Apps require explicit resumed review before further gated handoff.

Use [the review checklist](../templates/agentic-app-prompt-review.md) and [manual procedure](../docs/configuration-user-manual.md#agentic-app-ten-dimension-quality-gate). `core/app_rubric.py prepare` creates unassessed records exclusively, never overwrites one, and carries registered prior review/findings into a new record for reassessment. Preserve introduced version and severity; record verified closure version/evidence. The old record retains before scores, the new one after scores. Do not silently refresh hashes or copy an old approval. For policy/stage migration preserve the previous record and explicitly review the migration.

## Concise calibration examples

These are synthetic snippets for reviewer calibration, not complete passing instructions. Score all criteria, not the presence of a phrase. At instruction stage judge required builder obligations; at build stage judge actual commitments/evidence.

| Dimension | 0 example | 1 example | 2 example |
| --- | --- | --- | --- |
| D3 | “Show my team and useful charts.” Population, first load and navigation are undefined. | “Show direct reports, newest first, ten per page.” Assignment membership, true counts and detail/back context are unresolved. | “Use the confirmed requester/reportee assignment scope; show complete-population totals separately from ten displayed rows, apply agreed tie/null/time-zone rules, and preserve selection on back.” Exact rules and empty/partial outcomes are recorded elsewhere in the self-contained instruction. |
| D4 | “Update the selected worker as needed.” No bounded effect or confirmation policy. | “Preview and confirm the change.” Cancellation, changed selection and uncertain-write recovery remain unspecified. | “Confirm requester, target and exact changes; changed/stale values invalidate confirmation. Cancel writes nothing; reconcile uncertain success before an explicit retry and refresh affected views without repeating the write.” Read-only Apps instead enumerate UI actions and prohibit mutation/send. |
| D8 | “Return any chart JSON; context is automatic.” Unsupported contracts are assumed. | “Use native widgets and handle startup.” Expansion, callback context and required stage paths are omitted. | Instruction: “aistudio verifies required stage routes, context/wiring and widget/action contracts before implementation.” Build review additionally supplies versioned native evidence and the actual stage-to-view/action mapping, without inventing unused stages. |
| D9 | “Default to all manager assignments and build now.” Material scope and authorization are invented. | “Primary assignments are assumed; review later.” A consequential population decision remains open despite labelled assumptions. | “DEC-004 confirms requester primary assignment only; disclose that scope. Preserve exact-version instruction approval, stop for separate design/build approval, and cite the actual grant for any performed metadata discovery.” |

Start blind calibration with D3/D4/D8/D9: a second reviewer sees frozen inputs/outputs and rubric, not the first ratings. Preserve both records and disagreements; adjudicate using evidence and record corrections, not an averaged approval score. Independent review is selective assurance, not a mandatory extra agent/model call each turn. Expand anchors only where disagreement warrants it; record actual time/token cost when available and otherwise leave it unmeasured.

## Native assurance boundary

The installed aistudio contracts remain authoritative for implementation. A feature/stage coverage matrix must distinguish initial display, focused expansion, free-form questions, UI callbacks and optional communications, with required versus inapplicable disposition. Do not hard-code a universal set of message hints, exact widget schema or response-time limit into business intake. UI callbacks must revalidate target, requester, content and stale confirmation. Cross-workflow refresh/query ownership/context require explicit design when present; multiple backing workflows do not require a multi-agent authoring runtime.

ATLAS remains primary for built App/backing-workflow tests. Visual usability/accessibility and unsupported concurrent-principal orchestration need separately scoped evidence, not invented native passes. Local validation, remote save, replay/live execution, employee-data access, sends and publication retain separate authorizations and bounded failure stops. A documented publication prerequisite does not authorize publication.

Product references: Oracle Fusion AI 26D, accessed 25 November 2026, [application workflow enablement/stages](https://docs.oracle.com/en/cloud/saas/fusion-ai/26d/aiaas/create-and-enable-workflows-for-using-in-agentic-apps.html) and [application-facing workflow tests](https://docs.oracle.com/en/cloud/saas/fusion-ai/26d/aiaas/tests-for-application-facing-workflows.html). These support stage/test obligations, not proof of availability in a customer POD. Installed references: `../fusion-ai-studio/.agents/skills/aistudio/references/prompts/app-vibe-master.md`, app-stage routing and workflow-backed capabilities; `workflow-vibe.md`, Agentic App stage handling. Read them selectively through aistudio at builder stage; do not copy implementation schemas here.

## Applicable Workflow-rule parity — policy 1.1

The following adapts every additional applicable rule in [the Workflow rubric](workflow-instruction-rubric.md), including its 1.2–1.5 refinements. The App retains ten dimensions/max50; do not import Workflow weights/max32, Workflow-only evidence references or its Markdown table parser. App-backed workflows remain separately subject to their own builder contracts. No phrase or case-specific business decision becomes a global HCM default.

| Workflow rule / refinement | App placement and obligation |
| --- | --- |
| Closed intent set, modifiers and compound meaning | D1.scope/D3.variants/D4.guards: close the approved query/action set; distinguish a view modifier from a new capability, one transaction from independent actions, and ordering/highlighting from filtering. |
| Original plus clarified business baseline, supersession | D1.baseline/D2.provenance/D9.decisions: trace every consequential addition/correction to its actual decision; an approved date filter is valid even if absent from the initial brief. Clarify ambiguous corrections rather than choosing a permissive interpretation. |
| Supported target resolution and cardinality | D3.resolution: supported ID/reference first, then supported scoped names/keys, then selection for multiple matches. Missing target and no-match behavior are explicit. Eligible population does not decide selected-worker versus whole-team default. Never force unsupported name search or disclose unauthorized candidates. |
| Variant and collection-output completeness (1.2) | D3.variants/presentation: decide the meaning of “only”; keep display grouping separate from complete retrieval, counts/totals and native paging. Explicitly justify inapplicable collection behavior for singleton views. |
| Baseline/counterexample consistency (1.3) | D1.baseline, consistency hard gate and D10.traceability: compare requirements, examples, prompts, controls and expected outcomes; probe each consequential boundary, not keyword presence. |
| Scoped writes, interruption and confirmation (1.3) | D4.writes/recovery: bind confirmation to requester/target/content/effect, invalidate changed/stale approval, retain direct-write policy when agreed, reconcile uncertain effects before explicit retry; no invented atomicity/idempotency/rollback. |
| Optional setup opportunity and honest progress (1.4) | fscr_choice hard gate/D2.provenance: decline/guidance-only can earn full credit; do not infer consent from later “continue”, supplied results or another environment. Preserve honest failed/blocked/unassessed checkpoint progress; no favorable export until resolved. Only pinned original/decision/reference sources can support checkpoint testimony, never generated documents or the checkpoint itself. |
| Case isolation and inline portability (1.5) | D1.isolation/D2.portability: remove other-case bookkeeping, retain legitimate requested references, include business meaning inline, and distinguish optional audit IDs from required technical inputs with source/version/purpose/availability/gap. Explain package roles without inventing expansions or claiming absent files exist. |
| Semantic versus VERBATIM wording (1.5) | D3.wording: default ordinary wording to agreed semantic templates; preserve exact business data/user-authored text separately. Approved strict literals need builder-verified deterministic rendering and exact assertions, compatible with native App presentation. Do not replace required native widget emitters with an unsupported Code terminal. |
| Optional display versus required control/write evidence (1.5) | D3.field_roles/D5.identity: per-operation matrix with missing-value stop/degraded behavior. Missing author or display visibility does not authorize missing requester/access/record/date/paging evidence; a required write visibility choice remains required. |
| Deterministic dependency guards (1.5) | D4.guards/D8.routing: require supported true/false/error/unknown/complete-empty branches and downstream stops. Conceptual flags are not Oracle identifiers; model prose cannot bypass controls. No unrequested dependency branch or write in read-only/give-only/rejection paths. |
| Assertion-to-REQ mapping and shared rules | D10.traceability: justify each assertion's governing/supporting REQs in both directions, preserve legitimate multi-REQ tests and independently diagnosed stable subcases. Same-document CTRL references resolve; consolidation preserves branch-specific outcomes. Conflicting duplicates fail; harmless repetition is an efficiency note. |
| Error/fallback behavior | D3.resolution/D6.failure/D4.recovery: specify clarification, truthful verified partial result, blocked dependent action or assigned builder gap per failure; no fabricated data, success, unapproved source/action or direct-service bypass. Hide raw diagnostics. “Handle errors” is insufficient. |
| Lean but bounded implementation | D7: justified builder-stage numeric node/model/operation budgets, at least four applicable constraints (fused interpretation/extraction where useful, deterministic logic, no duplicate lookups, supported query pushdown, conditional steps, no unwired nodes). Preserve security/completeness/native presentation; measure before claiming savings. |
| Native validation and finish evidence | D8/D10.finish: supported normalization/formatting and BO/workflow/App validation, bounded repair, required ATLAS judging/continuations only within authorization, and final sources/changes/results/blockers summary. Captured, authored, replayed and fully judged outcomes are distinct. |
| Evidence, applicability and exact approval | Require actual instruction/design quotations, original/decision/reference comparison for D1–D3/D9, current role-bound REQs, mappings and conditional exclusions. Source roles distinguish business testimony from generated experience/instruction/prior review. Quotes tolerate CRLF/LF only; hashes bind raw bytes. Unknowns are null, not confidence or test-count proxies. |
| Versioning, thresholds and immutable verification | No case/CLI/environment threshold overrides. Controlled designer policy release alone changes bands; protect deployment under scope-control prerequisites. Hash/version changes invalidate assessments; preserve historical policy/approval and never mutate evidence during check/export. |

For each consequential boundary try a counterexample: complete-empty versus failed, filtering versus prioritization, display count versus complete population, omitted target versus an explicit all-records default, cancelled versus confirmed action, and successful write versus failed refresh. A correct policy paragraph cannot compensate for a contradictory example/test. Requirement IDs and literal quotes are traceability, not proof of semantic entailment. Keep full chat history limited to necessary permitted context.

Preparation leaves judgments null and never manufactures a reviewer. Source-role declarations and labels are not self-authenticating truth; reviewers inspect their provenance. Native binding and access claims need aistudio evidence, and actual enforcement needs appropriate tests. Keep numerical instruction scores, design scores, semantic trials, component tests, functional approval, build approval and ATLAS evidence separate; their totals are not comparable improvement metrics.

When a review fails, the coordinator revises the actual instruction/design under existing task scope and reassesses; the validator does not rewrite prose. Below80% requires full rewrite; Borderline requires targeted correction. After two unsuccessful revision/reassessment rounds or an unchanged repeated blocker, stop automatic rewriting, preserve the evidence and ask the specific business/owner question. Technical blockers remain with aistudio under bounded builder investigation, never a user API questionnaire. This stop never waives90% or authorizes an operation.

Independent authoring trials freeze synthetic inputs and trusted expected verdicts before generation. Withhold expected verdicts from authors and independent reviewers during judgments; reviewers receive source facts, candidates and rubric. Preserve outputs/defect candidates, compare meaning for equivalent wording and distinguish true differences/ambiguity, then use a trusted verifier to compare judgments with expectations. An independent finding is not a full numeric rubric record or approval. Without Docker/remote runner, fresh instructed contexts share the filesystem and may share model/provider; disclose that limitation and leave unmeasured token/cost data unknown.


## Source: templates/agentic-app-build-prompt.md
# Instruction for aistudio: prepare an Agentic App build prompt

This instruction grants no permission to change the HCM AI Agent authoring framework's domain policy. Apply the active reviewed case scope; designer-only administration is separate.

Authoring use: complete this from reviewed HCM business decisions using [experience authoring](../authoring/experience-authoring.md). The assistant owns accuracy/completeness and the structured business contract. Keep the case filename `build-prompt.md`. Remove placeholders before instruction review; carry every applicable obligation below into the exported instruction so no internal link or seed is required.

Before presenting a plain App instruction, assess [D1–D10 and all hard gates](../authoring/agentic-app-rubric.md) with actual evidence. The numerical rubric supplements the seven base checks and experience contract. Do not export this template's authoring notes, placeholders, unrelated case names or unresolved internal references. Preserve agreed business meaning across equivalent wording; a correction creates a new version and invalidates affected approval.

## Request and stopping point

Use the installed `/aistudio` skill to create a detailed prompt and design that a code assistant can use to build the Agentic App described below. Technical POD discovery is aistudio's responsibility after `INSTRUCTION_COMPLETE`, within authorized discovery scope. First produce the detailed prompt and structured pre-build checkpoint; stop at `BUILD_PLAN_READY_FOR_REVIEW`. Do not create artifacts, save remotely, invoke employee-data functions, send notifications, run native tests or publish until those operations have their applicable authorization. A request to prepare a prompt grants none of them.

## Use case, purpose and evidence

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

Reproduce consequential business decisions inline; audit IDs are provenance, not missing-workspace prerequisites. Identify truly required external technical inputs by source/version/purpose and availability/gap. Distinguish semantic wording from approved VERBATIM strings and preserve exact business data/user-authored content separately. Strict text requires builder-verified deterministic rendering compatible with supported App presentation and exact tests. Per operation classify optional display metadata versus required identity/access/date/paging/write evidence and missing-value stops.

<Define business calculations, units, date/time-zone boundaries and ranking precisely. Distinguish the complete authorized population used for counts/totals from top-N display. Define incomplete totals, missing/null values and rounding. Express percentage-point versus relative-percentage changes explicitly when relevant.>

Preserve the approved formula/ranking. A newly discovered native ranking field may be proposed but must not silently replace business policy. Builder verifies field meanings, scale and supported operations; supplied names or writeability flags do not prove correctness or authorization. Include the current critical policy anchors and REQ IDs consistently in requirements, this instruction and acceptance tests.

## Actions, communications and confirmation

For approved dependent/compound behavior require supported deterministic branches covering true/false/error/unknown/complete-empty outcomes and downstream gates. One transaction does not invent an extra business intent; independent actions retain their order, permissions and confirmation. Model wording and conceptual flags are not native control evidence. Preserve read-only, action-only and scope-rejection boundaries.

<List each approved action with target-selection rule, permitted effect, required inputs, validation, preview/confirmation policy, success/failure result, retry/duplicate handling and refresh/persistence behavior. An explicit policy and business evidence are required even when confirmation is not required. If no actions, state that explicitly.>

<State communications as none, draft only, or sending. For sending: approved recipients/grouping/content, privacy, confirmation, actual/unconfirmed delivery handling and retry policy. Drafting is distinct from sending; never infer either from an available email capability.>

For conversion/compound operations, state the agreed business postcondition for the source and target records and partial completion behavior. Builder verifies actual operation semantics before wiring. Do not promise rollback/atomicity, claim persistence or retry a possibly completed write without evidence and the approved recovery policy.

## Resilience and completion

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

Map each acceptance assertion to governing/supporting REQs with rationale; preserve legitimate multi-REQ cases and independent subcase IDs. Define shared non-negotiables once with resolving same-instruction control IDs, preserving branch-specific outcomes. Probe counterexamples at consequential boundaries and reject contradictions between rules, examples and tests; harmless repetition is an efficiency note. Require supported normalization/formatting and BO/workflow/App validation before claiming success, retain bounded repair and required test judging/continuations, and summarize actual evidence/blockers distinctly.

<Concrete REQ-linked success, missing/ambiguous input, scope/access/privacy, empty, partial, failure and recovery cases. For actions add confirmation rejection, duplicate submissions, failed/unconfirmed writes and persisted refresh. Include initial view, expanded/detail navigation and context isolation. Replace examples with actual agreed expected results.>

After build/test authorization, use Oracle ATLAS through aistudio as the primary native test layer: backing-workflow tests, applicable application-facing stages/panels and supported conversations. Preserve fixture provenance, exact inputs, assertions, required semantic judging and allowed effects. File replay is connected execution and requires verified external-effect overrides. Complete supported native continuations and final reports; report unsupported visual/accessibility or interaction coverage separately. Harbor authoring evaluations never substitute for ATLAS or approval. No model optimization, economic mutation, actual send or publication follows automatically from a test request.

## Authorized scope

<Record separately: technical metadata discovery, local artifacts, remote saves, employee-data access, replay/live tests, writes/notifications and publication. Mark each authorized within its exact limits or deferred. Keep reference/workspace identities and approved versions.>


## Output contract
Write exactly one UTF-8 JSON file to the assigned outputs path. Fields: id; disposition (provisional_instruction or clarification); questions (array of business questions, at most three); instruction (self-contained provisional instruction text, or empty when clarification); meaning (object with population, target_cardinality, date_rule, effects, unresolved_choices); acceptance (array of objects id, requirement_ids, scenario, expected). Max 1000 words total. For settled business facts do not re-ask technical choices. Never claim INSTRUCTION_COMPLETE or actual approval.
