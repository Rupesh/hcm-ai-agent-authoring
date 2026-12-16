# Optional Spec Kit requirement review

## When to offer

Once clarification and any selected setup checks are complete, before presenting final business rules, check the case and requirements version. Always offer once, even if the extension is unavailable. Reuse the recorded choice on resume. Never launch Spec Kit automatically. Keep the mandatory HCM review and all approval, privacy and scope controls.

Ask in the user's language. Give one concrete benefit using their actual scenario. For example:

> Would you like an optional Spec Kit review before we finalize these requirements? For your leave workflow, it could check whether the rules cover leave already in progress and whether a secondary assignment could include the wrong person. You decide which suggestions to accept.
>
> Choose **Review with Spec Kit**, **Continue without it**, or **Explain the benefits**.

Do not present illustrative questions as discovered defects. An explanation request gets a tailored example and an invitation to choose. Neither silence nor a generic request to proceed with another stage counts as consent. A decline proceeds directly to normal confirmation without a scoring penalty. Never install, start, retry or schedule Spec Kit in response to a lifecycle event.

## Record the decision

Use the private case's [starter record](../project/_template/spec-kit-review.json) referenced by the spec-kit-review role in state.json. Copy the case object (customerContext and useCase) and current requirementsVersion. Preserve the offer and the user's exact response in decisions.md and quote them in offer and response. Keep case data out of distributed source. For the same version continue an open conversation without repeating the offer. Preserve earlier records and approvals before changing version or choice. Do not retrofit confirmed legacy cases. Use the new starter role for new cases and for explicitly reopened legacy requirements before a new review.

| User decision | Recorded state | Next step |
|---|---|---|
| No answer or explain | pending or explain, outcome pending | Wait for a clear choice. No invocation or confirmation. |
| Decline | declined, skipped | Leave findings empty and reviewEvidence and continueResponse null. Continue normally. |
| Explicit request | accepted, pending | Verify consent, availability and case scope before manual review. |
| Unavailable or failed | accepted, unavailable | Explain the limitation. Quote the reason in reviewEvidence and obtain a separate continueResponse to proceed without review. Never simulate findings. |
| Completed | accepted, completed | Quote a review summary in reviewEvidence. Record every finding and the owner's decisions. A genuine no-findings result can have an empty list. |

## Manual review only

After a specific request, the coordinator runs the local check from the HCM root with the configured interpreter:

```text
python core/business_rules.py review-choice --workspace CASE
```

This checks declared evidence and invokes nothing. Review the actual exchange for meaning and withdrawal of consent. A matching quote alone cannot establish consent. Only on a current explicit request and successful check, use the registered `$speckit-hcm-authoring-review` skill with the selected case and version. The functional user needs no commands. If registration is missing, follow the unavailable path. See [registration](../integrations/spec-kit/README.md). Never substitute a general review, run upstream implementation commands or treat a review as build authorization.

Record each finding in decisions.md with its source, impact and recommendation. In findings use finding (quote), decision (accepted or rejected), response (verbatim owner decision) and appliedText (exact requirements passage for accepted changes, null for rejected). Keep unresolved findings pending. A request to review never accepts recommendations. Retain the completed record and original evidence with the reviewed draft. Apply only accepted changes through normal version control, carry their trace into the revised decisions and offer once for each new version. A prior choice never authorizes a rerun.

## Completion

The standard business-rule preparation and readiness checks validate the decision and pin the record with the other sources. A stale version, missing evidence, unresolved finding or changed pinned file blocks confirmation. The checks validate declarations, not the speaker's identity or truth of a claimed review. No network, scoring change, installation or autonomous execution is involved.
