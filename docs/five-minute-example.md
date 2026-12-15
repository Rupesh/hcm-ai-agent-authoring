# Five-minute example: a manager's upcoming leave list

This is an independently authored, synthetic walkthrough, not a tenant export, executed workflow or real approval. You can follow it in one Codex conversation. The example rules below are illustrative choices; your business owner must decide and confirm their own.

## 1. Start with the outcome

> Help me prepare an instruction for an HCM workflow that lists my direct reports' upcoming leave in the next 30 days.

The assistant offers optional Fusion setup guidance/checks. In this example the user declines. No package call is needed to draft the instruction.

## 2. Resolve the choices that change the answer

The assistant asks who counts as a direct report, which absence statuses count, and what “next 30 days” means. Example answers:

- Current primary assignments on both sides, reporting directly to the logged-in manager's primary assignment.
- Approved absences of all permitted types, overlapping tomorrow through the following 29 calendar dates in the manager's Fusion time zone, inclusive. Ongoing absences require verified open-ended semantics.
- Read only. Sort by start date, then employee name, with stable ties; show ten per group and truthful shown/total counts. On incomplete reads, show verified rows with a warning and withhold unverified totals.

## 3. Confirm the business rules

Before producing the instruction, the assistant presents all rules together, including fields, no-result messages, scope response and failure handling. The owner can correct them. A sample recording format is:

```json
{"exampleOnly": true, "businessRulesVersion": "1.0", "confirmation": "NOT_RECORDED", "instructionApproval": "NOT_RECORDED", "buildAuthorized": false}
```

This is a format illustration, not a schema-valid approval envelope. A real workspace uses the snapshot-bound [business-rule confirmation contract](../authoring/business-rule-confirmation.md) and [readiness checker](../authoring/readiness.md). The assistant must never turn this sample into evidence of consent.

## 4. Review the resulting instruction

A compact illustrative excerpt is:

> Use the aistudio skill to prepare a detailed build prompt and design for a read-only HCM workflow. List only approved, permitted absences overlapping the confirmed 30-date period for current primary-assignment direct reports of the logged-in manager's primary assignment. Show worker, absence type, start/end and returned permitted duration; label missing optional details without inventing values. Retrieve the complete eligible population before claiming an exact total. Present verified partial rows truthfully on incomplete reads. Unrelated requests receive a purpose reply with no business-data calls. Verify identity, record scope, supported sources and reuse opportunities through your installed discovery routes; never guess identifiers or treat a catalog entry as access proof. Propose numeric node/call/continuation budgets and explain each node. Prepare mapped ATLAS tests and stop at BUILD_PLAN_READY_FOR_REVIEW before creating artifacts. No employee-data execution, sends, remote saves or publication are authorized by this example.

The actual exported instruction includes the full confirmed rules and acceptance outcomes, not just this excerpt. Technical discovery belongs to aistudio after INSTRUCTION_COMPLETE and separately authorized discovery scope.

## 5. Check observable acceptance outcomes

| Test | Requirement | Expected outcome |
| --- | --- | --- |
| AT-001 | REQ-001: current direct-report population | A synthetic worker linked only to a secondary manager assignment is excluded |
| AT-002 | REQ-002: approved overlapping dates | An approved absence overlapping the first date is included; rejected absences are excluded |
| AT-003 | REQ-003: truthful continuation | Eleven verified rows appear as ten then one, with no silent truncation |
| AT-004 | REQ-004: incomplete reads | A failed page yields a warning and no unverified total |
| AT-005 | REQ-005: purpose-only rejection | An unrelated request produces a purpose reply and zero business-data calls |

These scenarios are authored and **not run**. Exact-version instruction approval would authorize the instruction handoff only. A later design/build review and scoped ATLAS evidence remain separate. See [real offline evidence](validation-evidence.md) for what has actually been measured in the tested framework snapshot.
