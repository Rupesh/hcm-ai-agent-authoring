# HCM AI Agent authoring

![HCM AI Agent authoring banner: an original AI author writing by lamplight.](docs/images/hcm-ai-agent-authoring-banner-v1.png)

Turn an HCM business request into reviewed requirements, a complete instruction for Oracle's aistudio skill, and traceable acceptance tests—in one Codex conversation.

Open the extracted project root in a new conversation. The [repository-native defaults](docs/configuration-user-manual.md#repository-native-defaults) require no hook, gateway or trust change. Host-level interception is outside the ZIP.

**Status: authoring preview, v1.3.0.** Enterprise-grade engineering is the design target; target-deployment and native runtime acceptance remain required. This repository is public.

**Start here:** [Five-minute business walkthrough](docs/five-minute-example.md) · [Validation evidence](docs/validation-evidence.md) · [Installation guide](docs/getting-started.md).

**Terms:** **FSCR** = Fusion-Setup-Configuration-Registry, Oracle's setup guidance/checking package. **Agentic App** = an interactive application with views and actions backed by Studio workflows.
**Fusion Claw** = the outcome-enabled application authoring profile, rather than a separate framework runtime.
**ATLAS** = Oracle's Agentic Testing and Lifecycle Automation Suite, the primary test layer for built workflows and agentic applications.

## Contents

[Purpose](#purpose) · [Getting started](#getting-started) · [Scope and outputs](#scope-and-outputs) · [High-level architecture](#high-level-architecture) · [Versions and downloads](#versions-and-downloads) · [External packages](#external-packages) · [Prerequisites](#prerequisites) · [Package locations](#package-locations) · [Configuration](#configuration) · [How to use](#how-to-use) · [Best practices](#best-practices) · [Testing and quality](#testing-and-quality) · [Repository guide and help](#repository-guide-and-help) · [Security and contributing](#security-and-contributing) · [License and status](#license-and-status)

## Purpose

Enable functional HCM users to:

- Define AI workflows and agentic applications in business language.
- Review Fusion configuration through FSCR without navigating the Fusion UI.
- Prepare reviewed build instructions without technical implementation expertise.

## Getting started

**Start with a business outcome.** Open this framework in Codex; you do not need to choose a technical artifact or write an API specification.

First-time users can ask:

- "Help me prepare an instruction for an HCM workflow that lists my direct reports' upcoming leave in the next 30 days."
- "Explain what HCM AI Agent authoring can help me prepare and which decisions I need to make."
- "Before finalizing the requirement, can we check which absence types are configured in Fusion?"

Returning users should name their saved customer/use-case workspace and ask:

- "Show the confirmed rules, latest approval and remaining decisions."
- "Our record scope has changed. Which requirements, instruction sections and tests need review?"
- "Present all business rules for confirmation before finalizing the instruction."

See the [worked example](docs/five-minute-example.md) and [user manual](docs/configuration-user-manual.md). Resuming a conversation does not renew stale approvals or resume paused work automatically.

## Scope and outputs

[Code Assistant + AI Studio CLI](docs/build-route.md) is the default and recommended creation path for Fusion Workflow, AI Apps and Fusion Claw across all releases. The assistant handles planning and operates the bundled CLI from the private Studio workspace.

Authoring paths cover HCM Workflows, Agentic Apps and the Fusion Claw outcome profile. Each use case produces versioned requirements, a self-contained aistudio instruction, mapped acceptance tests and an approval record. Native implementation support must be verified against the installed Oracle tooling.

Business flow: request → optional FSCR setup checkpoint → clarification → final business-rule confirmation → instruction approval → aistudio discovery/build-plan review → authorized build and tests.

Instruction approval, build approval and permission for employee-data access, sends or publication are separate. Procurement, Finance and Supply Chain authoring are excluded by the baseline scope policy; [designer-only controls](authoring/scope-control.md) require protected deployment configuration.

## High-level architecture

![Logical architecture: one Codex coordinator, business approval gates, external Oracle builder, native ATLAS testing and shared controls.](docs/images/hcm-ai-agent-authoring-architecture-v1.png)

[Full-size diagram](docs/images/hcm-ai-agent-authoring-architecture-v1.png) · [Architecture, components and trust boundaries](docs/architecture.md).

## Versions and downloads

The current released version is **1.3.0**. Select v1.3.0 in [GitHub Releases](https://github.com/Rupesh/hcm-ai-agent-authoring/releases) and download the named framework ZIP and SHA256SUMS. Follow the [release guide](docs/releases.md) for verification, installation and rollback. Keep existing workspaces separate.

The framework is a project with executable controls, rather than a single-file skill. Oracle packages and private customer workspaces are excluded.

## External packages

**FSCR means Fusion-Setup-Configuration-Registry**, delivered separately in [Oracle's repository](https://github.com/oracle/Fusion-Setup-Configuration-Registry). It supports optional customer-specific setup guidance/checks during intake. [Oracle fusion-ai-studio](https://github.com/oracle/fusion-ai-studio) provides the aistudio skill and bundled CLI for discovery, build planning, implementation and native testing after instruction completion.

Both package repositories stay read-only during use and are obtained/configured separately under their own licenses. See [third-party notices](THIRD_PARTY_NOTICES.md).

## Prerequisites

| Mode | Requirements |
| --- | --- |
| Intake and instruction review | Codex, an authorized model/account and a business owner who can confirm HCM rules. FSCR is optional. |
| Offline checks | Python and a fresh virtual environment with [pinned test dependencies](requirements-dev.txt). No Docker or Fusion access needed; see [tested versions](docs/compatibility.md). |
| Connected setup checks | External FSCR, its supported runtime/dependencies, configured OAuth and an authorized, user-selected setup check. |
| Studio discovery/build/tests | External fusion-ai-studio, its supported Python/Node runtimes, configured OAuth/Fusion environment and approval for the selected stage. |

For connected deployment, both Oracle packages are assumed available and preconfigured with OAuth by an administrator. Verify operation-specific access; a successful login does not establish record access. Follow the installed packages' onboarding requirements, including [FSCR's prerequisites](https://github.com/oracle/Fusion-Setup-Configuration-Registry/blob/main/README.md).

## Package locations

Use sibling directories beneath an administrator-chosen parent:

```text
workspace/
  hcm-ai-agent-authoring/                 # framework and private project state
  Fusion-Setup-Configuration-Registry/    # external, read-only FSCR
  fusion-ai-studio/                       # external, read-only Studio package
```

References are **../Fusion-Setup-Configuration-Registry** and **../fusion-ai-studio**. Keep dependencies, generated artifacts and credential stores outside both Oracle roots. Existing installations named hcm-agent-authoring remain valid; migrate absolute registry paths deliberately rather than renaming blindly. See [installation](docs/getting-started.md).

## Configuration

Keep the packages' **non-secret environment properties in this framework's integrations/ folder**, outside the Oracle checkouts:

| Package | Private file | Sanitized starter |
| --- | --- | --- |
| FSCR | integrations/fscr/fusionEnv.properties | [fusionEnv.properties.example](integrations/fscr/fusionEnv.properties.example) |
| AI Studio | integrations/aistudio/env.properties | [env.properties.example](integrations/aistudio/env.properties.example) |

Set packages.fscr.properties and packages.aistudio.properties in private project/local-setup/package-config.json to the actual absolute paths; use [the registry example](integrations/package-config.example.json). The launchers use the selected masters. Existing core/auth/ selections can remain until an administrator migrates them; avoid independently edited duplicates.

Actual properties are ignored/excluded from distribution. Passwords, client secrets and tokens belong in approved private credential stores. Follow [configuration and recovery steps](docs/configuration-user-manual.md#3-configure-private-local-settings).

## How to use

1. **Administrator:** follow [installation](docs/getting-started.md), arrange the sibling packages and configure runtimes, private settings and OAuth. Verify local invocation separately from connected access.
2. **Business user:** describe the HCM outcome in the same Codex conversation. Choose whether to use FSCR and answer focused business questions.
3. Confirm the consolidated rules; separately review and approve the exact-version instruction and requirements.
4. Ask aistudio to prepare its detailed prompt/design for review before building. Keep subsequent operations within their approved scope.

## Best practices

- State audience, record scope, allowed actions and success criteria; resolve consequential ambiguity rather than guessing policy.
- Distinguish sources, decisions, proposals and observed results. Preserve exact-version reviews and approval boundaries.
- Use synthetic shared examples, isolated customer workspaces and read-only Oracle checkouts.
- Test alternate wording, ambiguity, incomplete results and recovery. Document scores alone do not prove runtime behavior.

## Testing and quality

**Historical v1.0.0 evidence:** [Offline assurance run](https://github.com/Rupesh/hcm-ai-agent-authoring/actions/runs/49433460811) passed **576 tests on each Windows job**, Python 3.12.10 and 3.14.10, with zero failures, errors or skips. This push-triggered run tested the commit later tagged v1.0.0. [Evidence and limits](docs/validation-evidence.md) identify the exact commit and distinguish offline results from native acceptance.

The [CI workflow](.github/workflows/offline.yml) audits selected sources, prepares a fresh candidate, runs the full suite and prepares a checksummed local distribution. It uses no Oracle credentials, employee data, Docker or model calls and creates no release. [Run these checks locally](docs/getting-started.md#5-validate-in-separate-stages) without GitHub Actions.

ATLAS is the primary built-workflow/application backend. **No sanitized native ATLAS result accompanies this release.** Native acceptance, target security/performance and deployment readiness remain open; see [readiness](docs/production-readiness.md).

## Repository guide and help

| Area | Purpose |
| --- | --- |
| authoring/, router/, core/ | Guided stages, evidence contracts, approval gates and failure controls |
| templates/, schemas/, knowledge/ | Business contracts, formats and HCM guidance |
| integrations/ | External-package adapters and handoff contracts |
| evals/, tests/ | Authoring evaluations, synthetic fixtures and offline regressions |
| project/_template/ | Starter for private customer workspaces; actual projects are excluded |
| docs/ | [User manual](docs/configuration-user-manual.md), [architecture](docs/architecture.md) and [release guide](docs/releases.md) |

### References and optional tooling

| Reference | Adoption status |
| --- | --- |
| [Matt Pocock skills](https://github.com/mattpocock/skills) | Selected interviewing/documentation practices adapted; no required plugin. [Adaptation and attribution](references/authoring-practices.md). |
| [Spec Kit](https://github.com/github/spec-kit) | Optional Spec-Driven Development (Spec Kit) intake and [requirements review](authoring/spec-kit-review.md). The assistant offers a review before confirmation and never invokes Spec Kit automatically. The checkout includes both HCM registrations. No functional-user setup is required. [Integration](integrations/spec-kit/README.md). |
| [Harbor](https://github.com/harbor-framework/harbor) | Local verifier smoke only; Harbor and isolated model trials have not run. [Scope](evals/harbor/README.md). |
| [Langfuse](https://github.com/langfuse/langfuse) | Not adopted/deployed; portable evaluation concepts only, no telemetry or data export. [Decision](docs/langfuse-enhancement-reference.md). |
| Other QA practices | Selective requirement mapping, semantic defects and blind review in [framework-owned evaluations](evals/README.md). |

These support authoring assurance; they do not replace native testing. Release-format references are recorded in [the distribution comparison](docs/release-consistency.md).

## Security and contributing

Read [security reporting](SECURITY.md), [contributing](CONTRIBUTING.md) and [support](SUPPORT.md). Issues and pull requests are public: use them only for non-sensitive framework bugs and questions. Do not disclose vulnerabilities there. GitHub private vulnerability reporting is currently disabled; follow SECURITY.md for the safe contact-request fallback and enablement procedure. Never post employee records, customer configuration or credentials.

The earlier private-account protection restriction is historical; current branch/tag enforcement has not been verified after the visibility change. Release immutability is enabled for future releases; existing v1.0.0 retention remains a maintainer policy. See [verified governance settings and limits](docs/repository-governance.md).

## License and status

Framework-owned material uses [MIT](LICENSE); third-party notices remain applicable. This independent project is not an Oracle product or endorsement. The original v1.0.0 assets remain available for rollback. Future releases, visibility changes and customer production approval require their own decisions.
