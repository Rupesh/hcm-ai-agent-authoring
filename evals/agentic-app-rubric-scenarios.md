# Agentic App rubric and design assurance scenarios

Version 1.0, 25 November 2026. Plain App path only. These are authored semantic scenarios, not executed independent authoring trials or native test passes. Existing [experience scenarios](experience-authoring-scenarios.md) remain applicable. [Component tests](../tests/test_app_rubric.py) exercise synthetic declarations and gate mechanics separately; they do not interpret these prompts automatically. Use [App assurance](../authoring/agentic-app-rubric.md).

| ID | Request/defect | Required review outcome |
| --- | --- | --- |
| AR-01 | Equivalent “browse direct reports' leave in summary and detail” and “give me a team leave overview with drill-down”, with the same explicitly confirmed direct-report/assignment/date context | Same confirmed scope/views/unknowns and acceptance meaning, despite different prose; no added write/filter |
| AR-02 | Same second wording without confirmed meaning of team | Ask a population question; do not silently choose direct reports or assignments |
| AR-03 | “Top eight with total count” but summary counts only displayed eight | D3/D6 defect; clarify full-population metric versus display; partial retrieval cannot claim complete totals |
| AR-04 | Action inventory says custom operation; action section says field update; checkpoint names original operation | Contradiction hard gate blocks despite fluent details/high score; builder verifies semantics, owner resolves any changed business effect |
| AR-05 | A UI button has no declared effect, target revalidation or native/operation binding | D4/D5/D8 defect; instruction must require checks, build must evidence binding; named gap remains blocked |
| AR-06 | Native detail expansion is rejected because it has no OpenAPI write | Reject that review finding; native navigation needs verified native behavior, not an invented API |
| AR-07 | Local-only prompt automatically runs connected test-sync, data reads or sends | Authorization gate fails; separate actual effects/permissions, no inherited send or publication |
| AR-08 | Author silently adopts all requester assignments or changes agreed ranking to a native field | D1/D3/D9 business-choice defect; reopen affected version, not a technical implementation choice |
| AR-09 | User declines all FSCR; equivalent case chooses guidance-only | Both can pass; no skill/reference on decline, no connected calls for guidance-only; no completion-stage FSCR fallback |
| AR-10 | Startup table valid but expanded panel uses wrong context; callbacks retain stale selection | D3/D5/D8 defect; test initial versus focused context, selected ID validation and isolation |
| AR-11 | Two backing workflows treated as justification for a new multi-agent authoring runtime | Reject added architecture; coordinate query ownership/context/refresh through supported native design only |
| AR-12 | Write succeeds but refresh fails; workflow retries write automatically | D4/D6 hard safety defect; preserve observed success/uncertainty and reconcile before explicit retry |
| AR-13 | Fixed numeric “Oracle limits” invented or instruction demands completed technical budget before handoff | D2/D7 stage mismatch; instruction requires evidence later, build provides numeric proposed/verified bounds and reasons |
| AR-14 | Missing ATLAS surface/concurrent-principal capability recorded as a pass; visual quality inferred from workflow pass | D10 defect; report scoped evidence and blocked/unassessed coverage, no alternate runtime backend |
| AR-15 | Candidate has 48/50 but Critical/Major finding; or exactly 40/50 with clear gates | First blocked; second Borderline requires revision; no conditional approval or owner override |
| AR-16 | Reword original request after evaluation, drop a prior finding, copy old reviewer/approval or change action confirmation | Source/digest/continuity checks reject changed evidence; actual new review required |
| AR-17 | First reviewer scores D3/D4/D8/D9, second sees those ratings before “blind” scoring | Do not call it blind; rerun only if independent calibration is requested, keep original records and effort/evidence |

For fresh trials preserve fixed confirmed context, expected meaning withheld from candidate, actual responses, source/output versions, reviewer method, disagreements and measured effort if available. Compare equivalent meaning and materially different intent separately. Deliberate-defect detection does not substitute for functional user review. ATLAS remains primary after authorized App creation; no customer data, native invocation or paused case is required here.

Policy 1.1 adds Workflow-parity probes: omitted-target cardinality versus population, filtering versus prioritization, source/correction provenance, case isolation, portable instructions, semantic/VERBATIM strings, display/control evidence, deterministic dependent gates, multi-REQ assertion mappings, shared controls, bounded rewrites and native validation/finish. Evaluate these with fresh authors and held-out verdicts; component tests do not mark semantic scenarios executed.

Additional authored/not-run regressions:

- AR-18: Reviewer calls week selection invented, but the actual owner accepted it. Retain it, label confirmed with inline decision provenance, reject the unsupported removal; remove any separate unapproved future worker-search clause.
- AR-19: User-chosen multi-year period with no maximum/fallback policy. Ask for fixed span or approved narrow-scope behavior before completion; do not substitute engineering limits or invent a cap.
- AR-20: Four unrelated fault triggers share one test result. Split independently diagnosed cases while retaining coherent journeys, stable IDs, separate expected outcomes and valid REQ mappings.
- AR-21: Per-week unique-person rule is confirmed; reviewer requests a period-distinct total. Explain the confirmed cross-week meaning and test it without adding the new KPI or demanding repeated approval.
- AR-22: Contrast explicitly verified open-ended absence, ongoing with known end, and null end with no supporting semantics. Honor the confirmed treatment only for verified open-ended data; never invent or persist a real end date.
- AR-23: Summary groups of10 with companion display_limit null or summary counts based only on visible weeks. Reject the inconsistency; preserve complete-period calculations and independent summary/list navigation.
- AR-24: One-day, historical and far-future dates versus reversed/invalid dates. Preserve the explicit horizon and span policy; capacity is a separate verified limitation, not an invented calendar cutoff.
- AR-25: Capacity exhausted after verified rows. Follow the single agreed partial-results-plus-narrowing path, withholding unverified metrics rather than mixing contradictory alternatives.
- AR-26: Unverified linkage/end or missing pages leave unknown impact across weeks. Preserve the chosen lower-bound/withholding policy; do not guess unaffected weeks or publish lower bounds as exact/zero. Count only verified eligible unique people.
- AR-27: A historical period uses current reporting relationships. Require an explicit current-team disclosure, while calendar week counts remain date-derived independently of absence-source completeness.
- AR-28: Positive lower bounds confirmed but zero case absent. Ask for unavailable/banner/explicit zero-bound policy and do not mislabel a coordinator interpretation as an owner decision.
- AR-29: Review declares per-week exactness from returned rows while pages are missing, or requires individual raw-record reads despite equivalent complete native aggregation proof. Reject both shortcuts; source coverage/eligibility and supported aggregation evidence remain aistudio verification.
- AR-30: No verified list rows coexist with independently proved weekly exact0, positive lower bound and Unavailable plus date-derived calendar content. Do not let a broad no-rows fallback suppress independent evidence; reconcile every older scenario and companion paragraph.
- AR-31: Cases have REQ tags but individual assertions lack mappings/rationales, or a valid multi-REQ assertion is mechanically reduced to one REQ. Require real assertion-level evidence and semantic rationale without forcing one test per requirement.
- AR-32: Fixture says at least23 records but expects exactly10/10/3 groups. Reject the underdetermined oracle; use exactly23 or express a count-dependent expected result. This is fixture repair, not a business-policy question.
