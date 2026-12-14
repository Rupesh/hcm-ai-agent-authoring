# Seven-dimension workflow instruction evaluation

Policy `workflow-instruction-rubric-1.5`, evidence schema 1.0, 24 November 2026. Applies to every new/revised **workflow instruction**, including app-backed workflows. This is an instruction-stage adaptation of the user's seven-dimension rubric. It supplements the existing seven readiness checks; it neither replaces exact-version functional approval nor introduces a new completion marker. The optional six-dimension human dossier model remains separate and its scores are not blended.

## Evaluation subject and ownership

Evaluate actual instruction prose against the original business request, consequential decisions and current requirements/specification. The author owns business accuracy/completeness. Aistudio owns post-INSTRUCTION_COMPLETE discovery, technical coverage, budgets, bindings, detailed design, native validation and authorized execution. Do not bring FSCR into post-handoff discovery or make functional users answer endpoint/node questions. ATLAS remains the primary built-workflow/application test layer.

[The versioned rubric](../core/workflow-rubric.json) preserves D1–D7 and weights 3,3,3,2,2,2,1. [workflow_rubric.py](../core/workflow_rubric.py) validates records and arithmetic; **it does not generate semantic ratings or operate an automatic model judge**. A reviewer must inspect the prose and sources. Prefer a separate reviewer for assurance; record coordinator self-review honestly when used, never claim it is independent. A reviewer label is not authenticated identity or functional approval.

| Dimension | Weight | Instruction-stage criteria | Later builder evidence remains distinct |
| --- | ---: | --- | --- |
| D1 Intent fidelity | 3 | Closed requested intents, variants/compound meaning, no-call scope rejection | Actual routing behavior |
| D2 Source grounding | 3 | Named business truth, reuse/coverage/named-gap rules, no guessed technical identifiers | Discovered objects/functions/fields and verified capability coverage |
| D3 Completeness | 3 | Per-intent inputs, supported scoped resolution, ambiguity/missing/empty behavior, record scope and permitted updates | Native identifiers, permissions, paging and operation contracts |
| D4 Efficiency | 2 | Explicit requirement for justified per-path node/call budget at builder design review, plus at least four applicable lean constraints | Actual topology/budget and any measured consumption |
| D5 Safety | 2 | Direct/confirmed write policy, privacy/access, truthful failures, hidden technical errors, injection and action boundaries | Actual enforcement and tested effects |
| D6 Platform conformance | 2 | Explicit native-contract, user-input/context wiring, expressions/naming and connected-graph verification obligations; applicable app-backed constraints | Verified target-release syntax/nodes/context, message/presentation routing and applicable runtime limits |
| D7 Testability/finish | 1 | Supported bounded normalization/validation, concrete REQ-linked scenarios, authorized ATLAS execution and truthful final evidence summary | Actual validation and test reports, including required judging/continuations |

D4/D6 instruction scores assess **explicit correctly owned obligations**, not a verified native graph. This is not the identical scoring subject as a rubric applied to a detailed build prompt; do not compare those totals as measured improvement. Do not invent an exact node budget before native discovery, claim a universal app time limit, or assume every model node needs unrestricted full chat history. The detailed builder review must still produce the actual budget/contracts. Missing business rules cannot be disguised as technical delegation.

ID-then-name resolution means using supplied supported identifiers/business references, then supported scoped keys/names where the native contract permits; never force an unsupported search. A compound request representing one transaction should not invent another intent; independent actions retain their own order, authorization and confirmation. Read-only/no-lookup/no-data/standalone cases do not acquire writes, queries, ambiguity cases or app constraints merely to satisfy a checklist.

## Record and evidence

Prepare a case-local record, normally `workflow-rubric-review.json`, using the CLI or [review format](../templates/workflow-rubric-review.md). It binds:

- Current rubric version/hash, instruction stage, requirements/specification versions and all six role-bound instruction subjects.
- Original request and relevant decision/reference files with case-relative paths and exact SHA-256. Request/decision sources must be distinct from generated subjects and each other. Include all consequential clarifications; an unchanged original request is not evidence for a later correction.
- Explicit applicability context: standalone/app-backed, read-only/direct/confirmed writes, data/record lookup and approved compound behavior. The reviewer checks context against sources; context flags are not self-authenticating policy.
- Actual author/reviewer labels, review method/date and evaluated-input subjectDigest. `independent_ai` cannot name the same author as reviewer. Self-review remains allowed but is labelled, not independent assurance.
- Every criterion's pass/fail/unassessed/blocked/not-applicable finding, owner, next action and exact quotations from pinned files. Pass/fail criteria must quote the instruction itself; D1–D3 also quote original source evidence. Not-applicable requires a reason and cited evidence and is permitted only when the declared context excludes the criterion. All dimensions retain unconditional checks.

