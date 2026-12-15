# Getting started with HCM AI Agent authoring

This guide separates administrator installation from business-user authoring. The current repository is an HCM AI Agent authoring preview targeting enterprise-grade engineering; it supplies no Fusion tenant, Oracle package, model subscription or credentials. Docker is not required.

## 1. Select your mode

For business clarification, rule confirmation and instruction drafting, start with this framework in Codex. The optional FSCR checkpoint may be declined. Connected setup checks require FSCR; technical discovery/builds require aistudio. Administrators verify package availability, supported runtimes and OAuth before those connected operations. Availability grants no permission to make a call.

## 2. Arrange separate sibling checkouts

For an approved versioned ZIP, first [verify checksums and extract the complete framework](releases.md#verify-and-install). The archive supplies hcm-ai-agent-authoring/; obtain only the two external Oracle siblings separately. The [v1.0.0 ZIP](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/hcm-ai-agent-authoring-v1.0.0.zip) and its [checksums](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/SHA256SUMS) are published for authorized collaborators. Existing private installations must follow [upgrade and rollback](releases.md#upgrade-and-rollback), preserving their selected paths and evidence.

From a new, administrator-chosen parent directory, obtain the authorized sources separately. The following are installation examples, not commands for modifying an existing reference checkout:

```text
git clone https://github.com/Rupesh/hcm-ai-agent-authoring.git
git clone https://github.com/oracle/Fusion-Setup-Configuration-Registry.git Fusion-Setup-Configuration-Registry
git clone https://github.com/oracle/fusion-ai-studio.git fusion-ai-studio
```

The framework repository currently requires authorized private GitHub access. Select the external package branch/release compatible with your target using its own documentation; cloning the default branch alone does not establish compatibility. Record actual package versions/commits. Do not run these clone commands over existing folders or copy packages into this framework.

```text
parent/
  hcm-ai-agent-authoring/
  Fusion-Setup-Configuration-Registry/
  fusion-ai-studio/
```

Open hcm-ai-agent-authoring in Codex. This is the default clone-directory name. Existing installations named hcm-agent-authoring need no rename; use their actual root and retain configured paths. Relative to either root, FSCR (Fusion-Setup-Configuration-Registry) is ../Fusion-Setup-Configuration-Registry and Studio is ../fusion-ai-studio. Both package repositories are read-only during framework use: reading and declared tool invocation are permitted; generated files, dependencies, caches and Git changes are not. Administrators separately manage upstream installation/upgrades outside authoring operations. See [the version/evidence matrix](compatibility.md).

## 3. Check prerequisites against installed versions

| Item | Check |
| --- | --- |
| Code assistant | Codex/model access is authorized; the assistant can read this framework's AGENTS.md/SOUL.md and, for Studio work, locate the external aistudio skill. No global replacement CLI is required. |
| Framework Python | Earlier source snapshots were verified locally on 3.12.14/3.14.5 and in hosted CI on 3.12.10/3.14.10 with requirements-dev.txt; see [exact evidence scope](compatibility.md). Other targets require their own checks. |
| FSCR prerequisites | Consult the installed [FSCR README](https://github.com/oracle/Fusion-Setup-Configuration-Registry/blob/main/README.md), onboarding and OAuth workflow for Python, Fusion release/maintenance, environment setup and access for the selected operation. These are not blanket prerequisites for offline intake. |
| Studio prerequisites | Consult the installed [Oracle package](https://github.com/oracle/fusion-ai-studio), its .agents/skills/aistudio/SKILL.md and operation references for Node/dependencies, authentication and supported workspace/CLI contracts. Do not guess commands or install dependencies inside the read-only checkout. |
| Access and storage | Use authorized identities and operation-specific privileges; protect local workspaces/masters and keep credential stores in their native private storage outside repositories. |

Product references checked 15 December 2026: the public FSCR README, Getting Started, Software Requirements and Prerequisites sections, and the fusion-ai-studio repository. Exact external requirements may change; use the installed release contract. This framework does not enable Fusion profiles, grant roles or perform OAuth merely by being cloned.

## 4. Configure private paths and authentication

An administrator creates project/local-setup/package-config.json from [the structural registry example](../integrations/package-config.example.json), replacing placeholders with actual absolute paths. This is private installation state, not a distributable default. Follow [the configuration contract](../integrations/configuration.md) and [manual sections 2–5](configuration-user-manual.md#2-install-framework-and-external-packages-separately).

| Location relative to framework root | Owner/purpose |
| --- | --- |
| project/local-setup/package-config.json | Selected absolute Oracle roots, runtimes, launchers and default writable Studio workspace |
| integrations/fscr/fusionEnv.properties | Private, ignored non-secret FSCR master settings; start from its .example file |
| integrations/aistudio/env.properties | Private, ignored non-secret Studio master settings; start from its .example file |
| project/customer-context/use-case/ | Private requirements, decisions, reviews, evidence and generated studio/ artifacts |
| External native credential stores | Package-owned secrets/tokens; never copied into these directories or Git |

Use integrations/fscr/run.py as the solution-owned FSCR adapter when configuring a new installation. Invoke the managed integrations/aistudio/run.py launcher for Studio so the central master is prepared in the selected writable build root. Follow the owning package's supported OAuth onboarding using the correct environment/identity and the framework's declared execution scope. Do not place client secrets, tokens, passwords or authorization codes in the registry, properties examples, prompts or issues. Assumed OAuth configuration is not evidence of authentication or record access.

Both registry properties values must point to the chosen actual absolute integration-local file paths. Existing installations can keep their configured core/auth/ paths until an administrator deliberately migrates them using the manual. Merely copying a starter to integrations/ does not switch a configured installation; actual files and credentials never ship.

## 5. Validate in separate stages

Start with local, non-connected help:

```text
python core/readiness.py --help
python integrations/fscr/run.py --help
python integrations/aistudio/run.py --help
```

Use the selected absolute Python executable if python resolves elsewhere. Helper help succeeds without a live tenant; it does not validate the external package's dependencies/OAuth. Next ask the coordinator to validate configured package invocation using supported local help in a disposable configuration workspace. Connected authentication/identity/metadata checks require their own declared scope; employee-data access, writes, emails and publication are separate. Preserve failures and follow the owning package recovery process.

For the full offline regression suite, create a fresh environment outside a sealed candidate:

```text
python -m venv ../hcm-authoring-test-env
```

On Windows:

```text
../hcm-authoring-test-env/Scripts/python.exe -m pip install --no-cache-dir -r requirements-dev.txt
../hcm-authoring-test-env/Scripts/python.exe -B -m unittest discover -s tests
```

On other systems use ../hcm-authoring-test-env/bin/python. Use an approved package index; do not install packages in either Oracle checkout. Zero skips/errors are required for a complete suite result. For fingerprinted isolated candidate evidence use [the validation procedure](configuration-user-manual.md#candidate-and-installation-validation); ordinary unittest output alone does not bind a release snapshot. Non-Windows protected designer administration remains a deployment gap described in the manual.

## 6. Start or resume business authoring

In the same Codex conversation, describe the HCM audience, scope, intended behavior and success criteria. Choose skip, guidance-only or scoped checks at the optional FSCR checkpoint. The coordinator records decisions and presents all business rules for final confirmation before finalizing an instruction. Exact-version instruction approval is separate from business-rule confirmation.

After INSTRUCTION_COMPLETE, aistudio owns authorized technical discovery and the detailed prompt/design. Review BUILD_PLAN_READY_FOR_REVIEW before artifact creation. Oracle ATLAS remains primary for built workflow/application tests. Users do not need another terminal/session or to paste prompts between tools. Use [the project starter](../project/_template/README.md) for private workspaces and [the manual](configuration-user-manual.md) for recovery and approval boundaries.

## Troubleshooting and updates

Missing package/path: verify the sibling layout and private registry; never silently fall back to a package-default identity. Missing runtime/dependency: repair the selected path outside the Oracle roots, preserve rollback evidence and repeat local help. Failed/uncertain operation: preserve the ledger; reconcile before retry, without weakening locks. Changed upstream package: record the new version and revalidate the affected interface; existing authentication/build evidence does not transfer automatically. Keep private data out of [support requests](../SUPPORT.md).
