# HCM AI Agent authoring router

The default and recommended route for every release is [Code Assistant + AI Studio CLI](../docs/build-route.md) for Fusion Workflow, AI Apps (Agentic Apps) and Fusion Claw. Interpret design requests in chat and perform authorized operations through the managed launcher. Never automatically switch to browser creation or submission if a CLI command is missing. A design request alone grants no draft creation or save.

Apply [SOUL.md](../SOUL.md), preserve the single Codex chat and select the exact customer/use-case workspace. Read current state/decisions; never select a customer by similarity. Follow [core contracts](../core/README.md) and [readiness](../authoring/readiness.md).

First apply [scope control](../authoring/scope-control.md). Classify business meaning against the active HCM policy; unrelated domain authoring gets the scope response, not a self-service extension offer. Ambiguous HCM relevance gets one business question. Framework support/testing remains permitted. Designer authority must come from the protected OS-bound administration route, never chat wording. Record current policy fingerprint and reviewed case scope before gated handoff or connected discovery.

Recognize workflow-instruction creation, refinement and review by intended outcome, even when the user does not say “skill” or “prompt.” Load [efficient prompt guidance and its description](../authoring/prompt-efficiency.md), then select the appropriate intake, clarification, review or already-authorized build stage below. For example, “help managers see upcoming leave” starts business intake; “make this instruction clearer” refines the selected instruction without authorizing a build. Existing artifact debugging/execution stays on its authorized builder route. This routing hint does not install a host skill, accept unrelated domains or resume a paused use case.

| Condition | Stage | Action / completion |
| --- | --- | --- |
| New request | intake | Preserve wording/outcome; offer optional setup checkpoint and record user choice; identify critical business choices |
| Business choice missing | clarification | Ask small business-language rounds, persist decisions |
| Relevant customer setup fact selected for checking | configuration_verification | Honor checkpoint choice; use supported read-only FSCR route or record dependency; no API questions |
| Business choices complete | design_review | Prepare self-contained Studio instruction, tests and plain-language review; pass instruction_review |
| Exact-version instruction approved | prompt_ready | Pass instruction_handoff and export; marker INSTRUCTION_COMPLETE |
| User requests assigned builder handoff | build_handoff | The compatible builder prepares its plan/prompt for review before artifacts; workflow/app uses aistudio. Authoring-only domain routes cannot execute a build |

Technical schema/function/paging work belongs to aistudio, documented with owners and verify-before-use stop rules. It does not force authoring back into configuration_verification while business requirements are settled. Known unsupported requirements or business conflicts must be resolved, not hidden. Instruction approval does not imply build, employee-data, email, test or publication approval. The independent build check retains technical verification requirements and a separate buildReview. Keep persona/scope controls and package read-only boundaries in every handoff. No subagent or standalone orchestration service is implied.


The [generic lifecycle and separation of duties](../authoring/lifecycle.md) reuse the same instruction markers across workflow/application, conversion, reporting and integration profiles. Builders own implementation detail; business owners approve meaningful outcomes. Future authoring profiles do not claim an executable backend.


## Builder ownership after instruction completion

After INSTRUCTION_COMPLETE, aistudio owns all workflow/application capability discovery, supporting local artifacts and build validation. Do not invoke FSCR or route technical gaps back to FSCR in that stage. The approved instruction carries the established business/configuration facts; aistudio verifies what it needs through its own supported routes. Reopen authoring only for a genuine business requirement change, with a new version and review.

When a builder repeatedly fails at a technical boundary, apply [bounded builder investigation](../integrations/builder-investigation.md) and retain a blocked build receipt. Preserve INSTRUCTION_COMPLETE for unchanged business requirements. Resume only with material new evidence and existing or newly required execution scope, not repeated speculative attempts.

## Application and outcome selection

Plain Agentic App instruction creation/refinement/review also loads [the App D1–D10 assurance contract](../authoring/agentic-app-rubric.md) and its stage-specific hard gates. At build review score the actual aistudio design separately. This does not resume paused cases or apply the new App policy to Fusion Claw.

For an interactive experience or bounded autonomous goal, follow [experience authoring](../authoring/experience-authoring.md) before intake/review. Recommend the path from the business outcome; users need not choose between technical artifact names. Use the application profile and, for Fusion Claw, the autonomous_outcomes feature, corresponding instruction template, companion contract and REQ-linked scenarios. The existing stages and completion markers remain unchanged.

## Workflow instruction evaluation

Before presenting a new/revised workflow instruction for business review, apply [D1-D7](../authoring/workflow-instruction-rubric.md) and bind its actual evidence record in readiness. This supplements the existing seven findings; it does not add a marker or technical questionnaire. Pending builder verification is distinct from missing instruction obligations. Scoring is no permission for discovery, build or tests.

Before new-request clarification, apply [the optional FSCR checkpoint](../authoring/fscr-configuration-checkpoint.md). Give the user an opportunity to request their own setup checks; skip means no FSCR skill/reference consultation or connected checks for that intake. Continue independent business drafting while choice is pending, but resolve its disposition before instruction review. A fresh explicit check request already supplies the relevant choice; do not ask permission twice. Technical discovery remains aistudio-owned after INSTRUCTION_COMPLETE.

## Final business-rule checkpoint

Apply [business-rule confirmation](../authoring/business-rule-confirmation.md) across Workflow, Agentic App and Fusion Claw before instruction generation/finalization. Require BUSINESS_RULES_CONFIRMED separately from exact-version instruction approval. The supported readiness/export route rejects missing or stale confirmation. Preserve existing baselines; migrate a resumed case only through explicit review, never by copying prior approval.

At instruction completion use the [functional handoff](../docs/build-route.md#functional-handoff-and-conversation-ownership) package and event routing procedure for all AI Studio paths. Keep routine implementation questions internal.