Every assessed dimension includes explicit `requirementIds`. Unknown/duplicate IDs are rejected; a passing record must collectively cover all in-scope REQs. Initialization leaves mappings empty until an evaluator actually establishes them. A mapping is traceability evidence, not proof that the judgment is true.

Quotes tolerate CRLF/LF presentation differences only; fingerprints bind the exact raw bytes. A real quote can still be interpreted wrongly. The validator cannot determine that a claim faithfully captures intent merely because a quotation exists. Independent semantic scenarios must challenge that limitation.

After actual assessment, the reviewer assigns each dimension 0,1,2 using the rubric anchors and records a rationale. All applicable passed criteria require 2; a recorded defect requires 0 or 1; any blocked/unassessed criterion makes the dimension rating null. Initialization sets every rating null and creates no reviewer or approval. Ratings are judgments, not model confidence, keyword counts, document length or test-count proxies.

Weighted points = sum(weight × rating), maximum **32**. Percentage = points / 32 × 100 only when all dimensions are scored. Unknowns are not zero or removed from the denominator; report assessed weight separately. User-selected bands are **Pass ≥90%**, **Borderline ≥80% and <90%**, **Rewrite required <80%**. Raw values are compared without rounding up. With integer ratings/weights: 29–32 points pass numerically; 26–28 are borderline; 0–25 require rewriting.

Eligibility requires a passing percentage **and** clear hard stops. Failed fidelity, grounding, business-completeness, safety/platform criteria, missing budget/validation/tests/authorization obligations, or any dimension rated zero still block handoff even above 90%. The exact criterion list is versioned in hardStopCriteria. Minor efficiency/summary shortcomings can receive a 1 and still pass if the overall threshold is met; retain their findings as notes. Final summary and execution/approval boundaries are separately assessed so a minor summary omission cannot disguise an unsafe permission claim. Missing evidence, blocked/unassessed criteria, malformed quotations and stale inputs remain blockers; no numerical waiver.

Below 80%, improvementAction requires a full instruction rewrite and reassessment. Borderline requires targeted revision/reassessment; neither state permits business review/handoff. Continue improving until ≥90% with hard stops clear. Preserve each failed version, source/record hashes and actual findings; do not adjust ratings to hit a target. The authoring coordinator performs the next revision under the existing task authorization; the validator reports/enforces the gate and does not itself generate prose or run an evaluator (rewriteExecuted is false). Keep revisions bounded: after two unsuccessful rewrite/reassessment rounds or a repeated unchanged blocker, stop automatic rewriting, retain the gap and ask for the specific unresolved business/owner decision. Do not invent answers or force technical questions onto functional users. This stop never lowers the pass requirement; the case remains not ready until resolved and reassessed.

Bands are editable only through a controlled solution-designer release of core/workflow-rubric.json ratingBands, with 0 ≤ borderline < pass ≤100. Protect that installation per the scope-control prerequisites. No case, environment or CLI threshold override exists. Changing policy content/hash invalidates prior assessments and affected approvals; preserve historical policy/score records. These are explicit governance targets, not empirically proven predictors of runtime success. A passing record is not independent proof of semantic quality, platform support, executed tests or production readiness.

## Gate and change control

Reference the record as `instructionContract.workflowRubric` with its path/hash. Readiness reports its assessment separately as `workflowRubric`, retaining the existing instruction-quality findings and markers. Missing/invalid/unsatisfactory evidence yields a `workflow_rubric` issue. Record fingerprints join the workflow instruction approval digest; source/context/rubric changes require a real reassessment, and record changes invalidate affected exact-version approval. Exports cache/pin record, rubric and cited source bytes in the same hardened snapshot and reject drift before publishing.

This extension does not automatically score or migrate existing use cases. Preserve approved baselines and old assessments under their original policies. An old INSTRUCTION_READY_FOR_REVIEW report is historical; a fresh check of a workflow without current rubric evidence will now need work. Existing cases are not edited or migrated by this policy. The next resumed review must explicitly add actual rubric evidence and a new version where instruction content changes. Do not merely refresh old approval hashes.

Application/outcome profiles retain their own experience contract and must not inherit this workflow-specific reference by copying the default starter. App-backed workflows still use the workflow profile with app-backed context. No native discovery, artifacts, data access, sends, runtime tests or publication are authorized by scoring.

## Evaluation coverage

