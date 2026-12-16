# Generic authoring lifecycle and separation of duties

The same lifecycle applies to HCM workflows, agentic applications, data conversion, reporting and integration. The user sees plain-language reviews, outcomes, limits and the next business decision. Record completion markers internally and show their codes only when requested. The assistant resolves the artifact profile and builder route internally; it does not ask the user to select commands, endpoints or schemas.

| Duty | Owner | Business-user involvement | Gate/marker |
| --- | --- | --- | --- |
| Final business-rule confirmation (Workflow/App/Claw) | Business owner with authoring coordinator | Review all rules and proposals before instruction generation | BUSINESS_RULES_CONFIRMED; no instruction/build authority |
| Business interpretation | Authoring assistant with business owner | Clarify only consequential business choices | INSTRUCTION_READY_FOR_REVIEW after completeness/quality checks |
| Instruction acceptance | Business owner | Approve exact business behavior and acceptance outcomes | INSTRUCTION_COMPLETE after exact-version/subject approval |
| Technical discovery and build planning | Assigned technical builder | Return only a genuine business conflict or scope change | BUILD_PLAN_READY_FOR_REVIEW, a reviewed plan/prompt request, not proof of executable readiness |
| Technical assurance and build-scope authorization | Technical reviewer with security/integration owners | No API/schema review by functional users | BUILD_READY only when technical criteria and separate scope approval are evidenced |
| Execution and operational validation | Authorized execution owner and applicable platform controls | Only business/UAT outcomes where needed | Runtime evidence; no execution permission is implied by instruction markers |
| Release | Authorized release owner under deployment policy | Business acceptance where required | Release evidence; release gate automation is not implemented by this pilot |

Markers describe stages, not one actor doing every job. The pilot implements the instruction-review, instruction-handoff and technical build-readiness checks; the build-plan marker is a builder response contract. Execution/release remain separately authorized stages, not new automated gates or permissions in this pilot. Completion of authoring does not claim the end-state artifact was built.

## Artifact profiles

`core/artifact-profiles.json` registers supported authoring profiles, compatible logical builder routes and additional business/technical checks. Common checks cover scope/actions, exceptions and acceptance. Feature checks such as employee access, absence metrics and notifications are selected by meaning, not blindly attached to every artifact.

| Profile | Business owner reviews | Builder owns | Current route boundary |
| --- | --- | --- | --- |
| workflow | Intended behavior, branches, records, outcomes | Tools/functions, bindings, graph and validation | aistudio |
| agentic_application | User tasks, screens/navigation/actions and outcomes | App structure, interaction/workflow bindings and validation | aistudio |
| data_conversion | Source/target business meaning, inclusion, business mappings, reject handling and reconciliation outcomes | Physical mappings, extraction/load design, formats, execution and validation | Authoring profile only; configured domain-builder route still required before execution |
| reporting | Measures/definitions, audience, scope, expected totals and presentation | Data model/query/layout implementation and reconciliation | Authoring profile only; no reporting artifact backend claimed |
| integration | Business event/data exchange, direction, business exceptions and duplicate/recovery outcomes | Transport, mappings, credentials, interfaces and implementation | Authoring profile only; no integration artifact backend claimed |

Register a new profile by defining its business versus technical criteria and permitted logical route, updating the readiness schema enum and regression fixtures. No upstream package edit is needed. A logical domain_builder role is not a connected tool or verified executable backend. Actual route availability/capability is a technical obligation; never route unsupported artifact types to aistudio merely because the instruction gate passed.

## Separation policy and evidence

Approval records have distinct scopes and owning roles: review.reviewerRole=business_owner for instructionScope; buildReview.reviewerRole=technical_reviewer for buildScope. No approval is copied across duties. Technical review uses a separate build_subject_digest over its actual plan/artifact/evidence/context/scope, not the business instruction digest. Fingerprinted subjects/case plan, selected features, artifact profile, builder route and separation policy form the approval digest, so changes invalidate old approvals.

The starter enables distinct named approvers; the pilot explicitly records role separation without requiring different people. Administrators configure separationOfDuties.requireDistinctApprovers=true to require different named instruction/build approvers; the build gate rejects the same normalized reviewer identity in both roles. This setting is not a question for a functional user. Actual enterprise identity, RBAC and release authorization remain enforced by the host/platform; text declarations are not authenticated identities. Do not claim this offline guard is a security boundary or enterprise certification.

The mandatory seven instruction-quality checks, stable requirement coverage and minimum case plan apply to every profile. Unknown/blocked technical dependencies stay in the builder appendix and block affected use. Missing critical business meaning or a known unsupported requirement blocks instruction completion. Optional numerical human scoring is separate and never fabricated.


Current pilot decision: retain one coordinator. No runtime multi-agent topology or parallel shared-state authors are being introduced. Independent development-time review, when explicitly requested, remains separate assurance work.


## Builder ownership after instruction completion

After INSTRUCTION_COMPLETE, aistudio owns all workflow/application capability discovery, supporting local artifacts and build validation. Do not invoke FSCR or route technical gaps back to FSCR in that stage. The approved instruction carries the established business/configuration facts; aistudio verifies what it needs through its own supported routes. Reopen authoring only for a genuine business requirement change, with a new version and review.

## Bounded implementation feedback

