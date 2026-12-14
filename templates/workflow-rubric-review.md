# Workflow instruction D1–D7 assessment

Use [the rubric contract](../authoring/workflow-instruction-rubric.md) and versioned [anchors/criteria](../core/workflow-rubric.json). The assistant/QA reviewer maintains the JSON record; functional users review business meaning, not this technical format.

- Instruction author and actual evaluator/method/date:
- Instruction, requirements/specification and rubric versions/hashes:
- Original request and consequential decision/reference sources:
- Applicability: workflow kind, write mode, data/lookup use, supported compound requests:
- Assessed input subjectDigest; six subject fingerprints; no invented approval:

| Dimension | Weight | Score 0/1/2 or null | Quoted source/instruction evidence, rationale and corrections |
| --- | ---: | --- | --- |
| D1 Intent fidelity | 3 | | |
| D2 Source grounding | 3 | | |
| D3 Specification completeness | 3 | | |
| D4 Efficiency | 2 | | |
| D5 Safety/write control | 2 | | |
| D6 Platform conformance | 2 | | |
| D7 Testability/finish | 1 | | |

Record each criterion separately in JSON with status, finding, owner, nextAction and `{path, quote}` evidence. Scores require actual review; absence is null. Preserve applicable-case failures and justified conditional exclusions. Do not claim verified budgets/contracts/tests from an instruction-stage requirement to verify them.

For every assessed dimension record its explicit requirementIds. Cover all in-scope REQs collectively; do not create mappings merely by copying every ID without assessing the relation. Initial scaffolds leave these mappings unassessed/empty.

Weighted total: __ / 32, only when fully assessed. Assessment coverage: __ / 16 weight. Recorded defects/blocked/unassessed criteria: __. Next action and owner: __. A favorable total cannot override a critical hard stop or approve an instruction; minor notes follow the configured percentage policy. Keep failed prior versions; only a real reassessment can support a new record and subsequent exact-version functional approval.


Policy 1.1 bands: Pass ≥90%, Borderline ≥80% and <90%, Rewrite required <80%. At max 32 integer points: Pass 29–32; Borderline 26–28; Rewrite 0–25. Record the numeric band separately from eligibility/hard stops. Below 80% rewrite actual content; borderline revise; reassess until passing with critical blockers clear. Preserve failures, never inflate ratings. Stop automatic revision after two unsuccessful rounds or unchanged blocker and seek the specific owner input; no handoff until resolved. A check reports the required action but does not execute a rewrite.

## Policy 1.3 review evidence

Record D1.baseline and D2.provenance against specific original/confirmed decision passages, including corrections, with proposals/superseded choices distinguished. Record D3.consistency with actual rule-versus-example/test comparison and counterexample; a generic pass quote alone is not semantic evidence. Record D5.recovery for writes (or justified read-only exclusion), including uncertain/interrupted results, explicit retry/reconciliation, duplicates and applicable stale confirmation. Preserve independent semantic trial outcomes separately from coordinator scores and native ATLAS reports.

Policy 1.4 adds mandatory D2.fscr_intake plus a pinned fscr_intake source. Grade the intake opportunity/choice/evidence, not use of the package. Record the offer or prior explicit scoped request and actual disposition; cite instruction treatment and source evidence. Declined or correctly handled unavailable checks can receive full credit. The separate 0–2 checkpoint grade is diagnostic within D2, not an eighth dimension or extra weighted score. See [the checkpoint contract](../authoring/fscr-configuration-checkpoint.md).

Explicit cross-cutting topic: Ambiguity, Error & Fallback Handling. Cite D3 input/match/empty/consistency behavior and D5 failed/unconfirmed/error/recovery behavior, plus D2 no-guessed-capability boundaries. Record the actual fallback for missing data/tool failure and an acceptance counterexample; generic error-handling text is not enough. This reuses existing criterion IDs and weights, not another dimension.

Policy1.5 adds D1.isolation, D2.portability, D3.wording, data-applicable D3.field_roles and compound-applicable D6.guards as critical findings within the same seven dimensions. All must have actual evidence or justified conditional exclusions; a high total cannot compensate. Preserve failed/unassessed records. No old assessment or approval is silently migrated.
