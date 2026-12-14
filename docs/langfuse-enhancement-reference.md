# Langfuse decision and portable evaluation boundary

Langfuse deployment is not adopted. No prompt/customer data export, hosted service, SDK instrumentation or Docker dependency is enabled. This project uses its own standard-library datasets, saved-output checks and comparison reports under evals/portable/.

The portable controls are inspired by dataset/experiment/evaluation concepts; they are not a bundled Langfuse implementation. Canonical versioned fixtures, deterministic gates, pinned input/output evidence, separately recorded semantic review and comparisons remain distinct. Judges are advisory where defined and never grant business/build authorization.

See [portable evaluation](../evals/portable/README.md) and [dataset governance](../evals/dataset-governance.md). A later observability/service integration needs its own data-flow, hosting, privacy, scope and deployment review. Oracle ATLAS stays primary for built artifacts. No third-party telemetry or data collection is authorized by this reference.
