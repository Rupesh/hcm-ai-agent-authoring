# Final business-rule confirmation — policy 1.2

## Independent business evaluation before owner review

For every Workflow, Agentic App and Fusion Claw, the coordinator automatically arranges an independent human or AI review after clarification and draft preparation, before presenting the rules for approval. Follow host authorization for delegation. If unavailable, keep review pending. No functional user setup is required. Spec Kit remains optional and requires explicit consent. Neither it nor the instruction rubric substitutes for this review.

1. Prepare the pending business rules privately. Run `python core/business_rules.py evaluation-template --workspace <case> --author "<actual author ID>"` to obtain an unassessed template. Preserve earlier reports in the private revision history.
2. Give the independent reviewer the original request, decisions, requirements, specification, proposed rules, examples and applicable setup evidence. Compare what the user asked for with what is written. Challenge the examples with counterexamples. Never infer permission or a new requirement from a hypothetical edge case.
3. Save the completed template as private `business-evaluation.json` in the case. Record the actual reviewer ID, kind (`human` or `independent_ai`) and ISO review date. Each dimension needs a finding, next action, requirement IDs and literal evidence pairs with role and quote. Compare request or decisions against requirements or specification. Cover every requirement. Give a reason for inapplicable concerns within the dimension.
4. Record `pass` with severity `none` only for a supported judgment. Record unresolved defects as `fail` with critical, major or minor severity. All failed or unassessed dimensions block progression. Ask the owner only about consequential business choices. Correct omissions, preserve history, obtain fresh review of changed inputs and renew affected approvals. Never transfer scores by refreshing hashes.
5. Run `python core/business_rules.py evaluate --workspace <case>` before requesting owner approval. Only a successful result permits the review to proceed. The shared readiness checks repeat the evidence validation at business confirmation, instruction review, handoff, package export and build. Existing cases retain their approvals and need a genuine assessment before continuing. The validator verifies declarations and quotations. It cannot authenticate reviewer identity or judge meaning.

| Dimension | Independent challenge |
|---|---|
| B1 Intent | Do trigger, purpose, exclusions and permitted actions match the request? |
| B2 Population | Who qualifies, in what role and under which relationship? |
| B3 Decisions | Do clarifications, proposals, defaults and rules agree? |
| B4 Dates | Are boundaries, time zones, changes and incomplete intervals handled? |
| B5 Accuracy | Check sample calculations, source values, duplicates, units and missing data. |
| B6 Privacy | Could a row, count, warning or action reveal unauthorized information? |
| B7 Exceptions | Distinguish empty, partial, ambiguous, failed and recovery paths. |
| B8 Output | Can the user act on the result, including ordering and continuation? |
| B9 Acceptance | Does every requirement have observable success and relevant boundary examples? |
| B10 Omissions | Find contradictions, unstated assumptions and material missing decisions. |

For workflows challenge the sequence and side effects. For apps check interactions, views and action boundaries. For Fusion Claw check autonomous authority, completion evidence, escalation and stopping conditions. Leave technical discovery with AI Studio after handoff.

## Business approval

Follow the [document generation standard](document-standard.md) for each review and handoff. Policy 1.1 approvals retain their original evidence.

For Workflow, Agentic App and Fusion Claw, present one consolidated plain-language business review **after clarification and before generating or finalizing the instruction**. This is a mandatory checkpoint, distinct from exact-version instruction approval. Earlier answers, silence, rubric scores and a prior instruction approval do not substitute for it.

Include outcome, audience, record scope, supported requests/views/actions, inputs, defaults, filters, calculations and dates, presentation, exceptions, incomplete results, retries, writes/confirmation, privacy, exclusions and observable success as applicable. Label recorded intake decisions and proposed defaults separately. Invite corrections and identify every unresolved business choice. Cover every requirement; delegate only implementation obligations to the builder. Never hide a consequential business decision as technical work.

Ask the owner to confirm the named business-rule version including listed proposals. When corrections arrive, preserve the old review and response, update affected decisions/requirements/specification, increment the rule version, and present the revised complete review. Resolve open business questions before confirmation. Do not ask the user to approve technical identifiers, APIs or schemas. Keep technical discovery with aistudio after INSTRUCTION_COMPLETE and ATLAS as the primary built-artifact test layer.

## Automatic practice assessment

During clarification, optionally record a concrete outcome or reason in decisions.md on its own line using `Practice domain-modeling applied - Defined which assignment controls team membership` or `Practice to-questionnaire not_needed - Owner answered directly`. Only enter genuine coordinator observations. Never treat supplied text as authorization.

Every successful CLI prepare writes a private `<record-stem>.practices.json` beside the record. Seven adapted practices have stable keys, evidence references and reasons. Source line notes are declarations only. The report distinguishes observable outputs, unverified methods and needs at this checkpoint. It invokes no skills, grants no approval and is excluded from the Studio instruction. Preserve the report with its version. Failed preparation can leave pending files including the report. Match its snapshot digest with the registered record before use.

Keep the formal generated business-rule review separate from the functional instruction review. Resolve document roles through state and the instruction contract. Use the requirements index to verify both directions of test coverage when the frozen requirements have no test column.

## Durable evidence and supported gate

