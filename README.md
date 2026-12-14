# HCM AI Agent authoring

Turn a functional HCM request into reviewed requirements, a complete instruction for Oracle's aistudio skill, and traceable acceptance tests.

This community-preview framework runs through one Codex conversation. Business users describe the outcome; the coordinator clarifies consequential choices, presents all business rules for confirmation, and obtains exact-version instruction approval. The separately installed aistudio skill owns technical discovery and detailed build planning. Artifact creation and connected operations require their own reviewed scope.

Supported authoring paths are Workflow, Agentic App and the Fusion Claw outcome profile. Native implementation/runtime support depends on the installed Oracle tooling and target environment. Oracle ATLAS remains the primary built-workflow/application test layer. Offline component tests, semantic authoring review and native runtime tests are distinct evidence.

Start with [the administrator/user manual](docs/configuration-user-manual.md), [architecture](docs/architecture.md), [agent instructions](AGENTS.md) and [readiness boundaries](docs/production-readiness.md). Framework scope is Fusion HCM AI Agent authoring; Procurement, Finance and Supply Chain remain excluded by the baseline scope policy. Designer-only controls require protected deployment configuration and do not make GitHub source unmodifiable.

Business flow: request → optional FSCR setup checkpoint → clarification → final business-rule confirmation → instruction review/approval → authorized aistudio discovery and build plan → separate build review → authorized artifacts and ATLAS tests.

## External packages

**FSCR and Oracle fusion-ai-studio are not included.** Obtain them separately through their owners' authorized channels and keep their checkouts read-only. No Oracle CLI, skill package, binaries, downloaded manuals or seeded exports are redistributed here. See [third-party notices](THIRD_PARTY_NOTICES.md). Offline framework checks require neither Docker nor a live Fusion environment. Building requires an authorized code assistant/model account and separately configured Oracle tooling.

Use synthetic data in community examples and issues. Never post employee records, customer configuration, OAuth properties, logs containing private data or credentials. Follow [security reporting](SECURITY.md), [contribution guidance](CONTRIBUTING.md) and [support boundaries](SUPPORT.md).

Framework-owned material is released under [MIT](LICENSE); retained third-party notices apply to their respective material. This is an independent community project, not an Oracle product or endorsement. The preview is not a production-readiness, security, compliance or certification claim.

Full regression validation requires [pinned development dependencies](requirements-dev.txt) in a fresh virtual environment. These are test-only dependencies, installed separately; no dependency wheels or installed packages are included in the source release.
