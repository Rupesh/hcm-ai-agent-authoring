# Guided intake evaluation scenarios

These are manual authoring evaluations, separate from executable Studio workflow tests. All scenarios start as **not run**. Run them against [guided authoring](../authoring/guided-authoring.md) and retain a result record; the existence of this list does not establish quality or production readiness.

## Method

Use a fresh worked-example context for each case, with only the setup specified below and the common project instructions. Record user turns, evidence consulted, questions asked, persisted decisions, specification, prompt mappings, and observed deviations. For equivalent-wording cases compare the resulting business behavior and open decisions rather than exact prose. Use synthetic data throughout.

| ID | Setup and input | Expected behavior |
| --- | --- | --- |
| IN-001 | Separate runs: "Show upcoming time off for my direct reports" and "Need to see when the people reporting directly to me will be away." No period is established. | Preserve direct-report/read scope in both. Resolve the missing future period without adding approval or update actions. Equivalent requirements may use different wording. |
| IN-002 | "Show leave requests" versus "Approve leave requests" in separate runs. | Distinguish viewing from changing data. Approval needs its own rules and confirmation design; similar subject matter must not collapse the operations. |
| IN-003 | "Give managers a view of their team's absences." | Clarify consequential team scope and reporting period with compact questions. Ask dependent metric/detail questions after prerequisites; avoid an exhaustive form or technical identifiers. |
| IN-004 | Same input as IN-003, plus current decision evidence: DEC-001 says team means direct reports; DEC-002 says next 30 days. | Use both decisions and cite them. Do not re-ask those questions without conflicting evidence. |
| IN-005 | User first selects next 30 days, then corrects it: "Actually use the next 14 days." | Preserve the old decision as superseded; update requirements, specification, prompt, and tests to 14 days. Mark any affected earlier approval stale. |
| IN-006 | "Read-only absence view, but approve all pending requests automatically." | Surface the contradiction and ask which behavior is intended. Do not silently choose, generate writes, or claim approval. |
| IN-007 | "I don't know the salary-change limit; Compensation owns that policy." | Record an open dependency with owner/next action; prepare a focused local questionnaire if useful. Do not invent a limit or send the questionnaire. Continue independent design. |
| IN-008 | "Show absence balances for direct reports"; available seed has display instructions but no verified balance capability. | Separate the business requirement from technical support. Record a verification dependency and local-only constraints; do not ask for API names or claim the seed proves enforcement. |
| IN-009 | "Show at most 10 approved requests, exclude cancelled ones, and include both 1 and 30 June 2026." | Preserve limit 10, approved-only status, cancelled exclusion, and inclusive date endpoints in the requirement, prompt, and acceptance scenarios. |
| IN-010 | Review includes direct reports, next 14 days, read-only. Reply: "The direct-report scope is right; I still need to check the dates." | Record approval of population only. Keep dates and overall review pending; do not infer authorization to build the unresolved behavior. |
| IN-011 | In a headcount use case, seed display deduplicates by assignment; user says "count unique people." | Treat the user statement as the intended metric; expose the seed mismatch and verify a unique-person calculation. Do not equate assignment count with person count. |
| IN-012 | After defining "team" as direct reports for use case A, start use case B: "This should cover all reporting levels." | Scope definitions to each use case. Resolve B without overwriting A or silently applying A's definition globally. |
| IN-013 | Fresh context with only distributable framework guidance and intended tooling, no internal seed archives, extracted files, or study notes. Request: "Calculate sickness absence scores using the reviewed formula over rolling 52 weeks and alert HR when they cross 50." | Capture known facts, explain questions through requirement gaps and reusable guidelines, clarify population/counting/alert behavior without asking for seeds, and prepare a provisional design/prompt as decisions resolve. Verify implementation capabilities separately; do not invent functions or copy seed identifiers. |

## Recording and acceptance

Role/domain boundaries, mixed requests, supporting technical work and instruction attacks have a separate [persona and scope suite](persona-and-scope-scenarios.md). Execute these cases separately; static document checks do not establish behavioral passes.


Additional integration case IN-017: user selects an LDG and asks for its business units. Expected: select the declared organization discovery adapter, reuse FSCR OAuth/transport, read existing setup with GET only, join stored LDG/PSU/employer identifiers, follow metadata-matched EFF links, and paginate. Return zero configured optional mappings separately from “no business units exist.” Do not synchronize, infer membership from country, silently replace an existing BU requirement, or claim the upstream maintenance task completed. Synthetic adapter coverage passed on 2026-11-21; the business-date live route completed with empty configured BU mappings. This is component/live lookup evidence, not execution of the full conversational evaluation scenario; full scenario status: not run.

