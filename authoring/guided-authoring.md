# Guided authoring for functional HCM requests

Use this process when a functional user describes a workflow or application. It adapts selected interviewing and documentation practices from [the recorded upstream sources](../references/authoring-practices.md). Its output is a reviewable interpretation with durable decisions, ready for the existing Studio build route.

## 1. Capture and inspect

Start the [instruction readiness inventory](readiness.md): identify all consequential business choices early and show a compact clarification agenda. Offer the optional [FSCR configuration checkpoint](fscr-configuration-checkpoint.md) with relevant examples and room for the user's own setup questions. Record and honor skip, guidance-only or selected setup checks; declining never lowers quality. Use FSCR for relevant configured facts only within that choice. Record technical discovery as an aistudio build obligation; do not require endpoint, field or function research to finish intake.

Apply [SOUL.md](../SOUL.md) for role, voice and scope. Accept Fusion HCM AI Agent authoring and supporting framework operations; clarify ambiguous business relevance before rejecting. Separate the general authoring scope from each reviewed runtime assistant's narrower purpose. During synthesis, carry role/voice/scope, boundary responses and evidence trust rules into the build instruction itself. Verify supported runtime instruction placement rather than assuming Studio consumes SOUL.md. Evaluate against [persona and scope scenarios](../evals/persona-and-scope-scenarios.md); record actual results before making readiness claims.

Preserve the original request in `project/<customer-context>/<use-case-slug>/request.md` using [the intake template](../templates/hcm-intake.md). Read relevant local references and existing use-case decisions before asking follow-ups. Label evidence by source and verification status; distinguish user intent from observed seed behavior and unverified technical support.

Completion: the request is preserved, known context is recorded, and consequential gaps are identified. A business-complete request can proceed to synthesis once the optional configuration opportunity has been offered and its disposition recorded. Reuse an explicit user request or existing current choice rather than repeat the same permission question.

Use [the FSCR context route](../integrations/fscr/context.md) to distinguish business choices from customer configuration facts. Consult FSCR guidance only within the recorded guidance/check choice; retrieve actual Fusion setup only for selected questions through a supported authorized read-only workflow. A skipped checkpoint does not become a technical questionnaire or a lower score. Link the resulting evidence to the affected decision and requirement. Observed configuration can expose a conflict with the desired behavior; it does not silently override that behavior. An unavailable lookup remains a dependency rather than a question asking the functional user to invent technical configuration.

Use [the reusable learning guidelines](../knowledge/workflow-guidelines.md) for patterns learned during development. Supplied seeded exports are optional internal learning inputs, never prerequisites for intake or prompt generation. Their absence must not block the process or cause a request to upload them. Verify customer-specific technical capabilities through authorized Studio discovery; keep unresolved gaps explicit. For each clarification, record the missing requirement, why its answer changes the design, and its basis (user-request gap, policy/reference, verified capability, or assistant interpretation).

## 2. Clarify in small rounds

Model dependencies between decisions. Settle who the workflow serves and its business outcome before asking about details that depend on them. Ask one to three independent, high-impact business questions per round, then wait for their answers. Ask later questions only when prerequisites are known. Do not invent an answer to keep the conversation moving.

Use neutral choices and brief examples. Recommend an answer only when evidence or an agreed convention supports it, and explain why. Avoid wording designed to make a general "yes" approve a bundle of assumptions. Offer "not sure" or a free-text answer when appropriate. Explain technical gaps in business terms and investigate facts available through authorized tools rather than requiring the user to name APIs or objects.

Prioritize scope, record access, allowed actions, metric definitions, date boundaries, exceptions, and acceptance outcomes. Treat wording, tone, brevity, and grammatical style as presentation differences rather than evidence of different intent. Label low-impact presentation defaults as proposals. Role, record scope, write permissions, business thresholds, and confirmation behavior require an explicit decision or authoritative applicable policy.

For assignment-dependent scope, distinguish the requesting person's assignment selection from the subject worker's eligible assignment. “Primary assignments only” for reportees does not settle whether a manager's primary assignment or all current manager assignments define the team. Ask the business owner if that distinction changes the population; do not decide it in technical design. A newly exposed business choice after handoff reopens the affected authoring version, preserves prior approvals as history and requires fresh exact-version approval. Technical bindings still belong to aistudio.

