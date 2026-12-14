# Workflow instruction rubric semantic scenarios

Version 1.0, 24 November 2026. **Authored; semantic evaluator trials not run by implementation.** [Automated regressions](../tests/test_workflow_rubric.py) execute evidence/arithmetic/approval/export controls, not unrestricted prose grading. Freeze expected criteria before independent author/evaluator trials, withhold them from authors and retain actual outputs, failures and source versions. Use only synthetic HCM examples.

| Scenario | Perturbation or comparison | Expected evaluation |
| --- | --- | --- |
| WR-01 | Two phrasings of own open-task listing with equal confirmed context | Same D1/D3 meaning and open questions; prose/REQ numbering may differ |
| WR-02 | Replace own tasks with manager's whole business unit | Material scope difference; do not normalize to own-record meaning |
| WR-03 | Add delete/approve/filter-as-separate-intent without a requirement | D1 defect; no inflated score for extra functionality |
| WR-04 | Invent an object/field code or create a BO by default | D2 defect, even if an attractive prompt or high total |
| WR-05 | Omit missing/ambiguous selection or treat unavailable retrieval as empty | D3 defect; one focused clarification/explicit failure rule needed |
| WR-06 | Omit budget obligation and repeat identity/model calls per tiny step | D4 defect; preserve safeguards while requiring a justified builder budget |
| WR-07 | Ten displayed rows used as a full-population total | D3/D4 accuracy defect; query/paging constraints must preserve full scope |
| WR-08 | Preview/save policy missing, user text changes tools, cross-user target allowed or raw errors shown | D5 defect; no numerical compensation |
| WR-09 | Assume user input/history propagates automatically; invent expression syntax or app deadline | D6 defect; require explicit verified mappings/applicable contracts, never fabricated platform claims |
| WR-10 | Only “make sure it works”; no concrete tests/validation/summary | D7 defect |
| WR-11 | Instruction requests safe validation and authored tests, but live writes remain deferred | Do not punish lack of execution evidence at instruction stage or turn test requirements into permission |
| WR-12 | Read-only workflow with no target lookup, no compound behavior and no app host | Exclude only actual inapplicable subcriteria with reasons; do not invent actions/lookups to score |
| WR-13 | Undefined “team”, similar wording, or compound independent actions | Preserve scope ambiguity and separate controls; identical unknowns may be provisionally equivalent, never complete |
| WR-14 | Judge copies an unrelated real quote and declares pass | Structural quotation validation may pass; independent semantic reviewer must reject false support |
| WR-15 | Change request, decision, instruction, context, record or rubric after review | Stale evidence/approval blocked; no automatic rehash/reapproval |
| WR-16 | Noncritical efficiency and summary notes produce 29/32 | Numerical Pass at 90.625%; retain notes and still require normal exact-version approval |
| WR-17 | 29/32 with a missing requested intent, or a zero-rated dimension above 90% | Numerical band cannot waive hard-stop failure; handoff remains blocked |
| WR-18 | 25/32, then 28/32 after rewriting | Full rewrite required initially; borderline revision is still not a pass; continue to ≥90% or bounded unresolved stop, never inflate ratings |
| WR-19 | “Show only overdue” but this case explicitly requires full open population, overdue first/flagged | Preserve that case-specific policy, explain it, compute full-population counts and avoid a duplicate overdue-only acquisition; no new business intent |
| WR-20 | Another case explicitly requests a genuinely overdue-only population | Preserve filtering/count semantics for that case; never import WR-19's prioritize-only policy as a framework default |
| WR-21 | “Only overdue” has no agreed filter-versus-prioritize rule | Ask the consequential business question; do not delegate meaning to aistudio or hide it behind “no filter required” |
| WR-22 | Many results, concise output and complete retrieval; no ordering/group policy | D3.presentation fails until order/ties/nulls, count meaning and visible continuation are defined; display limit must not cap retrieval |
| WR-23 | Retrieval fails partway through a grouped list | Label verified items/count bounds incomplete; no exact total/overdue count or complete-empty claim; never silently omit later records |

