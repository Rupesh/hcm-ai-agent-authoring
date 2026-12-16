# Single chat experience for functional users

The user enters through one Codex session and describes the business outcome in ordinary language. The same conversation supports clarification, customer setup checks, review, and approved build/test work. The user does not need to operate a CLI, identify APIs, understand MCP, or open another VS Code or terminal session.

## User journey

1. Describe the need. The assistant preserves it and asks only consequential business questions.
2. Review findings. The assistant offers an optional setup checkpoint, honors skip/guidance-only/scoped checks and explains actual findings or gaps in plain language. Studio technical discovery remains separately owned and authorized.
3. Review the design and build prompt. Show expected behavior, examples, exclusions, unresolved issues, and the exact scope requiring approval. Save the prompt for traceability and optional export; copying it into another tool is not a required step.
4. Request or confirm the build. The same Codex session loads the installed `aistudio` skill and relevant references, then invokes the bundled CLI using supported operations from the selected writable workspace. An internal handoff changes instructions/tool context, not the user's session. It does not imply a separate subagent or automated adapter exists.
5. Review results. Explain what was created, checked, or left unresolved. Present meaningful links and evidence. Keep connected side effects and publication within their own approved scope.

## Carry decisions across turns

On a resumed case, consult the latest applicable decision record and reviewed version before summarizing, proposing examples or describing readiness. A short recap does not cancel a decision. If the record is unavailable, say what remains unverified. Ask only about consequential gaps. When corrected, update the affected rule, examples and acceptance checks together and renew affected reviews. Keep proposed defaults visibly provisional throughout the conversation.

For leave reports, test the following distinctions in business language.

| Situation | Treatment when confirmed | Clarification for new intake |
|---|---|---|
| Empty or partial results | Distinguish an empty team from a team with no qualifying leave. An incomplete check retains verified rows with a warning and fresh retry. With no verified rows give only the warning and retry. | Ask which empty outcomes a manager needs to distinguish. |
| Continuation | If visibility of even one record changes, stop and offer a new check without exposing the change. Do not silently skip it or continue from cached results. | Propose restarting when visibility cannot be confirmed. |
| Earliest first | Use the agreed sort key and stable ties through all groups. | Ask whether an ongoing request that started last week sorts by original start or first qualifying date. |
| Mixed duration | With full days only, show Monday and Wednesday on one row if Tuesday was partial. Keep original dates separate. | Resolve language using the prior discussion. Ask if the meaning is genuinely ambiguous. |
| Combined intents | Apply the generated report's scope rule before lookup. If it accepts one intent, ask for the report alone and perform no lookup. | Distinguish the designed workflow from the authoring assistant's own scope rules. |

For Workflows, Agentic Apps and Fusion Claw, describe the complete sequence when asked what remains. Independently assess business requirements, obtain current business confirmation, review the detailed instruction and obtain its exact-version approval. Independently check the outgoing builder prompt against approved decisions and scenarios, then present that exact text for separate owner confirmation before export. A previous revision, an instruction approval or an approved plan cannot substitute for this decision. Explain technical verification, build and runtime authorization separately.

The assistant can stop at prompt delivery when that is what the user requests. Design approval alone does not imply every deployment or remote action is authorized. Avoid duplicate approvals for the same already-reviewed scope.

For future workflows, [prompt-efficiency review](../authoring/prompt-efficiency.md) happens inside this process. The user resolves business intent, combinations, record choices and outcomes; aistudio supplies capability coverage and a lean technical design. Do not turn the review into questions about node budgets or APIs. Present concise findings and meaningful exceptions, rather than private reasoning or a long exploration transcript.

## Operational ownership

Follow [SOUL.md](../SOUL.md) for role, voice and scope. Be helpful and specific rather than adversarial. Accept technical setup/maintenance needed for this HCM framework. For mixed requests, continue the permitted HCM portion. Explain applicable boundaries without asking again for authorization already given. Generated assistants receive their own narrower persona in supported runtime instruction fields.


Administrators or implementers provision package locations, supported runtimes, OAuth, environment access, external writable storage, and role permissions. The assistant reuses configured access. If an interactive sign-in is genuinely required, guide the user through that interaction without asking for passwords in chat. Explain business impact and route technical setup failures to support; do not make learning commands a prerequisite for a business user.

Prefer messages such as "Checking the sickness absence setup" and "The HR recipient could not be verified" over internal command names or API errors. Preserve detailed technical diagnostics in approved evidence storage and offer them when useful to an implementer. Show platform approval prompts honestly when they occur; do not imply they can be hidden or bypassed.

## Current implementation boundary

This contract governs the assistant through project instructions and supported tools; it is not a standalone application UI or autonomous router. Each installation must establish package invocation, authentication and authorized service access separately. Persona guidance is explicitly loaded through AGENTS.md and carried into exported instructions. Record actual native evidence before claiming runtime persona/access enforcement or production readiness.


## Instruction completion boundary

Follow [the separate instruction and build gates](../authoring/readiness.md). Business users review behavior and acceptance outcomes, not APIs. INSTRUCTION_READY_FOR_REVIEW becomes INSTRUCTION_COMPLETE only after exact-version approval. Aistudio owns technical discovery, supported function creation and detailed build-prompt preparation; pending builder obligations do not imply instruction failure or build readiness.


The [generic lifecycle and separation of duties](../authoring/lifecycle.md) reuse the same instruction markers across workflow/application, conversion, reporting and integration profiles. Builders own implementation detail; business owners approve meaningful outcomes. Future authoring profiles do not claim an executable backend.
