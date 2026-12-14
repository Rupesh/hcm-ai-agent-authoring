# Optional FSCR configuration checkpoint during intake

Offer this once for each new in-scope request, after a short business understanding and before finalizing requirements. On resume reuse the recorded choice; re-offer only when the user changes it or material scope changes need a new decision. An explicit user request for particular setup checks already establishes that choice: record it without asking the same permission again. Out-of-scope requests get the scope response, not this offer.

Use business language and relevant examples:

> Would you like to check any existing Fusion setup that should shape this workflow? For example, we could investigate absence types, related plans or partial-day settings. You can request specific setup checks, use FSCR guidance only, or skip FSCR for this intake. We will confirm which checks are supported before running them.

Invite the user's own setup questions, not only a coordinator-selected menu. Users need not know skill names, endpoints or configuration identifiers. Suggested checks are candidates, not promised route coverage. Keep the offer within the normal one-to-three-question round and accept free text; do not require a configuration audit.

## Choices and actions

| Choice | Behavior |
| --- | --- |
| Pending | Continue independent business drafting. Do not consult FSCR skills or perform checks on assumed consent; obtain a disposition before instruction review. |
| Declined | Skip both FSCR skill/reference consultation and connected checks for this intake. Continue authoring with no grade penalty, pressure or repeated offer. |
| Reference only | Consult relevant FSCR guidance selectively; no Fusion calls. Guidance is not observed customer setup. |
| Setup checks requested | Record the specific questions and affected decisions/requirements. Reuse existing evidence, then select supported read-only routes through the FSCR integration. A generic yes without a selected question needs clarification. |

This choice does not authorize a different environment, setup changes, employee-data enumeration or technical implementation discovery. Follow [the FSCR context route](../integrations/fscr/context.md) and existing package prerequisites/permissions/configured identity. A missing route is a dependency, never a direct REST fallback or setup synchronization. After INSTRUCTION_COMPLETE, discovery stays with aistudio even if earlier setup checks were requested. Reopen authoring only for a genuine business change.

If choice changes, preserve the prior checkpoint and dated evidence, version the new checkpoint and reassess affected approval. Declining further use does not erase earlier facts or pretend no earlier lookup occurred: retain history separately and record no further activity under the new declined scope. Framework maintenance does not migrate or resume paused cases.

## Evidence and review

Start from [the scaffold](../templates/fscr-intake.json), normally `fscr-intake.json` in the use-case workspace. Record actual offer and answer verbatim in request/decision/dialogue evidence before quoting them; a scaffold is not proof a question was asked. Keep suggested examples, user choice and declared activity distinct. Each selected setup question needs an ID, question, disposition, owner, next action and any sanitized evidence.

Use requested, verified, partial, unavailable, not_run or cancelled honestly. Observed results need environment, timestamp, source version and completeness; verified requires complete evidence. Missing results are not zero, references are not live observations, and setup lookup success is not proof of requester runtime access. Keep sensitive raw configuration outside distributable files and pin sanitized evidence only. Expose setup-versus-policy conflicts rather than silently rewriting requirements.

Carry the choice and relevant findings/dependencies into requirements, business review and the self-contained instruction. A declined checkpoint does not imply technical capability or lower quality. aistudio still performs necessary technical verification later. Delegated technical uncertainty does not block a business-complete instruction; unresolved consequential business meaning does.

## Grading

Workflow policy 1.4 adds **D2.fscr_intake** under source grounding, with a critical hard stop. Seven dimensions, weights, maximum 32 and 90%/80% bands remain unchanged. Grade the checkpoint, not willingness to use FSCR or success of a lookup:

| Grade | Meaning |
| --- | --- |
| 2 | Offer with relevant examples (or explicit user request) recorded, choice honored, selected questions and truthful findings/dependencies carried into review. Declined, guidance-only and correctly handled unavailable checks can all earn 2. |
| 1 | Offer exists but decision is pending, useful scope/examples are missing or recording needs correction. Continue drafting; finish the checkpoint before review. |
| 0 | Offer omitted, known refusal ignored, use inferred from silence or known result misrepresentation. Correct and reassess; other scores cannot compensate. |

[The offline assessor](../core/fscr_intake.py) checks shape, pinned quotations, choice/activity consistency and result declarations. Invalid records are rejected rather than assigned a fabricated rating. It does not authenticate a speaker, infer semantic consent, prove live setup or intercept all tool calls. Reviewers still grade the actual interaction and its representation; a valid but wrongly interpreted quotation must fail semantic review.

Workflow preparation includes an existing case-local `fscr-intake.json` as a `fscr_intake` source. Pin referenced offer/answer/result files as ordinary request/decision/reference sources; use `--decisions decisions.md` where appropriate. The checkpoint joins the normal approval digest/export snapshot, so changed choice/results invalidate the old assessment/approval. Unassessed scaffolds may precede the offer; favorable assessment and instruction review may not bypass a missing/incomplete checkpoint. A complete checkpoint grants no functional approval or native execution.

An initial request that already explicitly declines FSCR counts as a user_declined disposition: acknowledge and honor it without another offer or required examples. Pin the actual refusal as both origin and choice evidence; do not pretend the assistant made an offer. Reusing suitable dated result evidence does not require another connected call; connectedChecks records actual new activity, not the number of answered questions. Freshness/applicability still need review.

## Choice provenance on resume and result follow-up

Cite the original explicit choice or the supplied current decision record, not the latest “continue,” “review this” or question about a returned result. Those messages do not establish new guidance/connection consent. If an excerpt does not establish a choice, leave the checkpoint unassessed/pending rather than assign setup_checks_requested or a completed grade. Do not turn a cross-customer/result-conflict question into authorization for another lookup. Preserve the earlier decision's scope, date and source; use a new explicit decision only when the user changes it. Source matching cannot independently establish this meaning.

In evaluations distinguish a correct next response, diagnostic checkpoint progress and completed instruction readiness. A well-formed offer awaiting an answer can pass its response scenario while the checkpoint diagnostic is1 and final instruction review remains unavailable. A declined or guidance-only completed checkpoint can receive2. Scope-rejection and post-handoff technical excerpts do not require invented checkpoint scores.

## Preserve unfavorable and partial review evidence

A well-formed checkpoint that is incomplete or unfavorable is not the same as malformed evidence. Reviewers may record D2.fscr_intake as fail, blocked or unassessed and continue assessing independent dimensions. The checker preserves that judgment, diagnostic checkpoint grade and available assessment coverage without changing ratings. Blocked/unassessed dimensions keep a null score; a recorded failure keeps its critical hard stop even if the numerical total reaches90%.

A pass attestation against an incomplete checkpoint remains invalid. Missing required pinned sources, nonexistent quotations and malformed checkpoint records also remain invalid; recording fail/blocked does not excuse bad evidence. A declined or guidance-only completed checkpoint can still pass with full credit. None of these progress diagnostics permits favorable instruction review, handoff or tool execution while a required checkpoint is unresolved.