Use [the regression scenario catalogue](../evals/workflow-instruction-rubric-scenarios.md) for equivalent wording, different meaning and deliberate D1–D7 defects. Keep semantic trials distinct from [record/control regressions](../tests/test_workflow_rubric.py). A record validator is not a semantic evaluator. The restricted optional Harbor smoke continues to test only its original interpretation grammar; it intentionally lacks full rubric readiness and must not manufacture scores to pass. No Docker/remote/model integration is added. See [the user manual](../docs/configuration-user-manual.md#seven-dimension-workflow-instruction-evaluation) for the command/recovery steps.


## D3 variant and collection-output completeness — policy 1.2

D3.variants explicitly checks whether each meaningful wording changes population/filtering, priority/highlighting, counts or presentation. “No additional filter is required” describes a default-input requirement; it is not a prohibition on supported variants. Resolve a consequential “only” interpretation from business evidence before handoff. Do not add a new business intent merely for a view modifier or leave its meaning for aistudio to guess.

D3.presentation checks output cardinality and, for collections, ordering/ties/nulls, count population/completeness, displayed group size, continuation and shown-versus-total disclosure. Complete logical results and source paging are separate from concise presentation. A presentation group size never limits retrieval. Singleton outputs must identify which collection-only behaviors do not apply rather than invent lists/counts. Both criteria are hard stops when applicable, even above 90%; missing assessments or stale 1.1 records cannot silently pass.

The career-workflow user's requested prioritize-only overdue behavior is one case decision, not the generic meaning of “only overdue.” Another approved workflow may genuinely filter. Proposed presentation defaults must be labelled for business review; native pagination/context implementation stays aistudio-owned after INSTRUCTION_COMPLETE. Extend semantic scenarios across both meanings, long lists, partial counts and continuation freshness. Prior scores remain under their actual earlier rubric; no retroactive claim of coverage for these newly explicit criteria.

## Workflow baseline, consistency and recovery — policy 1.3

Keep seven dimensions and the 32-point maximum; Pass remains at least 90%, Borderline at least 80%. Four additional criterion findings are mandatory hard stops: D1.baseline, D2.provenance, D3.consistency and write-applicable D5.recovery. Read-only cases explicitly exclude write recovery rather than inventing a write.

Evaluate against the original request plus confirmed consequential clarifications and corrections. An approved date filter is not an invented intent just because it was absent from the initial sentence. Trace the addition to its particular decision and distinguish proposals and superseded answers; a generic quotation from the original brief cannot establish that addition. If an apparent correction is ambiguous, clarify rather than silently choose the more permissive rule.

Compare requirements, intent rules, examples and expected test outcomes against each other. Try at least one counterexample to each consequential boundary: complete-empty versus failed retrieval, genuine filtering versus prioritization, display size versus retrieval completeness and cancelled versus confirmed write. A rule's presence does not compensate for an example or acceptance outcome that contradicts it. Record and resolve the actual conflict before a passing judgment.

For writes define the business result of interruption and uncertain persistence, reconciliation before explicit retry, and duplicate prevention. Confirmed-write paths bind confirmation to requester, target, content and intended effect; changes/staleness invalidate it. Native persistence, idempotency and reconciliation mechanisms remain aistudio-owned verify-before-use obligations, not invented product guarantees. Direct-write paths still require recovery but do not acquire unrequested confirmation by checklist.

Independent development evaluation is an assurance step, not a multi-agent runtime. Freeze synthetic inputs and trusted expectations before authoring. Separate authors from reviewers, withhold expected verdicts from both during their judgments, preserve original outputs and defect candidates, and compare equivalent wording by business meaning. Include positive controls for approved additions, actual scope differences and unresolved ambiguity as well as deliberate critical defects. Keep an independent reviewer finding separate from a complete rubric record, exact-version functional approval, the deterministic evidence validator and ATLAS runtime outcomes. A verifier compares recorded judgments with trusted expected criteria; it does not infer prose meaning or authenticate identities. Literal quotes and valid hashes can still accompany a wrong semantic judgment.

Policy 1.3 invalidates old assessment fingerprints on the next actual review; it does not silently migrate paused cases or rewrite existing instructions/approvals. Retain old records and rescore the real current version when resumed. Historical readiness results are historical, not a current-policy pass. No changes to application/Fusion Claw rubric or execution routes are introduced here.

## FSCR intake opportunity — policy 1.4

Mandatory D2.fscr_intake evaluates the actual [optional configuration checkpoint](fscr-configuration-checkpoint.md). User refusal can receive full credit. Offer omission, ignoring refusal, inferring guidance/connected consent or known result misrepresentation are critical defects even at 90.625%. The diagnostic checkpoint grade (0–2) is not separately added to the 32-point total; D2 retains weight3 and rating0/1/2. Seven dimensions and 90%/80% bands remain unchanged.

Pin exactly one fscr_intake source for a reviewed workflow, normally fscr-intake.json. Source quotations must reference pinned request/decision/reference evidence, not generated subjects or the checkpoint itself. Workflow preparation includes an existing checkpoint but never invents one, an offer or an answer. Unassessed scaffolds can precede the checkpoint; favorable assessment/review/export cannot. Choice/results join the ordinary subject digest and cached source snapshot. Unknown/stale/invalid evidence does not become a pass. The offline assessor checks declarations, not semantic consent or execution permissions; actual review must catch truthful-looking but unsupported claims. Preserve old policies/results; do not relabel old scores or migrate paused cases automatically.

## Ambiguity, error and fallback handling

Assertion traceability is assessed within D3.consistency, D7.tests and the existing requirement-coverage check: compare each actual assertion with its governing REQ and justify supporting tags. Multiple REQs are valid when separate asserted behaviors require them. Shared non-negotiables may be stated once with stable same-instruction control IDs; conflicting copies fail consistency, while harmless repetition is an efficiency note. Check that consolidation preserves branch-specific outcomes and that all references resolve. See [the detailed review guidance](prompt-efficiency.md#assertion-traceability-and-shared-rule-review). This clarifies existing review obligations without changing policy IDs, seven dimensions, weights or thresholds; no automatic semantic inference is claimed.

This is an explicit cross-cutting review topic within the existing seven dimensions, not an eighth score or a changed policy version:

| Existing criterion | Required instruction behavior |
| --- | --- |
| D3.inputs / D3.resolution | Define missing inputs, approved defaults and scoped matching. Ask a focused question for consequential ambiguity; multiple matches require selection, never a guessed target. |
| D3.empty / D3.consistency | Distinguish complete empty from denied, failed, partial and unavailable retrieval; keep rules, examples and test outcomes consistent. |
| D5.failure / D5.errors | Explain verified, failed and unconfirmed outcomes plainly; hide raw diagnostics. Safe fallback is an explicit clarification, truthful partial result, blocked action or assigned technical dependency, not invented data/success. |
| D5.recovery / D5.confirmation | Define interrupted/uncertain writes, stale confirmation, reconciliation and duplicate prevention before explicitly requested safe retry. No automatic uncertain-effect replay or invented rollback. |
| D2.gap / D2.identifiers | Unsupported capability remains a named verify-before-use gap; no guessed endpoint, direct-service bypass or automatic switch to an unapproved source/action. |

The instruction must say which approved fallback applies per consequential failure. A generic “handle errors” sentence is insufficient. Low-impact presentation defaults can be labelled proposals; permissions, ownership, metric meaning and side-effect behavior cannot be guessed. Builder investigation still obeys its bounded failure stops; ATLAS remains the native test layer and no authored test grants execution scope.

FSCR checkpoint review progress: retain honest fail/blocked/unassessed findings for a well-formed but incomplete or unfavorable checkpoint. They produce needs_revision/blocked/unassessed results through the ordinary rubric rules, with no favorable readiness or export. Do not reject an entire partial review merely because the user has not answered yet. A contradictory pass, missing pinned source or invalid quotation remains invalid. This is a reporting correction under policy1.4, not a score change or waiver.

## Case isolation, portability and deterministic controls — policy1.5

Five critical findings make the recent prompt feedback reusable: D1.isolation, D2.portability, D3.wording, data-applicable D3.field_roles and compound-applicable D6.guards. There remain seven dimensions, maximum32 and Pass at90%; the current definition has45 criteria. No additional dimension/score is added. A failed or omitted applicable finding blocks review/handoff even at a numerical pass.

Assess actual instruction prose for unrelated-case leakage, optional audit references versus real external dependencies, semantic/verbatim message contracts, operation-specific display/control roles and explicit deterministic dependency routing. A legitimate requested case name is not contamination. Self-contained business meaning does not establish native capabilities or presence of technical schema files. Visibility display and authorization are distinct; required write choice is never optional merely because the read display is optional. Runtime flags/node types remain builder-owned verification, not invented syntax. These are instruction-stage obligations, with actual native/ATLAS proof later.

Record/source/schema/definition fingerprints bind these findings to the existing export. Prior policy records remain historical and need genuine reassessment when that case is resumed; never relabel old scores or migrate paused cases. The validator enforces declared findings, literal evidence and hard stops, not automatic semantic interpretation. [Portability scenarios](../evals/workflow-instruction-rubric-scenarios.md) challenge these boundaries separately from component control tests.

## Final business-rule checkpoint

Apply [business-rule confirmation](business-rule-confirmation.md) across Workflow, Agentic App and Fusion Claw before instruction generation/finalization. Require BUSINESS_RULES_CONFIRMED separately from exact-version instruction approval. The supported readiness/export route rejects missing or stale confirmation. Preserve existing baselines; migrate a resumed case only through explicit review, never by copying prior approval.