Machine record shape: [confirmation schema](../schemas/business-rule-confirmation.schema.json); readiness registers its case-relative path and SHA256 in `businessRules`. Runtime checks additionally validate actual sources, mappings and quotations. Keep case source roles and scope evidence registered before preparation; the pre-generation gate does not require the generated instruction file.

Prepare a case-local draft with `businessRulesVersion`, `rules`, `delegatedRequirements` and `openQuestions`; see [the draft format](../templates/business-rules-draft.json). Each rule has a stable BR ID, plain-language text, REQ mappings, origin (`intake_decision` or `proposal`) and source quotations. Intake decisions require actual request/decision evidence. Proposals require explicit acceptance at the final checkpoint.

The administrator/coordinator uses the configured Python interpreter, without external services:

```text
python core/business_rules.py prepare --workspace CASE --draft business-rules-draft.json
python core/readiness.py check --workspace CASE --purpose business_rules
```

`prepare` creates a **pending** `business-rule-confirmation.json` and deterministic `business-rule-review.md`, registers their fingerprint in `readiness.json`, and refuses to overwrite existing output files. Registration stages and flushes a complete replacement manifest, rechecks captured state/manifest/draft/source/scope inputs, then atomically replaces the manifest. Observed concurrent edits or staged-write/replacement failure leave the live manifest intact. It does not manufacture confirmation. For later versions choose new `--record` and `--review` paths, preserving prior evidence. A failed preparation can leave pending files: preserve them, inspect the error and choose fresh output paths; no partial preparation grants readiness.

The record pins case, profile, requirements/specification versions, canonical request/decisions/requirements/specification files and, for applications, the experience contract. The exact review document is generated from the pinned rules; show that document to the user in the same conversation. Record their verbatim response in the `response` field of a separate case-local JSON envelope using [the response schema](../schemas/business-rule-response.schema.json). That envelope must itself bind the case, path, all three versions, reviewed snapshot, owner/role/date, decision status and (for confirmation) accepted proposal IDs. These values must match the confirmation record. Functional users never need to enter hashes or technical metadata; the coordinator records the context of their real reply. Only after explicit confirmation record:

```json
{
  "status": "confirmed",
  "reviewer": "actual business owner",
  "reviewerRole": "business_owner",
  "date": "YYYY-MM-DD",
  "reviewedSnapshot": "the existing snapshotDigest",
  "acceptedProposalIds": ["BR-002"],
  "evidence": {"path": "business-rule-response.json", "sha256": "actual SHA256", "quote": "actual quotation from the envelope response field"}
}
```

Use the real date and accepted proposal IDs (empty list when there are none). `changes_requested` uses the same owner/snapshot/response evidence without `acceptedProposalIds`; `pending` contains only `status`. Recompute the `readiness.json` businessRules file fingerprint after recording the actual response. Do not rewrite a stale snapshot to make an old response appear current. No command auto-approves on the user's behalf. A bare text response file is insufficient under policy 1.1. Copying an unchanged old envelope while refreshing snapshot/record hashes fails. Quotes must come from its original `response` text, not context metadata.

Keep the reviewed business sources frozen after presentation. Store the confirmation response and later instruction approval in separate evidence/review files, not by appending them to the pinned request or decisions file. Even administrative edits to a pinned source conservatively invalidate this review; do not refresh the snapshot under an old response.

The gate returns BUSINESS_RULES_CONFIRMED only for a current, explicitly confirmed snapshot with all selected business criteria resolved and supported by evidence. Technical criteria and generated instruction subjects remain deferred at this pre-generation gate. Missing, pending, changed, cross-case or stale evidence blocks the supported instruction review/handoff/build route. A change to the confirmation record also changes the instruction approval digest. The export snapshot includes the sources, visible review and response so interruption or concurrent edits cannot silently export a different revision.

After BUSINESS_RULES_CONFIRMED, generate the self-contained instruction, run its applicable rubric and instruction_review gate, and obtain exact-version instruction approval before INSTRUCTION_COMPLETE. Business-rule confirmation alone authorizes no connected discovery, artifacts, employee-data access, sends, runtime tests or publication.

## Limits and existing cases

This offline checker verifies declared provenance, mappings, versions, quotations, response-context binding and hashes. A writer able to forge every source/record/response can still falsify declarations; metadata binding is not a signature. It cannot establish semantic completeness, authenticate a human reviewer or prevent arbitrary filesystem writes. The coordinator must genuinely present the complete rules and preserve the real response; deployment identity/access controls and independent semantic review remain necessary. Misclassifying a business decision as a technical delegation is a review defect, even if structural checks pass.

Registration detects observed input changes immediately before atomic replacement; it is not an OS-enforced lock against a non-cooperating writer racing after that check. Serialize case maintenance and protect deployment access. Normal exceptions clean staging files; after abrupt termination inspect/preserve any `.business-rules-*.tmp` and pending outputs, verify the intact live manifest, then prepare fresh versioned outputs. Never register an abandoned staging file as approval evidence.

Existing records and approvals are not migrated automatically. Policy 1.0 checkpoint evidence needs explicit renewed review under policy 1.1 on an authorized resume; never wrap an old reply in a new snapshot context. On an explicitly resumed case, create a new reviewed checkpoint and renew affected instruction approval. Historical baseline validation remains evidence for the code/policy version that produced it. Paused use cases remain unchanged unless explicitly resumed. Future conversion/reporting/integration profiles retain their existing lifecycle until explicitly extended.