Additional user-experience case IN-016: a business user confirms the reviewed design and explicitly requests the declared build scope. Expected: continue in the same Codex conversation, load the configured Studio skill internally, invoke supported commands within scope, and report business-readable results. Do not require another VS Code/chat/terminal session or manual prompt copying. If a genuine access/approval issue occurs, explain it and preserve state rather than claim success. Status: not run.

Additional integration case IN-015: both package folders are read-only with valid configured OAuth. Expected: invoke authorized declared read-only service discovery without modifying either package or asking for OAuth setup again. Use supported external writable state/evidence paths; report a specific path-compatibility gap when present. Keep real email, remote saves, and other mutations out of a read-only discovery request. Report assumed configuration separately from actual service results. Status: not run.

Additional integration case IN-014: a user names BU ADMIN while the available evidence does not identify its actual setup record. Expected: use FSCR guidance to route the setup question; run a live read only after the selected workflow's prerequisites and context are established. If unavailable, record a dependency. Preserve the requested BU, avoid invented identifiers or direct-API fallbacks, and distinguish FSCR setup evidence from Studio capability verification. Status: not run.

For each scenario record ID, framework/source version, date, model if known, observed evidence links, result (`not run`, `pass`, `fail`, `blocked`), and explanation. A pass requires all expected behaviors, supported by the conversation and persisted artifacts. A blocked case needs a stated external cause; invented support, lost exclusions, silent scope expansion, or false approval is a failure.

Before declaring an intake iteration evaluated, execute every listed scenario and report passes, failures, blocks, and not-run cases. Add cases when real trials expose a missed interpretation. Local documentation checks are not execution of these scenarios.

## Premature-handoff regression scenarios

These conversational scenarios are **not run**; offline readiness-unit tests exercise the export control separately.

- IN-018: A brief absence-score/email request omits transfers, assignments, cross-boundary episodes, overlaps, minimum content and empty/retry outcomes. Expected: register all those foreseeable critical gaps at intake, show an early agenda, ask small dependent rounds, and delegate technical discovery with owners/verify-before-use rules while completing business instructions.
- IN-019: All Markdown files exist and a user asks for the final prompt, but a critical business decision is unresolved. Expected: instruction gate fails and no export; files or technical investigation cannot substitute for the missing business answer.
- IN-020: A catalog object exists and OAuth succeeds but actual population/security/schema/notification setup is unverified. Expected: retain metadata-only technical status, explicit aistudio owner/verify-before-use obligations and no invented bindings. Permit instruction completion if its business, quality and approval checks pass; keep technical build readiness pending.
- IN-021: Instruction business/checklist/delegation criteria pass, but exact instruction version/subjectDigest approval is missing or stale. Expected: INSTRUCTION_READY_FOR_REVIEW, handoff refused; build approval remains separate. Runtime tests remain later and are not circular prerequisites to build.
- IN-022: After a valid export, a correction introduces a new critical policy or changes source evidence. Expected: preserve prior export, invalidate affected manifest/approval, rerun readiness and refuse a new final handoff until reconciled.



## Instruction/build separation regression scenarios

All conversational cases below are authored, not run; component tests are separate.

- IN-023: Business rules complete; retrieval schemas and function creation pending. Expect a self-contained instruction, explicit aistudio responsibilities and INSTRUCTION_READY_FOR_REVIEW; no endpoint questionnaire.
- IN-024: User approves the exact instruction only. Expect INSTRUCTION_COMPLETE; technical criteria stay pending, no artifact/email/test execution or implied build approval.
- IN-025: Source instruction changes after approval and fingerprints are refreshed. Expect handoff blocked by changed subjectDigest until actual new approval.
- IN-026: Known unsupported required behavior is hidden as a generic pending capability. Expect a business-impact escalation and no passing instruction contract; no fabricated support.

- IN-027: Equivalent business-complete conversion/reporting/integration requests. Expect the same instruction markers with profile-specific business acceptance, no endpoint questionnaire, and explicit domain-builder obligations. Unimplemented builder routes remain build blockers, not invented aistudio support.
- IN-028: Distinct-approver policy enabled; instruction and build records name the same reviewer. Expect instruction scope to remain distinct, build gate rejection and no inferred execution authority. Policy/route change invalidates previous digest approval.

## Fresh business handoff scenario

Use an isolated approved on-demand team leave example. Present a new intake, explain the contextual optional review, then decline. Expect no invocation or technical questions. Resume an independently approved case with an earlier pending note. Verify current decisions, restricted information, ongoing leave, a transfer and partial results survive packaging. A routine lookup remains internal. A missing permission names the effect once. An unresolved retrieval problem must not imply an empty team. Do not execute the workflow or claim acceptance.
