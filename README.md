# HCM AI Agent authoring

![HCM AI Agent authoring banner: an original AI author writing by lamplight.](docs/images/hcm-ai-agent-authoring-banner-v1.png)

Turn a functional HCM request into reviewed requirements, a complete instruction for Oracle's aistudio skill, and traceable acceptance tests.

**Start here:** [Five-minute business walkthrough](docs/five-minute-example.md) · [Measured validation evidence](docs/validation-evidence.md) · [Runtime/package matrix](docs/compatibility.md).

## Contents

[Versions and downloads](#versions-and-downloads) · [Purpose](#purpose) · [Scope and outputs](#scope-and-outputs) · [Getting Started](#getting-started) · [Prerequisites](#prerequisites) · [Package locations](#package-locations) · [Configuration](#configuration) · [How to use](#how-to-use) · [Best practices](#best-practices) · [Testing](#testing-and-quality) · [Security](#security-and-contributing)

## Purpose

See [Versions and downloads](#versions-and-downloads) for the planned framework package and installation choices.

This enterprise grade framework runs through one Codex conversation. Business users describe the outcome; the coordinator clarifies consequential choices, presents all business rules for confirmation, and obtains exact-version instruction approval. The separately installed aistudio skill owns technical discovery and detailed build planning. Artifact creation and connected operations require their own reviewed scope.

## Scope and outputs

Supported authoring paths are Workflow, Agentic App and the Fusion Claw outcome profile. Native implementation/runtime support depends on the installed Oracle tooling and target environment. Oracle ATLAS remains the primary built-workflow/application test layer. Offline component tests, semantic authoring review and native runtime tests are distinct evidence.

Each use case produces versioned business requirements, a self-contained instruction for aistudio, mapped acceptance tests and an approval record. A generated instruction is not permission to build, access employee records or publish.

Start with [the administrator/user manual](docs/configuration-user-manual.md), [architecture](docs/architecture.md), [agent instructions](AGENTS.md) and [readiness boundaries](docs/production-readiness.md). Framework scope is Fusion HCM AI Agent authoring; Procurement, Finance and Supply Chain remain excluded by the baseline scope policy. Designer-only controls require protected deployment configuration and do not make GitHub source unmodifiable.

Business flow: request → optional FSCR setup checkpoint → clarification → final business-rule confirmation → instruction review/approval → authorized aistudio discovery and build plan → separate build review → authorized artifacts and ATLAS tests.

## High-level architecture

![Logical architecture: one Codex coordinator, business approval gates, external Oracle builder, native ATLAS testing and shared controls.](docs/images/hcm-ai-agent-authoring-architecture-v1.png)

[Open the full-size diagram](docs/images/hcm-ai-agent-authoring-architecture-v1.png) · [Component and trust-boundary guide](docs/architecture-diagram.md). The image describes logical responsibilities, not a deployment certification or proof of native access. Oracle ATLAS remains primary, and optional FSCR checks stop at instruction completion.

## Versions and downloads

The current released version is **1.0.0**, published on 15 December 2026 at [tag v1.0.0](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/tag/v1.0.0), commit 5356814b1aa1ca49894f2c1dfec0f4edbd914301. Repository access is required. Download the [framework ZIP](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/hcm-ai-agent-authoring-v1.0.0.zip), [SHA256SUMS](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/SHA256SUMS), [bundle manifest](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/BUNDLE_MANIFEST.json) and [preparation notes](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/RELEASE_NOTES.md). All four uploaded asset digests were verified. The approved assets retain their preparation-time status; the release page records subsequent owner authorization. Main may contain later documentation updates; the tag and release assets stay unchanged.

The [release guide](docs/releases.md) covers the versioned framework ZIP, SHA256SUMS, bundle manifest, installation and rollback. These are prepared from exact validated files; Oracle packages and private customer data remain excluded. The framework is a complete project with executable controls, not an installable single-file skill. Case-specific aistudio instructions remain exportable through their existing approval gate.

## External packages

**FSCR means Fusion-Setup-Configuration-Registry**, the separately delivered [Oracle repository](https://github.com/oracle/Fusion-Setup-Configuration-Registry). It supplies customer-specific setup guidance and authorized setup checks during the optional intake checkpoint. The separately delivered [Oracle fusion-ai-studio package](https://github.com/oracle/fusion-ai-studio) supplies the aistudio skill and bundled CLI for authorized technical discovery, build planning, implementation and native testing after instruction completion.

Neither Oracle package is included in this framework. Their licenses, release requirements and setup procedures remain their own. No Oracle CLI, skill implementation, binaries, downloaded manuals or seeded exports are redistributed here. See [third-party notices](THIRD_PARTY_NOTICES.md).

## Prerequisites

See [Getting Started](#getting-started) for business-user conversation examples and [the installation guide](docs/getting-started.md) for administrator setup.

| Mode | What is needed |
| --- | --- |
| Business intake and instruction review | A Codex session opened on this framework, an authorized model/account, and a business owner who can confirm HCM rules. FSCR use is optional. |
| Offline regression checks | Python and an isolated virtual environment with [pinned test dependencies](requirements-dev.txt). Prior source snapshots passed on Python 3.12.14/3.14.5 locally and 3.12.10/3.14.10 in hosted CI; see [exact version/evidence scope](docs/compatibility.md). External package compatibility remains separate. Docker and Fusion access are not needed. |
| Connected customer-setup checks | Separately installed FSCR, its supported Python/dependencies, authorized Fusion release/setup/access, completed package OAuth configuration and a user-selected scoped setup check. |
| Studio discovery, builds and ATLAS | Separately installed fusion-ai-studio, runtimes supported by that installed package (including Node where its CLI requires it), a configured authorized Fusion environment, and stage-specific approval. |

For connected deployments, **both packages are assumed available and preconfigured with OAuth** by an administrator. This is a prerequisite to verify, not a claim that a clone includes credentials or that authentication proves business-data access. Follow the installed packages' current onboarding, authentication and release requirements. The [FSCR README](https://github.com/oracle/Fusion-Setup-Configuration-Registry/blob/main/README.md) describes its release, environment and operation-specific prerequisites; do not grant every listed role merely for offline authoring.

## Package locations

Use three sibling directories beneath an administrator-chosen parent:

```text
workspace/
  hcm-ai-agent-authoring/                 # this framework; writable private project state
  Fusion-Setup-Configuration-Registry/    # external FSCR package; read-only during use
  fusion-ai-studio/                       # external Studio package; read-only during use
```

From the hcm-ai-agent-authoring root the package references are **../Fusion-Setup-Configuration-Registry** and **../fusion-ai-studio**. They are directories beside this repository, never children of it. The clone's default directory matches the GitHub repository name. Existing installations named hcm-agent-authoring remain valid; do not rename them blindly or change absolute registry paths without migration. Runtime/dependency installations, generated artifacts and credential stores must not be written into either Oracle checkout. See [setup steps](docs/getting-started.md), [version observations](docs/compatibility.md) and [package configuration](integrations/configuration.md).

## Configuration

Configure the two Oracle packages' **non-secret environment properties inside this framework's integrations/ folder**, outside the external Oracle checkouts:

| Package | Private properties file | Sanitized starter |
| --- | --- | --- |
| FSCR | integrations/fscr/fusionEnv.properties | [fusionEnv.properties.example](integrations/fscr/fusionEnv.properties.example) |
| AI Studio | integrations/aistudio/env.properties | [env.properties.example](integrations/aistudio/env.properties.example) |

Set packages.fscr.properties and packages.aistudio.properties in private project/local-setup/package-config.json to the actual absolute paths above; see [the structural example](integrations/package-config.example.json). The launchers use the selected paths; merely creating a file does not activate it. FSCR receives its selected properties through the supported argument, and the managed Studio launcher prepares the required build-root copy. Existing installations using core/auth/ can retain that selection until an administrator explicitly migrates it. Use one selected master per package, not independently edited duplicates.

Actual properties files are ignored and excluded from releases; only sanitized .example files ship. Keep passwords, client secrets and tokens in the packages' approved private credential stores, never in these files, Git or chat. Follow [the configuration manual](docs/configuration-user-manual.md#3-configure-private-local-settings) for setup and recovery.

## How to use

### First use

1. **Administrator:** obtain the framework and the separate packages needed for the chosen mode. Arrange the sibling layout above; use [the installation guide](docs/getting-started.md) for clone examples, configuration paths and acceptance checks.
2. **Administrator:** configure supported runtimes, private connection settings and package OAuth through the owning package's supported process. Protect local files and designer authority. Verify local invocation separately from connected access. No setup credentials are supplied here.
3. **Business user:** open hcm-ai-agent-authoring in Codex and ask, for example: "Help me prepare an instruction for an HCM workflow that lists my directs upcoming leave plans in next 30 days" Keep the same conversation; the coordinator offers the optional FSCR checkpoint and asks focused business questions.
4. Confirm the consolidated business rules, then separately review and approve the versioned requirements/instruction. The instruction completion marker does not authorize building or data access. aistudio prepares its detailed build plan for review before artifacts are created.

### Resume a use case

Returning users can ask: "Resume my HCM AI Agent authoring use case and summarize the last approved stage and remaining decisions." Select the customer/use-case workspace explicitly; do not rely on another conversation's history.

## Getting Started

**Begin with the HCM business outcome you want to support.** Open this framework in Codex and describe the users, their work and what a successful result should look like. You do not need to choose a technical artifact or write an API specification. The coordinator helps identify the appropriate authoring path and clarifies consequential business choices in the same conversation.

### First-time users

Try requests such as:

- "Explain what HCM AI Agent authoring can help me prepare and which decisions I need to make."
- "I want managers to see their team's upcoming absences. Help me define the behavior and success criteria."
- "What business information is missing before we can draft an instruction for my HCM agent?"
- "Before finalizing the requirement, can we check which absence types are configured in our Fusion environment?"
- "Help our administrator review the connection setup for the separate FSCR and AI Studio packages."

Setup checks are optional and require the selected supported route and authorized access. A setup question does not authorize changes, employee-data access or building.

### Returning users

Name the saved customer/use-case workspace and ask, for example:

- "For my selected use case, show the confirmed rules, latest approval and unresolved decisions."
- "Which step can we take next, and what is currently blocked?"
- "Continue drafting the instruction for our manager feedback App from the recorded decisions."
- "The business wants to change the record scope. Show which requirements, instruction sections and tests need another review."
- "Present the full business-rule summary so I can confirm it before we finalize the instruction."

Saved project records preserve continuity. Resuming a conversation does not renew stale approvals or resume a paused use case automatically. See [the user manual](docs/configuration-user-manual.md) for the complete process.

## Best practices

- State the audience, record scope, allowed actions and successful outcome in business language. Clarify consequential ambiguity instead of guessing policy.
- Keep sources, decisions, proposals and verified results distinct. Review all business rules before approving an exact instruction version.
- Preserve separate instruction, design/build, data/send, testing and publication approvals. Leave technical discovery to aistudio after instruction completion.
- Use synthetic examples and isolated customer workspaces. Keep Oracle checkouts read-only and secrets out of prompts, issues and source control.
- Test alternate wording, ambiguity, incomplete results and failure/recovery paths. A fluent answer or document score does not prove native runtime behavior.

These headings and concise sections apply the clarity principles in [OpenAI's prompt-engineering guidance](https://developers.openai.com/api/docs/guides/prompt-engineering). They are project documentation choices, not an OpenAI-mandated README template or endorsement.

## Testing and quality

Run the documented [offline checks](docs/getting-started.md#5-validate-in-separate-stages) with pinned test dependencies. Keep authoring evaluations separate from Oracle ATLAS workflow/application tests and record blocked or unrun checks honestly. Passing offline tests does not establish production certification or live Oracle permissions.

The [Offline assurance workflow](.github/workflows/offline.yml) audits selected sources, prepares a fresh candidate and checks the full denominator with zero skips/errors on Windows/Python 3.12 and 3.14. It uses no Oracle credentials, Docker, employee data or model calls. Check the [actual Actions runs](https://github.com/Rupesh/hcm-ai-agent-authoring/actions/workflows/offline.yml); a workflow definition alone is not a passing CI result. [Evidence and remaining acceptance](docs/validation-evidence.md) distinguish measured results from pending native tests. For released installs pin v1.0.0; for later development source pin its reviewed full commit SHA; see [release discipline](docs/repository-governance.md#version-pinning-and-release-discipline).

## Repository guide and help

After successful exact-candidate validation, CI also prepares the local checksummed distribution and records its fingerprints. It creates no tag or release and uploads no release asset. [Bundle preparation](docs/releases.md#prepare-a-distribution-without-publishing) runs without Docker or GitHub Actions.

| Area | Purpose |
| --- | --- |
| authoring/, router/, core/ | Guided stages, shared evidence/gates and supported local controls |
| templates/, schemas/, knowledge/ | Reusable business contracts, document formats and HCM guidance |
| integrations/ | Solution-owned adapters and external package handoff contracts |
| evals/, tests/ | Authoring evaluations, synthetic fixtures and offline regressions |
| project/_template/ | Starter for private customer/use-case workspaces; actual projects are excluded from release |
| docs/ | [Installation](docs/getting-started.md), [user manual](docs/configuration-user-manual.md), [architecture](docs/architecture.md) and [readiness limits](docs/production-readiness.md) |

### References and optional tooling

These references have different roles; they are not a list of required installations. **Oracle ATLAS remains the primary test layer for built workflows and agentic applications.** Authoring evaluations provide separate evidence and do not replace ATLAS or human approval.

| Reference | Relevance to this framework | Adoption status and details |
| --- | --- | --- |
| [Socratic Thinking v1.0.1](https://github.com/Rupesh/socratic-thinking/releases/tag/v1.0.1) | Reference for versioned distributions, checksums, clear installation and release-specific evidence. | Release conventions reviewed and adapted through framework-owned tooling; no coaching skill, source or single-file framework distribution is installed. See [the comparison](docs/release-consistency.md). |
| [Matt Pocock skills](https://github.com/mattpocock/skills) | Selected interviewing/documentation practices informed focused clarification, shared language and durable decisions. | Adapted practices, not unchanged skill invocation or a required upstream plugin. See [the adaptation record](references/authoring-practices.md) and retained [MIT notice](references/licenses/mattpocock-skills-MIT.txt). |
| [Spec Kit](https://github.com/github/spec-kit) | An optional entry point brings specification drafts into the existing HCM authoring process. | A framework-owned intake extension is supplied; Specify CLI is obtained separately and registration is verified per installation. See [the integration](integrations/spec-kit/README.md). It does not replace this framework's approvals or aistudio handoff. |
| [Harbor](https://github.com/harbor-framework/harbor) | Isolated authoring trials and trusted verification informed an optional evaluation proof of concept. | Current scope is local verifier smoke only; Harbor itself is not installed and isolated model/container/remote trials have not run. No Docker dependency is introduced. See [the proof-of-concept boundary](evals/harbor/README.md). |
| [Langfuse](https://github.com/langfuse/langfuse) | Dataset, experiment and evaluation concepts informed the portable evaluation approach. | Not adopted or deployed; no SDK instrumentation, hosted service, prompt/customer-data export or telemetry is enabled. Framework-owned [portable checks](evals/portable/README.md) are not a Langfuse implementation. See [the decision](docs/langfuse-enhancement-reference.md). |
| Other QA references and practices | Selected ideas informed requirement-linked cases, deliberate semantic defects, blind review and evidence-backed quality gates. | Used selectively in framework-owned controls and documented [evaluation practices](evals/README.md); no blanket adoption of another QA package or test backend is claimed. |

See [third-party notices](THIRD_PARTY_NOTICES.md) for attribution, licenses and distribution boundaries. These references do not imply upstream endorsement, native runtime validation or permission to export enterprise data.

## Security and contributing

Use [contribution guidance](CONTRIBUTING.md), [support boundaries](SUPPORT.md) and [security reporting](SECURITY.md). While this repository is private, existing authorized collaborators may report sanitized security findings through its private Issues. This is not GitHub's built-in private vulnerability-reporting feature and does not grant repository access. Branch-protection enforcement is currently blocked by the repository's GitHub account eligibility; see [repository governance](docs/repository-governance.md). Build behavior and supported native operations depend on the separately installed Oracle release.

Use synthetic data in shared examples and issues. Never post employee records, customer configuration, OAuth properties, logs containing private data or credentials. Follow [security reporting](SECURITY.md), [contribution guidance](CONTRIBUTING.md) and [support boundaries](SUPPORT.md).

## License and status

Framework-owned material is released under [MIT](LICENSE); retained third-party notices apply to their respective material. This is an independent enterprise grade HCM AI Agent authoring framework, not an Oracle product or endorsement. Enterprise grade describes the engineering standard and controls; production deployment, security and compliance acceptance must be evidenced for the target installation. Repository visibility remains private. Version 1.0.0 is released for authorized collaborators; public visibility and future releases require separate authorization.

Full regression validation requires [pinned development dependencies](requirements-dev.txt) in a fresh virtual environment. These are test-only dependencies, installed separately; no dependency wheels or installed packages are included in the source release.
