# HCM AI Agent authoring

Turn a functional HCM request into reviewed requirements, a complete instruction for Oracle's aistudio skill, and traceable acceptance tests.

This community-preview framework runs through one Codex conversation. Business users describe the outcome; the coordinator clarifies consequential choices, presents all business rules for confirmation, and obtains exact-version instruction approval. The separately installed aistudio skill owns technical discovery and detailed build planning. Artifact creation and connected operations require their own reviewed scope.

Supported authoring paths are Workflow, Agentic App and the Fusion Claw outcome profile. Native implementation/runtime support depends on the installed Oracle tooling and target environment. Oracle ATLAS remains the primary built-workflow/application test layer. Offline component tests, semantic authoring review and native runtime tests are distinct evidence.

Start with [the administrator/user manual](docs/configuration-user-manual.md), [architecture](docs/architecture.md), [agent instructions](AGENTS.md) and [readiness boundaries](docs/production-readiness.md). Framework scope is Fusion HCM AI Agent authoring; Procurement, Finance and Supply Chain remain excluded by the baseline scope policy. Designer-only controls require protected deployment configuration and do not make GitHub source unmodifiable.

Business flow: request → optional FSCR setup checkpoint → clarification → final business-rule confirmation → instruction review/approval → authorized aistudio discovery and build plan → separate build review → authorized artifacts and ATLAS tests.

## External packages

**FSCR means Fusion-Setup-Configuration-Registry**, the separately delivered [Oracle repository](https://github.com/oracle/Fusion-Setup-Configuration-Registry). It supplies customer-specific setup guidance and authorized setup checks during the optional intake checkpoint. The separately delivered [Oracle fusion-ai-studio package](https://github.com/oracle/fusion-ai-studio) supplies the aistudio skill and bundled CLI for authorized technical discovery, build planning, implementation and native testing after instruction completion.

Neither Oracle package is included in this framework. Their licenses, release requirements and setup procedures remain their own. No Oracle CLI, skill implementation, binaries, downloaded manuals or seeded exports are redistributed here. See [third-party notices](THIRD_PARTY_NOTICES.md).

## Prerequisites

| Mode | What is needed |
| --- | --- |
| Business intake and instruction review | A Codex session opened on this framework, an authorized model/account, and a business owner who can confirm HCM rules. FSCR use is optional. |
| Offline regression checks | Python and an isolated virtual environment with [pinned test dependencies](requirements-dev.txt). Framework checks passed on Python 3.12.14 and 3.14.5; that does not certify external package compatibility. Docker and Fusion access are not needed. |
| Connected customer-setup checks | Separately installed FSCR, its supported Python/dependencies, authorized Fusion release/setup/access, completed package OAuth configuration and a user-selected scoped setup check. |
| Studio discovery, builds and ATLAS | Separately installed fusion-ai-studio, runtimes supported by that installed package (including Node where its CLI requires it), a configured authorized Fusion environment, and stage-specific approval. |

For connected deployments, **both packages are assumed available and preconfigured with OAuth** by an administrator. This is a prerequisite to verify, not a claim that a clone includes credentials or that authentication proves business-data access. Follow the installed packages' current onboarding, authentication and release requirements. The [FSCR README](https://github.com/oracle/Fusion-Setup-Configuration-Registry/blob/main/README.md) describes its release, environment and operation-specific prerequisites; do not grant every listed role merely for offline authoring.

## Package locations

Use three sibling directories beneath an administrator-chosen parent:

```text
workspace/
  hcm-agent-authoring/                    # this framework; writable private project state
  Fusion-Setup-Configuration-Registry/    # external FSCR package; read-only during use
  fusion-ai-studio/                       # external Studio package; read-only during use
```

From the hcm-agent-authoring root the package references are **../Fusion-Setup-Configuration-Registry** and **../fusion-ai-studio**. They are directories beside this repository, never children of it. Do not rename existing installations blindly: a differently named/location package must be selected through the private connection registry, while relative documentation links assume the layout above. Runtime/dependency installations, generated artifacts and credential stores must not be written into either Oracle checkout. See [setup steps](docs/getting-started.md) and [package configuration](integrations/configuration.md).

## Getting started

1. **Administrator:** obtain the framework and the separate packages needed for the chosen mode. Arrange the sibling layout above; use [the installation guide](docs/getting-started.md) for clone examples, configuration paths and acceptance checks.
2. **Administrator:** configure supported runtimes, private connection settings and package OAuth through the owning package's supported process. Protect local files and designer authority. Verify local invocation separately from connected access. No setup credentials are supplied here.
3. **Business user:** open hcm-agent-authoring in Codex and ask, for example: "Help me prepare an instruction for an HCM workflow that lists my career development tasks." Keep the same conversation; the coordinator offers the optional FSCR checkpoint and asks focused business questions.
4. Confirm the consolidated business rules, then separately review and approve the versioned requirements/instruction. The instruction completion marker does not authorize building or data access. aistudio prepares its detailed build plan for review before artifacts are created.

Returning users can ask: "Resume my HCM AI Agent authoring use case and summarize the last approved stage and remaining decisions." Select the customer/use-case workspace explicitly; do not rely on another conversation's history.

## Repository guide and help

| Area | Purpose |
| --- | --- |
| authoring/, router/, core/ | Guided stages, shared evidence/gates and supported local controls |
| templates/, schemas/, knowledge/ | Reusable business contracts, document formats and HCM guidance |
| integrations/ | Solution-owned adapters and external package handoff contracts |
| evals/, tests/ | Authoring evaluations, synthetic fixtures and offline regressions |
| project/_template/ | Starter for private customer/use-case workspaces; actual projects are excluded from release |
| docs/ | [Installation](docs/getting-started.md), [user manual](docs/configuration-user-manual.md), [architecture](docs/architecture.md) and [readiness limits](docs/production-readiness.md) |

Use [contribution guidance](CONTRIBUTING.md), [support boundaries](SUPPORT.md) and [security reporting](SECURITY.md). No private security-reporting channel is claimed enabled until the maintainer configures and announces it. Build behavior and supported native operations depend on the separately installed Oracle release. Oracle ATLAS remains primary for workflow/application runtime testing; offline authoring scores are separate evidence.

Use synthetic data in community examples and issues. Never post employee records, customer configuration, OAuth properties, logs containing private data or credentials. Follow [security reporting](SECURITY.md), [contribution guidance](CONTRIBUTING.md) and [support boundaries](SUPPORT.md).

Framework-owned material is released under [MIT](LICENSE); retained third-party notices apply to their respective material. This is an independent community project, not an Oracle product or endorsement. The preview is not a production-readiness, security, compliance or certification claim.

Full regression validation requires [pinned development dependencies](requirements-dev.txt) in a fresh virtual environment. These are test-only dependencies, installed separately; no dependency wheels or installed packages are included in the source release.
