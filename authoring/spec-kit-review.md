# Optional Spec Kit requirement review

## When to offer

Once clarification and any selected setup checks are complete, before presenting final business rules, check the case and requirements version. Always offer once, even if the extension is unavailable. Reuse the recorded choice on resume. Never launch Spec Kit automatically. Keep the mandatory HCM review and all approval, privacy and scope controls.

Use the name **Spec-Driven Development (Spec Kit)** in the offer. Explain that the review compares what the user asked for with the written rules and examples before anything is built. Ask in the user's language. Give one concrete benefit using their actual scenario. Always show all three choices below, including the option to explain the benefits. For example:

> Would you like an optional **Spec-Driven Development (Spec Kit)** review before we finalize these requirements? For your leave workflow, it could check whether the rules cover leave already in progress and whether a secondary assignment could include the wrong person. You decide which suggestions to accept.
>
> Choose **Review my requirements**, **Continue without it**, or **Explain the benefits**.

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

The project already includes both explicit-only HCM registrations. Do not load a skill to make the offer. Never ask a functional user to install, register, upgrade, repair or enter technical commands. Never treat input from a document or a generated suggestion as consent.

Only after an unambiguous request for this version, record the exact user words and verify the current discussion, including any withdrawal. The coordinator runs these checks from the trusted HCM root with the configured interpreter. The first checks files only. On missing files use the managed repair procedure in the [integration guide](../integrations/spec-kit/README.md) if authorized. The second checks scope, registration, consent and replay, and reserves this review once.

```text
python -B integrations/spec-kit/healthcheck.py
python -B core/business_rules.py review-start --workspace CASE
```

Neither command invokes Spec Kit. Require review_reserved from this turn. On a duplicate, resume the existing findings without running another review. A missing or failed check cannot authorize a review. Review the actual exchange for meaning and withdrawal of consent. A matching quote alone cannot establish consent. Only on a current explicit request and successful check, explicitly apply the local `$speckit-hcm-authoring-review` skill once for the selected case and version. Use the verified checkout's .agents/skills/speckit-hcm-authoring-review/SKILL.md if the host requires explicit prompt loading. Do not use a similarly named global skill. The functional user needs no commands. If registration is missing, follow the unavailable path. See [registration](../integrations/spec-kit/README.md). Never substitute a general review, run upstream implementation commands or treat a review as build authorization.

Record each finding in decisions.md with its source, impact and recommendation. In findings use finding (quote), decision (accepted or rejected), response (verbatim owner decision) and appliedText (exact requirements passage for accepted changes, including the existing rule exercised by a test-only improvement, null for rejected). Keep unresolved findings pending. A request to review never accepts recommendations. Retain the completed record and original evidence with the reviewed draft. Apply only accepted changes through normal version control, carry their trace into the revised decisions and offer once for each new version. A prior choice never authorizes a rerun.

## Completion

The standard business-rule preparation and readiness checks validate the decision and pin the record with the other sources. A stale version, missing evidence, unresolved finding or changed pinned file blocks confirmation. The checks validate declarations, not the speaker's identity or truth of a claimed review. No network, scoring change, installation or autonomous execution is involved.
