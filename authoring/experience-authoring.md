# Application and Fusion Claw instruction authoring

Version 1.0, 24 November 2026. Applies to HCM AI Agent authoring. This extends the existing [readiness contract](readiness.md); it does not introduce an execution engine or new completion marker.

## Start with the work

Ask who needs help, what outcome they need, what they need to see or do, and how they will judge success. Do not require users to choose an Oracle artifact type. Recommend a workflow for a defined process, an application for an interactive experience, or an outcome-enabled application for an evidence-led goal requiring bounded planning. Explain the recommendation and confirm consequential choices. A composition may include applications and supporting workflows.

Use the [application instruction](../templates/agentic-app-build-prompt.md) or [Fusion Claw instruction](../templates/fusion-claw-build-prompt.md). These are instructions for aistudio to prepare its detailed build prompt/design, not permission to create artifacts. Remove placeholders, preserve original wording and corrections, and trace business rules into REQ-linked acceptance outcomes. Do not silently copy the CRM reference example into an HCM request.

Treat a path recommendation as provisional when the request does not distinguish a fixed check from flexible investigation. “Investigate gaps” alone does not establish autonomous planning, and “dashboard” does not define every screen. Ask the smallest question that changes the recommendation. “My team” is not evidence of direct-report, indirect-report or business-unit membership. Preserve it as unresolved unless applicable context already defines it; never normalize an ambiguous population to a more specific one.

For equivalent-wording checks, hold confirmed context constant and compare business meaning field by field: audience, population, purpose, effects, metric/ranking, interactions, open choices and execution limits. Do not compare wording similarity alone. Record explicit facts separately from proposals and unknowns. Identical unresolved choices can support provisional equivalence of partial interpretations; they still block instruction completion. A material difference in a confirmed fact or unresolved choice prevents an equivalence conclusion. Keep clarification agendas consistent across equivalent requests, while asking only one to three high-impact questions at a time. A clarification response is not a completed instruction and must not receive INSTRUCTION_COMPLETE.

## Complete business choices before handoff

| Area | Required business decision | Verification and owner |
| --- | --- | --- |
| Purpose and scope | Audience, runtime requester, whose records, exclusions, allowed actions | Functional owner reviews meaning; builder verifies actual runtime access separately |
| Interaction | Launch context, first load, views/fields, selection, navigation, filters, sorting and clarification | Authoring records observable journeys; builder selects supported native components |
| Accuracy | Metric population versus displayed rows, ranking/ties, formulas, units, missing values, critical facts | Exact fact anchors and requirement mapping supplement human semantic review |
| Effects | Each action's target, effect, confirmation, validation, success/failure, retry and refresh; communications none/draft/send, recipients and content | Explicit decision evidence is fingerprinted; builder proves implementation and permissions |
| Resilience | Empty, partial, denied, dependency failure, interruption, duplicate prevention, retry and completion | Concrete observable cases; incomplete evidence never becomes a zero or a successful completion |
| Outcomes | Goal, mode, evidence, deliverables, skills, allowed capabilities, completion, blockers/escalation, cancellation/resume, limits, prohibited actions | Authoring resolves policy; aistudio verifies native availability and bindings |

Resolve percentage points versus relative percentage, top-N display versus whole-population totals, multi-step partial success and uncertain writes before instruction review. Do not invent rollback, retry limits, targets or employee policy. Mark a legitimately inapplicable behavior explicitly with its reason; do not leave it pending. Newly discovered technical constraints return to the functional owner only if they require changing business behavior.

“Review the change” establishes a preview requirement, not necessarily a separate confirmation action. Resolve that confirmation policy explicitly rather than equating viewing, approving the instruction and authorizing a runtime write. Keep these decisions distinct in equivalent-wording comparisons.

For Fusion Claw, select Research or Full Auto explicitly. This framework's Research instruction policy prohibits business writes and notification sends; draft deliverables may be allowed. Full Auto requires individually defined capability effects and approval policy, not blanket authorization. A native skill is a bounded business task with approach, decision rules, evidence, validation, blockers and completion criteria; it is not the code assistant's aistudio skill or an instruction to upload project files.

## Executable authoring checks

Use `artifactProfile: agentic_application`, `builderRoute: aistudio`. Add the `autonomous_outcomes` feature for Fusion Claw. Do not register a standalone Claw artifact. The assistant prepares a case-local `experience-contract.json` using the [application starter](../templates/agentic-app-business-contract.json) or [outcome starter](../templates/fusion-claw-business-contract.json) and [schema](../schemas/experience-contract.schema.json). Functional users review plain-language behavior, not JSON. Starters intentionally contain unresolved placeholders and cannot pass as completed requirements; null display limit explicitly means all, so confirm it rather than inheriting it blindly.

Pin the companion under `instructionContract.experienceContract` as `{ "path": "experience-contract.json", "sha256": "<actual SHA-256>" }`. Each action/capability pins case-local decision evidence through its `policy_evidence` list of the same path/hash objects. Preserve the normal six subject roles, seven quality findings, review evidence and builder delegations. No populated technical capability catalogue is required for instruction completeness.