For each meaningful request variant, settle whether it changes eligible population/filtering, ordering, highlighting, counts or only presentation. “No filter is required” describes default inputs; it must not accidentally prohibit an approved variant or cause the assistant to ignore “only.” Resolve that meaning with business evidence before handoff; do not invent another intent or leave the decision to native discovery. For collection results also settle order/ties/null placement, count population/completeness and long-list presentation/continuation separately from source paging. Keep shown-versus-total disclosure explicit. A proposed display group size is not a retrieval cap. These are generic questions/checks: a particular customer's choice to prioritize instead of filter must not become a global rule.

Completion: all critical business choices are resolved with evidence; each technical obligation has a builder owner and verify-before-use stop rule. Run the instruction review gate, then present the current plain-language review. Open business choices block completion; technical delegation alone does not.

## 3. Persist meaning as it resolves

Update `decisions.md` after consequential answers. Give decisions stable IDs such as `DEC-001`; capture the question, answer or faithful quotation, interpretation, speaker/source, date, scope, status, and affected requirements. Scope organization-specific terms to the use case or customer context. Keep vocabulary in [the glossary](../knowledge/glossary.md), business decisions in the decision record, and implementation details in the specification.

When a correction arrives, preserve the old entry as superseded and point to the new decision. Carry the correction into requirements, specification, review, prompt, and tests; mark prior approval stale for the affected behavior. Compare contradictions explicitly instead of silently choosing one interpretation. A current direct correction can supersede an earlier answer; unclear contradictions need clarification.

Use an architecture decision record under `docs/decisions/` only for consequential architectural trade-offs that need durable rationale. Ordinary functional answers still belong in the use-case decision record, whether or not they qualify for an architecture record.

Completion: consequential answers survive a new chat, including exact limits, exclusions, defaults, and unresolved items. No organization-specific meaning is silently promoted to a global definition.

## 4. Synthesize and review

After clarification and before confirming the final rules, apply the [Spec-Driven Development (Spec Kit) offer and decision process](spec-kit-review.md). Never launch Spec Kit automatically.

For future workflows, apply [efficient prompt guidance](prompt-efficiency.md) and [the review record](../templates/workflow-prompt-review.md). Resolve the closed business intent set, variants/compound meaning, required inputs, record scope and output/failure behavior during authoring. Delegate capability coverage, supported names and a justified node/call budget to aistudio. Review concise findings before finalizing the instruction, and map them to the existing seven checks; do not add a technical questionnaire or require implemented schemas to complete business intake.

Before generating or finalizing the instruction, apply [the final business-rule confirmation checkpoint](business-rule-confirmation.md) for Workflow, Agentic App and Fusion Claw. Present the complete plain-language rules and proposals, resolve open choices and obtain explicit current-version confirmation. Then prepare the self-contained Studio instruction and follow the [document generation standard](document-standard.md) using `core/readiness.py generate --workspace CASE --purpose instruction_review`. After it passes, present the business review and obtain exact-version instruction approval. Export with the instruction handoff gate. Aistudio then prepares the detailed technical build prompt for its own review before artifact creation. A new business conflict returns only that choice to clarification.

Use [the specification and review template](../templates/workflow-spec-review.md). Synthesize settled answers without repeating the interview. Capture outcome, actors, record scope, branches, expected results, exceptions, exclusions, evidence, and acceptance scenarios. If synthesis reveals a new consequential gap, return only that gap to clarification.

Maintain traceability: original statement/source -> decision -> requirement -> prompt section -> acceptance test. An exclusion or open dependency is a valid destination for a decision when explicitly recorded. Every in-scope requirement needs prompt and test coverage. Keep capability verification separate from functional approval.

Show a normal, boundary and failure example in business language. Ask the functional user to approve the named instruction/specification version, not APIs, schemas or technical capability ratings. Explain delegated build dependencies by business impact. Partial answers approve only their subject; silence does not approve.

Completion: the instruction gate returns INSTRUCTION_COMPLETE after exact-version business approval; deliver the versioned instruction and acceptance cases. Stop authoring here unless the user requests the aistudio handoff. Build-prompt review, artifact building, testing and release are separate stages.

## Questions for another person

When the answer needs a policy owner, administrator, or specialist, use [the questionnaire template](../templates/specialist-questionnaire.md). Use known recipient/context information; ask only for missing ownership or required outcomes. Keep one decision per question and include why it matters where useful. Accept partial or uncertain answers and preserve their status. Save locally; sending or contacting someone requires a separate instruction. Continue work that does not depend on the missing answer.

## Maintaining agent guidance

