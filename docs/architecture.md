# Architecture

![High-level logical architecture](images/hcm-ai-agent-authoring-architecture-v1.png)

See [the full-size image](images/hcm-ai-agent-authoring-architecture-v1.png) and [component/boundary guide](architecture-diagram.md). The banner is a decorative authoring metaphor; this diagram maps responsibilities and gates. Both images are included only through explicit pinned image review entries in the release inventory.

HCM AI Agent authoring uses one business-facing Codex coordinator. A separately requested independent development review is assurance work, not a multi-agent product runtime.

| Component | Responsibility |
| --- | --- |
| router/ | Choose intake, clarification, review and approved handoff stages |
| authoring/ | Business interpretation, confirmation, instruction completeness and rubrics |
| core/ | Offline state/evidence/version checks, approval/export boundaries and managed failure controls |
| schemas/ and templates/ | Portable contracts and reusable business review/instruction formats |
| knowledge/ | Original HCM guidance and glossary |
| integrations/ | Solution-owned adapters to separately installed read-only packages |
| evals/ and tests/ | Authoring/component assurance; no replacement for Oracle ATLAS |
| project/ | Private generated customer work; only generic starters are distributed |

FSCR supports optional pre-handoff customer-setup clarification. aistudio owns workflow/application capability discovery and implementation after INSTRUCTION_COMPLETE. ATLAS remains primary for built artifact tests. Neither Oracle package is vendored. Fusion Claw is an outcome-enabled application authoring profile, not a separate custom execution engine.

Human business-rule confirmation, instruction approval, build approval and effect authorization remain distinct. Hashes and declared evidence do not establish semantic truth or authenticated identity. Deployment protection, native record-level access, support/scale targets and release approval remain customer-specific requirements.