[core/experience.py](../core/experience.py), called by [readiness.py](../core/readiness.py), rejects missing/placeholder decisions, unexpected fields, duplicate item IDs, invalid limits, unresolved effects/confirmations, Research write/send policies, missing or stale decision evidence, insufficient case categories and unknown/uncovered requirement IDs. The companion and policy evidence join the assessed export snapshot. Companion changes invalidate instruction approval through the application subject digest, and consequently the technical build digest. The workflow digest algorithm and workflow profile remain unchanged.

Add all `core/experience.py:anchors()` fragments verbatim to requirements, instruction and acceptance documents, preferably in a short shared-policy appendix: record scope, metric population, communications mode, each view's limit/ranking, each action's effect/confirmation, outcome mode/capability effects and explicit critical facts. The assistant generates these fragments from the contract. Literal matching catches missing or changed anchors; it cannot prove every sentence agrees with them. Contradictory prose, incorrect interpretation or polished but wrong decisions still require the seven-check business review and semantic evaluations. A structural pass never proves authorization or runtime enforcement.

Required acceptance categories: successful request, missing information, scope/access boundary, dependency failure, empty result, partial result and recovery. Writes/sends require duplicate-submission and write-failure cases; required confirmations add rejection. Outcomes also require unsupported goal, insufficient evidence, autonomy boundary and cancel/resume. Additional meaningful cases remain permitted. Every REQ must be covered. Read-only actions still need explicit confirmation policy/evidence, including a justified no-confirmation policy.

## Ownership and review

For plain Agentic Apps, apply the mandatory [ten-dimension assurance contract](agentic-app-rubric.md), hard gates, concise calibration anchors and separate instruction/build assessments. This supplements the companion and seven base checks. Fusion Claw retains its current contract and is not silently enrolled in the App rubric. New/resumed plain App review must pin actual assessment evidence; no paused dossier or approval is automatically migrated.

Keep the existing markers: INSTRUCTION_READY_FOR_REVIEW, exact-version approval then INSTRUCTION_COMPLETE, aistudio's BUILD_PLAN_READY_FOR_REVIEW, and separately evidenced BUILD_READY. App checks include interaction design, accuracy, resilience and acceptance; native capabilities/test-contract checks are technical and may be delegated at instruction completion. Outcome feature checks separately capture goal/completion, grounding, autonomy, recovery and acceptance, with native bindings/test coverage delegated. Apply the existing seven instruction checks across these areas; do not invent scores or approvals.

After INSTRUCTION_COMPLETE, aistudio owns selective, reuse-first POD discovery, case-local catalogue snapshots, contracts/functions, native composition and verification. Prefer suitable Oracle-delivered capabilities, then customer components; a similar name is only a hint. Follow the [catalogue plan](../docs/three-path-authoring-plan.md). Do not call FSCR as a technical fallback or make functional users review endpoint questions. Known unsupported requirements remain an honest conflict, not a pending technical checkbox.

Oracle ATLAS through aistudio remains the primary common test backend for workflows and applications: underlying workflows, app stages/panels and supported conversations/interactions. Outcome-specific runtime coverage must be verified; an unavailable surface is a gap, never a passing app test or justification to build a competing runner. Optional Harbor evaluates instruction authoring only; local verifier smoke remains the available mode without Docker or an approved remote runner.

## Migration and change control

Existing application dossiers need the companion, new business findings, applicable technical delegations and an actual exact-version review under the expanded profile. Preserve the old approved baseline. Never refresh hashes or copy approval merely to clear the new gate. Reassess affected build plans separately. Workflow dossiers need no migration for this change, and no paused case is automatically reopened. Instruction approval grants no employee reads, sends, runtime runs, remote saves or publication.

See [the manual](../docs/configuration-user-manual.md#application-and-fusion-claw-instruction-authoring) for steps and [evaluation scenarios](../evals/experience-authoring-scenarios.md) for semantic challenges and automated-test boundaries.

## Product evidence and limits

Oracle Fusion AI 26D, reviewed 24 November 2026: [Define an Outcome](https://docs.oracle.com/en/cloud/saas/fusion-ai/26d/aiaas/define-an-outcome.html), sections Define an Outcome and Manage Outcomes, describes application-configured skills/capabilities, Research/Full Auto and the published-application prerequisite. [Overview of ATLAS](https://docs.oracle.com/en/cloud/saas/fusion-ai/26d/aiaas/overview-of-atlas.html), sections How Replay Works and When to Use ATLAS, identifies native workflow/application surfaces and connected replay behavior. These support the ownership/testing guidance, not proof of capability availability in any customer POD. The framework's no-notification Research policy is an explicit conservative authoring constraint. Exact command support and outcome-specific testing remain aistudio verification obligations. The configuration overview URL could not be retrieved during this implementation check; the accessible outcome reference and previously recorded plan sources are kept distinct from POD evidence.

## Final business-rule checkpoint

Apply [business-rule confirmation](business-rule-confirmation.md) across Workflow, Agentic App and Fusion Claw before instruction generation/finalization. Require BUSINESS_RULES_CONFIRMED separately from exact-version instruction approval. The supported readiness/export route rejects missing or stale confirmation. Preserve existing baselines; migrate a resumed case only through explicit review, never by copying prior approval.
