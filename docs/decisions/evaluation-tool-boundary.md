# Optional Harbor and Oracle-native test ownership

Date: 22 November 2026. Status: **accepted architecture direction, user instructed**. Implementation update, 22 November 2026: restricted task packaging and trusted local verifier smoke implemented; 16 component checks passed. Harbor package/provider and native Codex trials remain uninstalled/unexecuted. Local Docker is unavailable by constraint; no remote environment is available, and current user scope is local verifier smoke only.

## Decision

Keep optional Harbor development evaluation assets under `evals/harbor/`. It assesses interpretation, clarification and generated instruction quality. Keep existing component/readiness checks, and keep Oracle ATLAS as the test backend for built Studio workflows/applications through aistudio. Codex remains the single business-user entry point and the product keeps one coordinator.

The authoritative tool/evidence boundary is [evals/README.md](../../evals/README.md). The authoritative preference for relevant supported Oracle components is [the integration policy](../../integrations/README.md#oracle-delivered-capability-reuse). No new runtime integration, compulsory dependency, lifecycle marker or execution authority follows from this choice.

## Rationale and consequences

Independent repeated authoring evaluations address a real gap that dossier validation and native workflow testing do not cover. Using a development harness does not require replacing either assurance route. Oracle's delivered build/test/lifecycle capabilities should be assessed and reused before creating competing framework implementations.

Harbor remains optional development tooling under evals/. Sandbox compatibility, protected grading, authentication, model budget and trial quality need their own evidence. Do not infer a benchmark pass, enterprise readiness or permission to resume a paused use case.
