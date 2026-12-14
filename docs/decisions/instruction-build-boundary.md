# Separate instruction completion from implementation readiness

Date: 2026-11-21. Source: explicit project-owner direction in Codex. Status: implemented process decision; no approval of a particular workflow instruction is implied.

Problem: the previous combined gate required verified endpoints, schemas, paging, grants and notification configuration before even completing the authoring instruction. This duplicated aistudio work and forced functional users into implementation discussions.

Decision: the framework owns complete business interpretation, exact decisions, self-contained instruction, acceptance outcomes and a plain-language review. Aistudio owns technical discovery, supported function creation, detailed build prompt, artifacts and technical validation under its own gates. Business-complete instructions may delegate technical work with an owner and verify-before-use stop. Known unsupported requirements or business conflicts still block instruction review until resolved.

Quality remains mandatory through seven documented instruction checks, fingerprints of six subjects, source-to-REQ/instruction/acceptance mapping, exact-version and subjectDigest approval, no-overwrite export and regression coverage. Recorded assistant checklist findings are not independent semantic evaluation. Numeric human scoring remains optional advisory evidence; no score is fabricated or made a business-user endpoint questionnaire. Production release can add separately agreed QA sign-off.

Markers: INSTRUCTION_READY_FOR_REVIEW, then INSTRUCTION_COMPLETE after instruction approval. Aistudio returns BUILD_PLAN_READY_FOR_REVIEW before artifacts. BUILD_READY is a distinct technical/scope prerequisite check, not runtime or production success. No artifact or service is executed by the authoring gate.

Migration: readiness 1.0 fails closed; preserve history, migrate to 2.0, add technical handoff fields and instructionContract/buildReview, prepare current subjects and seek actual exact-version approval. Old approvals and metadata findings are not promoted into new approval or verified runtime evidence.


Further owner direction on 2026-11-21 requires shared lifecycle markers and segregation of duties for conversion/reporting/integration extensions. Implemented common role/scope checks, profile registry, explicit builder ownership and optional distinct-approver enforcement (starter true, pilot false). These profiles do not install unimplemented backends. The case plan and route/separation policy participate in the approval digest.
