# Agentic App instruction/design review

Use [the App assurance contract](../authoring/agentic-app-rubric.md). This human-readable checklist supplements the pinned machine assessment; it is not a score or approval by itself.

- Case, stage (instruction or build), exact document versions/hashes, actual author/reviewer/method/date.
- Business source comparison: original request plus consequential decisions/corrections; candidate technical hints labelled.
- Apply the Workflow-to-App parity table in the App assurance contract: omitted-target cardinality, supported scoped matching, variant semantics, inline portability, semantic/VERBATIM wording, per-operation control evidence and deterministic dependency gates. Probe consequential boundary counterexamples.
- D1–D10 findings, scores or nulls, applicable/excluded criteria with reasons and quotations. No functional-user technical questionnaire.
- Every hard gate: actual finding/evidence, owner and next action. Failed/pending gate means hold regardless of percentage.
- Defect ledger: stable ID, dimension, Critical/Major/Minor, introduced version, open/closed, closure version and verification evidence, owner/action.
- Prior-review fingerprint and before/after scores preserved; no disappearing/downgraded prior findings or copied approval.
- App actions/views: inventory effects; native UI bindings versus mutations. Build gaps are named and blocked, not verified.
- Stage coverage: initial view, detail/expansion, navigation, query, callback and optional communications; mark each applicable or justified inapplicable. Trace cross-panel context/refresh and safe unsupported-stage behavior.
- Budgets: instruction requires justified numeric limits; build presents them per path/panel, per-node reasons, serial/parallel loading and exhaustion policy.
- Tests: concrete AT assertions mapped to exact REQs; separate authoring, static/native-validation, ATLAS runtime and visual/accessibility denominators. Missing backend capability remains blocked.
- Keep shared CTRL rules and forward/reverse assertion mappings consistent. Source testimony comes from request/decision/reference evidence; generated experience/instruction/prior assessments cannot substitute. Score actual role-bound instruction/design, not its business-review checklist.
- Execution scope: explicit discovery/local/remote/data/replay/live/mutation/send/publication limits and chronology of actual grants.
- Disposition: score band plus separate gate result. Pass is not approval. Return the existing review marker, then obtain exact-version approval at the owning stage.

For requested blind calibration, retain two independently prepared assessments, disagreements, evidence-based adjudication and actual effort if measured. Do not show first scores to the second reviewer or describe same-author self-review as independent.