Apply [bounded builder investigation](../integrations/builder-investigation.md) after handoff for every profile. Technical failures produce builder-owned blocker receipts rather than reopening approved business requirements. Promote reviewed reusable lessons with regressions and documentation; retain fixture-specific evidence privately. Instruction completion, observed runtime compatibility and complete acceptance remain distinct.

## Outcome-enabled applications

Fusion Claw is represented by agentic_application plus autonomous_outcomes. Follow [experience authoring](experience-authoring.md); no new lifecycle or authorization marker is introduced. Business owners approve outcomes/policies, aistudio owns technical discovery/design/build and native test mapping. ATLAS remains primary for built workflows/applications; unverified outcome-runtime coverage is explicit. Existing approvals are not automatically transferred to changed app contracts.

## Final business-rule checkpoint

Apply [business-rule confirmation](business-rule-confirmation.md) across Workflow, Agentic App and Fusion Claw before instruction generation/finalization. Require BUSINESS_RULES_CONFIRMED separately from exact-version instruction approval. The supported readiness/export route rejects missing or stale confirmation. Preserve existing baselines; migrate a resumed case only through explicit review, never by copying prior approval.

## Checks at stage boundaries

The coordinator uses this checklist privately. Requirements describe business outcomes. A stage marker records evidence and never grants permission. Show the user what is ready, what remains uncertain and which business decision is needed. For example, ask whether the proposed workflow handles a reporting change correctly. Do not display internal codes by default.

| When | Required action and evidence | If incomplete |
| --- | --- | --- |
| New or resumed request | Use the [router](../router/README.md) for stage and route. Check [case files](../project/_template/README.md), version, last decision, scope and schema. Use one writer. Preserve paused cases and approved source records. | Resolve the affected version or owner before changing state. |
| Interpretation | Apply [guided authoring](guided-authoring.md), the glossary and [intake cases](../evals/intake-scenarios.md) before assessing intent. Preserve exact identifiers, quotations, sources, assumptions and corrections. Use local specialist questions only for missing decisions. | Send nothing without a separate request. Continue independent tasks. |
| Configuration | Apply [configuration](../integrations/configuration.md) and [FSCR intake](fscr-configuration-checkpoint.md). Ask with a business example. Honour initial refusal and reuse suitable prior facts. Record source path, section, time, context, authority and coverage. Verify [association reads](../integrations/fscr/organization-discovery.md) through their declared route. | Keep unverified details open. Never use a maintenance action to answer a read or infer Studio support from setup facts. |
| Before instruction review | Apply [readiness](readiness.md) including the seven checks. Use the [workflow rubric](workflow-instruction-rubric.md) for workflows including backing workflows. For applications and outcomes apply [experience authoring](experience-authoring.md) and [experience scenarios](../evals/experience-authoring-scenarios.md). Use [App assurance](agentic-app-rubric.md) for plain apps, including 90 percent and all hard stops. | Hold the affected review for missing evidence or unresolved business decisions. Assign technical gaps to the builder with owners and verification stops. Never invent scores. |
| Before approval or resuming after a correction | Compare the request, dated decisions, rules, specification, instruction and acceptance cases. Map each change to affected sections and test IDs. Record prior and new status, date, owner and evidence in a successor revision. Check for conflicting pending or rejected statements, distinguishing dated history from current intent. | Mark affected items needs revision. Preserve prior approvals as history, never copy them to changed scope. Require current human review. |
| Handoff | Keep the approved instruction unchanged and give the builder its [package](../docs/build-route.md#functional-handoff-and-conversation-ownership). Reconcile source versions, approved scope, execution mode, privacy, examples and permitted effects. Use approval-bound evidence for operational claims. | Missing permission stops that action only. Keep builder questions internal. A business change requires renewed review. |
| Build | Apply [reuse](../integrations/README.md), [quality](../integrations/aistudio/quality.md) and [bounded investigation](../integrations/builder-investigation.md). Confirm current handoff, case index, builder route, mode, locks and independent native journal. Allow at most one diagnostic and one evidence-backed repair after an initial failure. | Stop on failed repair or third failure at one boundary. Preserve the blocker and learning. Resolve possible effects with independent evidence. Do not bypass the managed route. |
| Acceptance | Follow [ATLAS](../integrations/aistudio/atlas.md) and [persona scenarios](../evals/persona-and-scope-scenarios.md). Check the actual runtime placement, rejected requests before data access, live permissions, continuations and required judging separately. Run only authorized steps. | Record not run, deferred or blocked accurately. Never replay a side effect to recover evidence. |
| Release | Follow [architecture](../docs/architecture.md), [evaluation ownership](../evals/README.md) and [measurement](../governance/measurement-plan.md). Verify exact sources, deployment needs and version-dependent product claims. Keep authoring scores, technical tests and deployed outcomes separate. | Record unknowns. No collection, telemetry, release or certification follows from a score. |

Store reusable procedures in authoring, contracts in core and schemas, routing in router, adapters in integrations, business guidance in knowledge, reusable formats in templates, source notes in references, scenarios in evals and contributor guidance in docs. Store case records separately from generated Studio material. Distribute only independently written, sanitized examples. Use the [learning rules](../knowledge/workflow-guidelines.md) before consulting seeds or preparing any release.