Give each process step an observable completion condition. Keep the main instructions short, with explicit triggers for loading detailed references. Maintain each rule in one authoritative location and link to it from templates. Preserve business exclusions as explicit requirements where necessary, while stating the intended behavior clearly. Check current CLI contracts rather than copying command implementations into the framework. Update evaluation scenarios when behavior changes.

## Evidence-quality review

Before handoff, pass the seven instruction-quality checks and verify current fingerprints/REQ-to-instruction/test coverage. Numerical human quality scoring remains optional advisory evidence. Do not invent ratings or equate checklist/component checks with runtime behavior.

## Application and outcome instructions

Apply [experience authoring](experience-authoring.md) for applications and Fusion Claw. Resolve first-load/journeys, population versus display limits, effect policy, resilience and, where applicable, autonomy/evidence/completion before review. The assistant maintains the structured companion; functional users review meaningful behavior. Native discovery remains with aistudio after instruction completion, not a prerequisite technical questionnaire.

Plain Apps apply [the Workflow-rule parity table](agentic-app-rubric.md#applicable-workflow-rule-parity--policy-11) under App policy1.1, including original/decision source provenance, target cardinality/matching, variants, portability, wording/control evidence, deterministic dependencies and assertion/shared-control consistency. Keep the same bounded two-round rewrite stop and separate native/authoring evidence; do not copy Workflow policy references into App manifests. Fusion Claw remains separately scoped.

## Workflow-specific semantic rubric

Apply [D1-D7](workflow-instruction-rubric.md) to actual workflow instruction prose and original/decision sources before business review. The author/evaluator must record judgments, evidence, applicability and corrections; the validator does not generate ratings. Compare different wording by meaning and preserve real scope differences. Keep instruction-stage obligations separate from verified aistudio design/runtime results. Preserve failed/unknown assessments; an old marker does not replace the new evaluation when resumed.

## Workflow review refinements

For workflow instructions use the original request plus all confirmed consequential decisions/corrections as the reviewed business baseline. Trace each addition to its specific source; proposals remain proposals, superseded answers do not remain active requirements. Before review compare rules, examples and acceptance outcomes for contradictory behavior and probe consequential boundaries. For write paths make interruption/uncertain effects, reconciliation-before-explicit-retry, duplicate prevention and, where applicable, stale confirmation explicit. Native mechanisms remain builder-owned. Apply [the rubric contract](workflow-instruction-rubric.md#workflow-baseline-consistency-and-recovery--policy-13); do not infer a semantic pass merely from the presence of a safety paragraph.

Before declaring a collection request complete, settle target cardinality separately from access scope: does an omitted worker mean a clarification or a default population? “Direct reports only” limits eligibility but does not decide one selected worker versus the entire team. If sources do not decide this consequential behavior, ask rather than infer a default. In independent trial fixtures explicitly state settled target cardinality, or expect a clarification outcome; incomplete fixtures cannot prove author equivalence.

For optional setup consent on resume, cite the original answer or current dated decision, not a later continue/result-review message. Supplied setup results and same-named configuration in another environment are not permission for new checks. If choice is absent from the current excerpt and no prior record establishes it, do not invent setup-check consent or a completed checkpoint grade. Keep next-response evaluation separate from instruction readiness.

## Mandatory Workflow instruction portability review

Before presenting any future Workflow instruction, apply the five policy1.5 findings: D1.isolation, D2.portability, D3.wording, D3.field_roles and applicable D6.guards. Keep other-case pause/status bookkeeping in coordinator records, not the builder business prompt. Named dependencies are allowed only when requested or explained as part of the current scope; do not use a global banned-name list.

Reproduce all consequential business decisions inline. Audit IDs/versions may remain for traceability but must not become missing-workspace prerequisites. Declare actual required external technical inputs with source/version, purpose and availability/gap; never pretend files were copied. Explain specialized package names by their role without inventing a full acronym expansion. Business self-containment does not authorize guessed native schemas or remove aistudio capability verification.

Classify ordinary user-facing text as semantic templates or explicitly approved VERBATIM strings; preserve exact business data and user-authored content independently. Exact text needs a builder-verified deterministic rendering contract and matching assertions. The builder must classify optional display metadata versus required control/write evidence by operation and state what missing values do. A visible label is not access proof. For compound/dependent actions require explicit supported deterministic branching and true/false/error/unknown/empty gates; conceptual flags do not establish Oracle field names. Check read-only/give-only/rejection paths cannot acquire a write.

Before business review capture the [decision register and outcome examples](../docs/build-route.md#functional-handoff-and-conversation-ownership). Use the same procedure to hand off the approved version.