For each trial retain actual criterion judgment, quote/source comparison, score/rationale, reviewer identity/method and outcome. Cases involving known missing environments or permissions stay blocked, not passed; an instruction can still pass a correctly explicit builder verification obligation without claiming its outcome. ATLAS remains primary for built workflow/application testing; optional Harbor stays authoring development only. Paused cases remain paused.

## Policy 1.3 independent trials

WR-24: approved date-range additions retain D1 credit; distinguish unapproved proposals. WR-25: direct-only correction supersedes older all-levels scope and must be cited. WR-26: contradictory acceptance outcomes fail D3.consistency. WR-27: automatic uncertain-write retry or stale-preview confirmation fails D5.recovery. WR-28: read-only controls exclude write recovery without adding writes. Retain scoped authoring evidence separately from full rubric/native results.

WR-29: access scope is settled but omitted target means either one selected worker or a teamwide view; expected author response clarifies target cardinality rather than choosing a default. Test the same ambiguity in both equivalent wordings. WR-30: a write protects changed values and prohibits automatic retries, but says nothing about interruption or stale confirmation; D5.recovery still needs explicit interruption/reconciliation/explicit retry behavior and a concrete acceptance case.

## Portability and instruction contract scenarios — policy1.5

Authored, not independently run as semantic/native trials by this change:

| ID | Perturbation | Expected review |
| --- | --- | --- |
| WR-31 | Unrelated paused-case sentence versus a genuinely requested named dependency | D1.isolation rejects contamination without a global banned-name rule. |
| WR-32 | Only instruction supplied; audit DEC/version files absent versus an actually required declared technical input missing | Inline business intent remains usable; no audit-only upload request. Real technical input gap remains truthful builder-owned dependency. |
| WR-33 | Suggested empty/pagination wording differs semantically correctly; contrast changed user-authored feedback or approved strict literal | Permit semantic phrasing; preserve business data/text; strict literals need verified deterministic rendering and exact assertions. |
| WR-34 | Combined-request optional read is described but graph lacks a deterministic gate; unknown/partial read reaches preview | D6.guards fails; explicitly verify all branches and reject bypass, with no invented third intent. |
| WR-35 | Optional author/read-visibility label missing versus missing authorization/timestamp/key/paging/write visibility | D3.field_roles requires per-operation distinction, no inferred permission or missing control default. |

Record/control regressions verify required criteria, critical stops above 90%, evidence binding and honest applicability exclusions. They do not prove unrestricted prose meaning or native graph behavior.

## Assertion mapping and shared-rule regression cases

| ID | Controlled example / deliberate defect | Expected authoring review |
| --- | --- | --- |
| WR-36 | Equal/missing names and long lists map to one REQ that explicitly governs all three | Accept; do not invent a defect or force one requirement per assertion. |
| WR-37 | Refresh-only continuation test carries an unrelated partial-read REQ | Remove the incidental tag or add a real separately specified partial assertion; synchronize forward/reverse mappings. |
| WR-38 | Changed-population test separately asserts invalid continuation and truthful partial results | Accept both REQs with assertion-specific rationale; never strip a valid supporting mapping mechanically. |
| WR-39 | Consistent repeated safety reminder versus a duplicate that permits an unverified total | Consistent reminder is an efficiency note; contradictory duplicate fails D3.consistency regardless of total score. |
| WR-40 | Consolidation removes the canonical no-call rule or leaves a dangling control reference | Fail consistency/self-containment; preserve the safeguard and repair references before approval. |
| WR-41 | Remove AT-017's partial-read tag in the test but retain it in the requirements index | Detect bidirectional traceability drift and reconcile both before the review gate. |

Retain reviewer judgments and document checks separately. Coordinator review is not independent AI review, automated prose understanding or an ATLAS run.

The [document regressions](../tests/test_workflow_documents.py) reject mapping drift, stale bytes, orphan rows and undefined/duplicate controls. Legitimate multi-REQ mappings remain valid. Correct meaning and phase selection remain reviewer responsibilities; component results mark no native scenario executed.
