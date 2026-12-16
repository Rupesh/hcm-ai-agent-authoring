# Enterprise-grade HCM AI Agent authoring — setup and user manual

This is the portable enterprise deployment and user guide. Consult the exact candidate validation receipt for tested source/runtime scope. Offline validation on a clean local tree does not establish another customer server or live Oracle access.

### Optional requirement review

At the end of discussion the assistant offers a Spec-Driven Development (Spec Kit) review and explains what it could catch in your case. Ask for an example, request the review, or continue without it. Declining carries no penalty. You choose which recommendations to apply. The assistant never invokes Spec Kit automatically. If it is unavailable, you can continue with the standard HCM review.

The two HCM commands arrive with the workspace. Functional users need no installation, registration or command entry. If the review is unavailable, the assistant offers to continue normally. Administrators handle [provisioning and recovery](../integrations/spec-kit/README.md). Coordinators keep the [decision record](../authoring/spec-kit-review.md).

### Switching projects in Codex

Open the cloned repository folder in Codex and start a fresh chat.
The repository's `AGENTS.md` embeds the behavior guide, so initialization
is silent and requires no activation phrase or startup script.

#### Optional shared workspace setup

These optional setup steps require a Git clone. The offline package excludes the Windows synchronization script.

To switch projects conversationally, open the parent folder that contains
your project folders. To make HCM AI Agent authoring the default for new
chats in that workspace, use a checkout named
`hcm-ai-agent-authoring`. Copy the [workspace template](../templates/workspace-AGENTS.md)
to the parent as `AGENTS.md` or merge it without overwriting existing rules.
Keep the project selection line intact so the script recognizes the parent.
Run `powershell.exe -NoProfile -File .\project\sync-soul.ps1` from the checkout
before starting a fresh chat in the parent folder.

#### Optional automatic synchronization on Windows

Cloning the repository does not install a scheduled task. To run
`project/sync-soul.ps1` every minute while signed in,
run the following commands once in PowerShell from the root of a trusted
checkout. The task uses the current user's limited privileges and resolves
the script location from the checkout.

```powershell
$script = (Resolve-Path .\project\sync-soul.ps1).Path
$action = 'powershell.exe -NoProfile -NonInteractive -WindowStyle Hidden -File "' + $script + '"'
schtasks.exe /Create /TN "HCM Authoring Sync SOUL" /SC MINUTE /MO 1 /IT /RL LIMITED /TR $action
```
Edit only the source guide. Run the script with `-Check` to detect drift
or without arguments to refresh immediately. Open a new chat after synchronization.
Reinitialization alone does not refresh an existing chat. Follow [guide freshness](#guide-freshness) when resuming work.
If synchronization fails, check Task Scheduler, file permissions, generated
markers and the 32 KiB size limit. Disable the task before relocating the checkout.
Chats started in sibling repositories
may not load the parent instructions. Changing directories alone does
not guarantee rediscovery. See the [switch tests](../evals/persona-and-scope-scenarios.md#project-switching).

The current status is an **HCM AI Agent authoring preview** with enterprise-grade engineering as its design target. Existing technical identifiers such as release/community-files.json and the private project/local-setup/community-release/ validation path are retained for compatibility with installed tools and historical fingerprints; they are not product branding or production-approval markers. Do not rename an installed evidence directory or regenerate sealed records merely to change terminology. Production use still requires the target installation's acceptance evidence.

Start with [Getting started](getting-started.md) for prerequisites, sibling package placement, initial configuration and local validation commands. **FSCR is Fusion-Setup-Configuration-Registry**, obtained separately from [Oracle](https://github.com/oracle/Fusion-Setup-Configuration-Registry). The companion [fusion-ai-studio](https://github.com/oracle/fusion-ai-studio) is also separate. From this framework's root their normal locations are ../Fusion-Setup-Configuration-Registry and ../fusion-ai-studio. For connected deployments both are assumed installed and preconfigured with OAuth by an administrator; verify that assumption and the selected operation's access before use.

## 1. Choose the operating mode

Business users work in one Codex conversation. They do not need to open a terminal, another editor/session or manually transfer prompts. Administrators arrange runtimes, package access, authentication and protected storage.

Offline authoring uses the framework guidance, templates and local checks. Building requires separately obtained Oracle fusion-ai-studio and an authorized Fusion environment. The FSCR checkpoint is optional: users can skip it, ask for guidance only or request supported setup checks. Missing FSCR access does not prevent intake and offline authoring.

## 2. Install framework and external packages separately

Place the reviewed framework in its own directory. Obtain FSCR from its owner's authorized source, if available, and Oracle fusion-ai-studio separately. Do not copy either package into the framework repository. Their source checkouts remain read-only. Keep generated artifacts/evidence under isolated `project/<customer>/<use-case>/` workspaces, outside both package roots.

Choose Python and Node versions supported by the installed Oracle packages; record actual executable paths and versions. The authoring/runtime utilities use Python's standard library. The full regression suite additionally needs the pinned schema-test dependencies in requirements-dev.txt, installed into a fresh private virtual environment; these packages are not bundled. Target-runtime compatibility must be checked on the selected server; a development-machine test is not sufficient. Docker is not a required dependency.

## 3. Configure private local settings

Use [the location example](../integrations/package-locations.example.json) as a descriptive guide, not a live registry. An administrator copies [the structural registry example](../integrations/package-config.example.json) to private `project/local-setup/package-config.json`, replacing every placeholder with the actual absolute paths and approved non-secret settings required by [the integration contract](../integrations/configuration.md). This sample is not usable until completed.

For new installations, configure non-secret master properties at integrations/fscr/fusionEnv.properties and integrations/aistudio/env.properties inside this framework. Start from the .properties.example files in those folders. Set the private registry's packages.fscr.properties and packages.aistudio.properties to their actual absolute paths; the launchers honor this selection. Existing installations may retain their selected core/auth/ masters until deliberately migrated. Keep passwords, client secrets, tokens, authorization codes, cookies and private credential stores outside all repositories, using each external package's approved storage. Git exclusions do not replace filesystem access controls.

For a deliberate migration, preserve a private rollback copy of the registry/old non-secret settings, create the new selected master from approved settings, update both registry pointers and validate only local invocation first. Do not copy credential stores or independently edit duplicate masters. Studio workspace/master drift still requires reconciliation; changing a path does not authorize authentication, Fusion calls or refresh of paused cases. This documentation change does not migrate any existing installation automatically.

Do not copy local registry/properties/credential files from another installation. Follow the installed packages' declared configuration/authentication workflows. FSCR consumes the selected properties through its supported argument. The managed AI Studio launcher prepares a build-root copy from the central master and stops on conflicting workspace edits; edit the master and reconcile actual drift rather than overwriting it blindly.

The portable solution-owned FSCR adapter is integrations/fscr/run.py. Set packages.fscr.launcher to its absolute path in the private registry; existing installations are not changed automatically. It forwards declared native arguments, disables bytecode before upstream imports and supports optional external dependency directories. Validate mechanics using the fake-package regressions; a real FSCR workflow still needs the installed skill, selected properties and authorized scope.

## 4. Protect scope and identities

Apply [designer-only scope deployment controls](../authoring/scope-control.md). Protected designer enrolment is an administrator responsibility; do not auto-enrol the chat user or use privileged designer credentials for functional users. The baseline supports Fusion HCM AI Agent authoring only. Deployment permissions and actual Fusion record access must be verified separately.

MIT permits modifications to independent copies. Designer-only controls protect a configured deployment; they do not prevent another person from forking and changing the public source.

## 5. Validate setup without a business operation

Use declared help/local validation routes through the selected launchers in a disposable configuration workspace. Record package/runtime versions, resolved paths, exit codes and limitations. This establishes local invocation only. Authentication, identity, metadata discovery and employee/business access are separate checks with their own scope. Do not use a customer workflow or send an email to test installation by default.

Never write output, install dependencies or change Git state in either external package root. Keep actual installation evidence and logs private. Recovery must use the owning package's supported workflow; never print credential-store contents.

## 6. Author a request

Describe the HCM audience, desired outcome and success conditions. The coordinator offers the FSCR choice, clarifies only consequential decisions, records scope/defaults/failures, and drafts requirements/specification/acceptance outcomes.

Before generating/finalizing an instruction, review the complete business-rule list. Confirm its named version or correct it. The coordinator records the real response in a separately pinned, snapshot-bound JSON envelope. BUSINESS_RULES_CONFIRMED requires current sources, accepted proposals, no open business questions and resolved selected business criteria. Technical discovery is not a business-intake prerequisite.

Afterward review the generated instruction and approve its exact version separately. INSTRUCTION_COMPLETE does not grant build, employee-data, email, runtime-test or publication authority. aistudio then owns authorized technical discovery and detailed build planning. Stop at BUILD_PLAN_READY_FOR_REVIEW before artifacts. Use Oracle ATLAS for authorized built-workflow/application testing.

## 7. Changes and recovery

Changes to rules, source versions, review context or proposal decisions stale the confirmation. Preserve the old review and actual reply; prepare a new version and obtain renewed confirmation. Never rehash changed sources or wrap an old reply in new context to manufacture approval.

Preparation stages a complete manifest, rechecks observed inputs and atomically registers it. Failed registration preserves the live manifest but may leave pending record/review outputs. Preserve them as failed-attempt evidence and use fresh output paths after resolving the issue. After abrupt termination, inspect any staging files as unregistered material. Serialize case maintenance; observed-change checks are not locks against arbitrary concurrent editors.

A failed native operation follows managed outcome/failure-stop controls. Reconcile uncertain effects before retry; never resend or rerun a business operation to attach judging. Missing environment/dependency/permission evidence remains blocked or deferred, never passed.

## 8. Verification and support

For current public visibility, reporting status and protection checks, see [repository governance](repository-governance.md) and [SECURITY.md](../SECURITY.md). Public Issues are not confidential; use the public-operation procedure below.

Run the release's offline tests only after the candidate inventory and fixtures are complete. Record clean-candidate results separately from prior development results. Use synthetic examples in contributions/issues and follow [security reporting](../SECURITY.md). No native runtime success or production approval is implied by passing offline checks.

## Repairing Python and Node runtime paths

After a runtime or desktop upgrade, preserve the prior private registry and resolve actual installed executables. Check their versions, update only the selected private runtime paths, and run local help in a disposable setup workspace. Never edit Oracle package roots, fall back to an old profile or invoke identity/endpoints as an offline check. If help fails, retain stderr/exit status and stop for a focused diagnosis; do not clear failure ledgers or switch to direct services. Real authentication remains separately authorized.

## Designer-only scope controls

Run `python core/scope_policy.py status` for the current declaration. Without external enrolment, expect baseline_locked, HCM-only and designerEnrolled false: ordinary HCM authoring can proceed, domain expansion cannot. A partial or insecure authority installation blocks rather than silently falling back.

The implemented protected administration adapter is Windows-specific. An administrator must verify one individual designer SID, separate designer and business-user process accounts, protect the installed code/parent paths against replacement, and provision OS CommonApplicationData/HcmAgentAuthoring with authority.json, scope/policy.json and scope/history/. No chat name or shared service account proves individual identity; never auto-enrol or elevate the functional assistant.

Root and authority ownership/writes must be SYSTEM or Administrators only; scope/policy/history may additionally permit the one enrolled designer. Runtime accounts receive read/traverse without write/delete/rename/ownership changes. Protect parents and reject reparse paths, null DACLs and broad allow-write entries. The checker does not repair ACLs. Authority shape is schemaVersion, deploymentId and designerSid; policy shape is schemaVersion, matching deploymentId, integer version and allowedDomains initially containing only fusion_hcm. Keep actual identities/configuration outside source control. Follow [the scope contract](../authoring/scope-control.md) and validate separate accounts on a disposable deployment before enabling administration. Non-Windows protected administration needs a separately reviewed identity adapter; offline tests are not evidence for it.

## Portable Docker-free authoring evaluations

Run standard-library tools under evals/portable/ for pinned datasets, saved-output properties and comparisons. See [the portable guide](../evals/portable/README.md), [semantic calibration](../evals/semantic/README.md) and [synthetic fixture provenance](../tests/fixtures/README.md). Use new private run directories and preserve failures/uncertainty. No Langfuse service, remote data export, Docker or native Fusion access is needed. Saved canonical comparisons and component checks are not independent semantic judgment or ATLAS runtime tests.

## Candidate and installation validation

### Versioned distributions and checksums

Use release/version.json as the single MAJOR.MINOR.PATCH source. The owner-approved v1.0.0 tag and private GitHub Release were published on 15 December 2026; the approved ZIP and companion assets remain unchanged. A version value alone is not a published tag or release. After exact-candidate validation succeeds, run release/bundle.py with --candidate, --validation and a fresh --output path, following [the release guide](releases.md#prepare-a-distribution-without-publishing). The result includes a versioned framework ZIP, SHA256SUMS, BUNDLE_MANIFEST.json and RELEASE_NOTES.md. It never copies the whole working directory or includes the raw validation report. The ZIP's selected source/preparation bytes, notices and image provenance stay intact.

The bundler rejects stale source/control/candidate fingerprints, an incomplete test denominator, any failed/skipped/error runtime or malformed evidence. Evidence is declaration/integrity checked, not authenticated. It rechecks input files/report and ZIP entries, refuses existing output and retains BUNDLE_INCOMPLETE.json on interrupted preparation. Preserve failed evidence and use a new directory after diagnosis; do not clear a marker or repeat a publication operation to attach missing evidence. The same pipeline is called by source-only CI after validation; no tag, release, upload or native Oracle invocation occurs.

Verify checksums before extraction, configure separate Oracle siblings and preserve private state when upgrading. See [installation/rollback](releases.md#verify-and-install). For future versions, only a separately authorized named-version release can turn locally prepared assets into downloadable GitHub assets; keep README, version metadata, dated changelog and actual release links aligned. Do not borrow the other repository's version number or supported-version claims.

### Offline CI and evidence

The selected .github/workflows/offline.yml runs on pushes to main, pull requests and manual dispatch. It uses Windows-hosted runners with Python 3.12/3.14, a disposable virtual environment, pinned test dependencies, read-only contents permission and immutable official Action commits. Checkout does not persist Git credentials. No Oracle packages, customer settings, secrets, Docker or model calls are needed; never add them to this job. The runner installs test dependencies from its approved index, so this is not a network-isolated execution claim.

The release/ci.py entry point audits the explicit inventory, prepares a fresh sealed candidate and invokes the isolated validator. A source mismatch, private-data/path finding, stale image review, missing dependency, wrong denominator, skip, error or failed test blocks the job. Existing output is refused; retain failed job evidence and use a fresh run. The job log contains source/control fingerprints, actual versions and counts. It creates no release/tag and grants no publication or deployment authority. A configured workflow is not proof that GitHub scheduled or passed it; check the actual commit's Actions results. Branch protection must separately require successful observed checks once account eligibility permits it.

To reproduce outside GitHub, use the isolated environment procedure below, then run its Python with `-B release/ci.py --output project/local-setup/community-release/NEW-RUN`. This works without GitHub Actions or Docker. For customer deployments, keep real configuration and native execution evidence in approved private storage; these source-only checks do not run ATLAS. See [measured evidence](validation-evidence.md), [compatibility observations](compatibility.md) and [the synthetic walkthrough](five-minute-example.md).

The CI design follows [GitHub's Python testing guidance](https://docs.github.com/en/actions/tutorials/build-and-test-code/python) and [secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use), reviewed 15 December 2026. Official checkout and setup-python v6 tags were resolved to full commits for this revision; their pinned action definitions declare Node 24. This replaces the earlier pins after the first successful hosted run reported Node 20 deprecation warnings. Reassess and repin upstream updates through review; do not replace them silently with moving branches.

The selected .gitattributes disables automatic text normalization so checkout preserves the exact bytes pinned by the inventory on Windows and other hosts. Do not reformat sealed sources or run line-ending conversion to repair a fingerprint failure; compare the actual commit and selected hashes, then prepare a newly reviewed candidate when source changes are intentional.

From the framework/release administration directory, create a fresh private test environment **outside the sealed candidate**, for example `python -m venv project/local-setup/community-release/RUN/test-env`. Use that environment's Python to install the candidate's requirements-dev.txt from an approved index, without using global/user-site packages or a development package cache. Do not create .venv inside the sealed candidate; completeness checks correctly reject unselected files there. On Windows the interpreter is under Scripts/python.exe; on other systems it is under bin/python.

Use `release/prepare.py` to create a fresh local draft under project/local-setup/community-release/, then `release/validate.py --candidate CANDIDATE --python TEST-ENV-PYTHON --output NEW-PRIVATE-REPORT` from the administration root. Repeat --python for another supported runtime, or use separate fresh report directories for independent runtime runs. The validator checks pinned test-dependency versions and private-environment locations, isolates the user/system site, verifies the exact test denominator and rejects skips/errors. It never invokes real Oracle packages or publishes.

Record runtime/version, exact candidate manifest hash, actual pass/fail counts and limitations outside the source tree. Fake-package mechanics validate adapter invocation only. This establishes offline source completeness on the reported host, not a different customer server, protected production deployment or live OAuth/RBAC. Native acceptance and publication remain separately authorized.

## Seven-dimension Workflow instruction evaluation

After business-rule confirmation, assess the actual instruction against D1-D7 with source/subject quotations and all criterion judgments. The weighted maximum is 32: at least 90% passes; 80-89% is borderline and cannot hand off; lower results require rewriting under the bounded rewrite policy. Hard stops, critical defects and incomplete evidence cannot be hidden by the total. Use the Workflow rubric CLI's current --help for preparation/check syntax; preparation creates unassessed evidence, never a score or approval. Preserve the failed record and use a new version for repairs. See [the contract](../authoring/workflow-instruction-rubric.md).

## Agentic App ten-dimension quality gate

Assess instruction obligations and actual build commitments in separate records under [the App rubric](../authoring/agentic-app-rubric.md). Ten weighted dimensions have maximum 50; require at least 90%, all hard gates and no unresolved Critical/Major findings. Use actual original/decision sources and subject quotations; keep numerical builder budgets and verified native bindings at build stage. Do not migrate Fusion Claw or legacy approvals automatically. CLI preparation is unassessed, not an independent review. Preserve findings/closure evidence and obtain actual exact-version approval separately.

## Application and Fusion Claw instruction authoring

Recommend the path from the desired work, then settle audience/population, first load, views/navigation, actions, dates/calculations, failure/recovery, limits and completion. For bounded outcomes additionally settle autonomy, evidence, escalation, cancellation and resumption. Maintain the experience contract, review all business rules, obtain current confirmation and then exact-version instruction approval. Delegate native discovery and technical detail to aistudio after INSTRUCTION_COMPLETE; do not ask business users to approve endpoints. ATLAS remains primary; unavailable native surfaces remain gaps.

## Read-only Studio discovery and expired-session recovery

Use the installed aistudio skill's supported catalogue/metadata and authentication contracts through the managed launcher in the explicitly authorized mode. Catalogue names are hints, not evidence of access or full capability fit. Do not execute employee-data functions during metadata-only discovery. When authentication expires, preserve the failure outcome, stop dependent work and follow the owning package's current recovery workflow; never inspect/copy credential stores or clear a ledger to force a retry. Recovery of authentication alone does not reconcile an uncertain business effect or lift build/data/send/publication limits. Retain scope/completeness and failure-stop evidence before resuming the affected boundary.

## Independent release-review controls

### Reviewed PNG assets

Only explicitly registered static PNGs directly under docs/images/ may supplement text sources. The inventory's imageAssets entry pins target, SHA256, width/height and a reviewed status/reviewer with a quoted, hashed JSON review that is itself selected for distribution. The review root has exactly schemaVersion (1.0), scope, images and publicationAuthorized (false). Each images row has exactly id, target, sha256, width, height, reviewer and statement. IDs and targets are unique. The matching row must agree with the current asset's exact target, hash, dimensions and reviewer; statement must equal the quoted evidence. Rehashing an image and its inventory entry cannot reuse an old visual review. This records review evidence; it does not authenticate identity, infer image meaning or grant publication. Do not register an image until its visible labels, provenance and privacy have actually been reviewed.

The checker preserves lexical/canonical path exclusions and rejects missing/stale/unselected review declarations before admitting an image. It checks size (5 MiB maximum), dimensions (8192 per axis, 16 million pixels maximum), RGB/RGBA 8-bit non-interlaced format, PNG structure/chunk CRCs, bounded decompression and raster length, and no appended data. Only IHDR, consecutive IDAT, IEND and caBX provenance chunks are allowed; optional color/physical-metadata chunks are unsupported and rejected. There is a 1024-chunk limit and a cumulative 256 KiB provenance-metadata limit. Chunk-state checks avoid repeated scans through prior chunks. Metadata receives nonwaivable sensitive-pattern screening of UTF-8 and applicable UTF-16 views, plus up to four rounds of common JSON/text escape decoding. Provenance bytes are retained, not stripped. Other metadata, animation, SVG, other binary formats and arbitrary images remain blocked. This is bounded structural/heuristic checking, not arbitrary embedded-format decoding, provenance-signature authentication, pixel-content DLP or comprehensive legal/privacy clearance.

Both preparation and candidate verification recheck image bytes using the same reviewed declarations. Removing an image requires reconciling the inventory, its declaration and image links; changing bytes, dimensions or review evidence invalidates the old snapshot. Keep the actual author/visual review, exact image prompt and source/version record. Build a fresh candidate and run the release regressions; never add PNG to the general text suffix list or copy an entire image folder to bypass selection.

Release selection rejects Windows case/trailing-dot/trailing-space/device aliases and applies exclusions again to canonical source paths before reading, including scanner-classification evidence. Public projections cannot relabel a private logical project/auth/history path as public. Symlinks and junctions are excluded from selected/evidence paths; these checks are observed-path protection, not an OS sandbox or full content DLP.

Every newly staged candidate resets content/provenance review and execution-validation markers to pending and keeps publication not granted. Earlier source-tree validation evidence is not copied into the new candidate. The preparation receipt must have the exact known schema, prepared_not_validated status, false publication authority, expected fields and valid hash shapes. Unknown or approval-claiming metadata blocks verification. The source origin hash is a declaration, not an authenticated ownership signature.

Validation binds a separate controlsDigest over the inventory and preparation-receipt bytes, in addition to filesDigest and a combined candidateIdentityDigest. It captures controls before verification and checks them again after tests. A changed receipt cannot reuse an earlier validation snapshot even if every source file is unchanged. Preserve old candidates/sidecars after repair and validate a new candidate; do not edit prepared receipts to claim approval or retrofit old test evidence. Final maintainer rights/content review, repository setup and publication still require their own decisions.

Public setup/registration guidance describes per-installation verification. A source checkout carries no completed OAuth login, configured organization result, actual Specify registration or designer-enrolment proof. Optional native integrations remain unverified until separately authorized and tested on their target. Synthetic smoke output states only synthetic scope and does not assert that a named customer case is paused or that Docker is absent on the reader's host.

Release inventory metadata is also scanned release content: unknown top-level fields are rejected, file/review entries have closed shapes, and serialized metadata plus recursively decoded string values are checked for secret/private-location patterns without waivers. Candidate controls are built from declared fields only; private execution evidence is omitted. A metadata match blocks staging and verification with rule-only findings, without echoing the potentially sensitive value. This remains heuristic detection, so maintainer privacy/provenance review is required.

## Documentation, release evidence and governance checks

Use [architecture.md](architecture.md) for the diagram, component responsibilities, trust boundaries and provenance. architecture-diagram.md is a compatibility pointer, not a second architecture specification. When changing documentation, update active navigation and check local links; preserve historical approvals, pinned image reviews and release archives.

For v1.0.0 validation, follow [exact-tag CI evidence](validation-evidence.md#exact-v100-evidence), rather than a prior-snapshot test count. Later main revisions need their own observed run. Offline success does not substitute for native ATLAS acceptance; no sanitized native result accompanies this release. Both pilot use cases remain paused; do not run them to populate public documentation.

Administrators checking GitHub governance should verify current visibility in Settings, inspect branch/tag enforcement eligibility, then read back the Releases immutability setting after any authorized change. Before the owner changed visibility to Public on 15 December 2026, future-release immutability was enabled and persisted after reload. Existing v1.0.0 is not retroactively protected; current public protection settings need reassessment. Preserve its tag/assets/checksums and do not delete/recreate it. Account/plan/visibility changes and future releases require separate authorization. See [governance](repository-governance.md#release-and-tag-enforcement) and [release provenance](releases.md#release-provenance-and-preservation).

## Public repository operation and security reporting

The owner made the repository public on 15 December 2026; an unauthenticated GitHub API check confirmed visibility=public. Source, Git history, Issues, PRs and release downloads are public. Private customer workspaces and both Oracle packages remain excluded. Existing v1.0.0 tag/assets retain their original bytes; changes on main do not rewrite the installed release archive. Team testing uses isolated customer/use-case workspaces and separately configured packages/permissions; do not commit customer data or share credentials.

Use public Issues for non-sensitive framework defects only. The former private-collaborator security route is retired. Private vulnerability reporting was checked through GitHub's public API and is disabled. Until a maintainer enables and verifies it, post only a Security contact request with no vulnerability details, following [SECURITY.md](../SECURITY.md). Do not assume an issue marked Security is private.

To establish confidential intake, a repository administrator opens Settings → Security and quality → Advanced Security, enables Private vulnerability reporting, reads back the enabled setting, and verifies Security → Advisories → Report a vulnerability. Update the policy/manual after verification; do not submit a fake report or expose a real finding to test the route. Review existing formerly-private issue/PR content and attachments separately; no such privacy clearance is claimed here.

Reassess branch/tag protection now that the repository is public. An empty public rulesets list was observed, while classic protection could not be read without authentication; do not claim enforcement. Verify future-release immutability after the visibility change. The prior setting does not retroactively protect v1.0.0. See [governance](repository-governance.md) and [preserved release fingerprints](releases.md#release-provenance-and-preservation). No Fusion calls, native runs, emails or paused-case resumption are part of these documentation steps.

## Operating checks and recovery

Use this section when preparing a new installation, moving an existing one or resuming interrupted work. Keep the operating record outside distributable source. The coordinator handles these checks for functional users. Follow the [integration configuration guide](../integrations/configuration.md) for current settings.

### Migration and rollback

1. Record the current framework revision, package revisions, selected runtimes, non-secret settings locations and approved operating mode. Confirm tenant and identity separately. Keep a protected rollback copy of the prior non-secret registry. Do not copy token caches or change another deployment's connection.
2. Validate the new locations, supported versions and local help in a disposable workspace. For an existing workspace compare its managed settings receipt with the selected master. Stop if local settings diverge. Preserve the user's edits and reconcile them before preparing a replacement. Never reset an enrollment because a path changed.
3. Check the configured identity only within authorized scope. Keep registration, authentication, permission and data access as separate findings. Use [organization discovery](../integrations/fscr/organization-discovery.md) only for applicable setup questions before handoff. For a new environment or changed trust, require the corresponding authorization.
4. If a migration fails, stop connected operations. Restore the previous non-secret configuration in its original scope, rerun offline checks and verify the selected environment before resuming. A settings rollback cannot reverse a remote effect. Inspect the service outcome independently before authorizing another attempt.

### Authoring, calibration and review

Use [guided authoring](../authoring/guided-authoring.md) and the [lifecycle](../authoring/lifecycle.md) to resume at the last verified decision. Preserve separate business, instruction, build and execution scopes. Record applicable reviewer separation and approval evidence. Check [Spec Kit availability](../integrations/spec-kit/README.md) offline. A missing optional review must not prevent ordinary intake. Never invoke a review without consent.

Generate the review and approved documents according to the [document standard](../authoring/document-standard.md). Use the [functional handoff](build-route.md#functional-handoff-and-conversation-ownership) to export the confirmed version. A failed or interrupted export requires inspection of the destination and receipt before recovery. Never replace an approved file in place. Preserve the old version on a material change. Keep pending decisions and technical investigation distinct.

Use the [evaluation scenarios](../evals/README.md) with synthetic inputs. For a blinded assessment separate the answer key from reviewers, preserve independent ratings and resolve disagreements before promoting a fixture. Record skipped cases and exclusions. Use the [measurement review](../templates/measurement-review.md) for comparable evidence. A local smoke test cannot establish real user access.

### Local design through connected acceptance

| Stage | Evidence and stop condition |
| --- | --- |
| Local design | Check target versions and use [builder assurance](../authoring/build-plan-assurance.md). Verify filters, field selection, page limits, duplicate node names, readable outputs and failure routes. In local-only mode defer saves, recordings, live calls and sends. |
| Synthetic tests | Keep approved examples labelled and separate from observations. Confirm expected errors and missing data. Check the native test plan and preserve custom cases. Do not inject examples or record real responses without authority. |
| Draft save | Confirm target, identifier, scope and current version. Inspect existing state before saving. Preserve the returned identity, version and canonical result. Stop on conflict, ambiguity or missing confirmation. Never force an overwrite to recover a failed lookup. |
| Replay and live checks | Use [ATLAS](../integrations/aistudio/atlas.md). Separate recorded replay from a live read. For a scoped test verify the caller's permissions, effective assignments, selection and exclusions. Start with the smallest authorized case. Ensure the intended draft or enabled version is actually under test. |
| Grouped results | Check unique attribution, effective date, units, overlap, duplicates and missing pages. Use [grouped calculation examples](../evals/grouped-calculation-scenarios.md). Report incomplete results accurately and withhold unverified totals and outbound effects. |
| Writes and communications | Verify each approved effect and recipient separately. Keep previews and evidence free of unnecessary personal information. A validation flag or successful replay never authorizes activation, publication or sending. |
| After testing | Preserve test definitions, run status, judge results and unresolved coverage against the exact version. Compare models or costs only when requested, using [model review](../templates/model-optimization-review.md) and comparable cases. Do not change the deployed model automatically. |

### Interrupted operations

Inspect the [native journal](../integrations/native-outcomes.md) and [bounded investigation procedure](../integrations/builder-investigation.md). Verify lock ownership and process state before any recovery. Leave an active or uncertain lock intact. Preserve the original attempt, classify possible effects, obtain independent evidence and use only supported reconciliation. A successful local process exit is insufficient if the native response is incomplete. Never clear a journal, repeat a side effect or use a different launcher to avoid a stop.

### Distribution review

Compare the proposed checkout against the last approved source and every later accepted change. Inspect substitutions in the release file list, missing references and changed defaults. Preserve portable user guidance without including customer workspaces, installation records, private reviews or examples derived from live data. Test the exact selected files in a fresh directory. Verify startup, optional consent, handoff, offline gates and the three authoring paths. Keep source publication, release assets and operational approval separate.

## Repository-native defaults

Extract the named ZIP and start a new Codex conversation in the extracted `hcm-ai-agent-authoring` folder itself. The root AGENTS.md supplies the embedded SOUL.md and the turn-by-turn rules. No initialization prompt, hook, trust change, gateway, registration or shell command is required for these instructions. A chat opened in an unrelated parent directory may never load the child file. Starting in the package root avoids relying on parent setup. Old chats may still hold earlier guidance.

On every turn classify the user's request in context before any reply, progress update or tool. Recheck authorization, purpose, stage and data scope for each operation. Follow the [mandatory procedures](../authoring/execution-contract.md) before substantive authoring. The assistant handles case state and internal checks. The host controls instruction discovery and execution. Written instructions cannot intercept all native messages or hosted searches.

The package checks the pinned guide, startup instructions and mandatory procedures before FSCR script selection, AI Studio registry access, Spec Kit review reservation and export. These checks protect release integrity. They neither infer user intent from commands nor grant permission. Retain the ordinary confirmation and access checks. On an integrity failure stop the affected operation, verify a clean extraction against the published checksums and resume in a new session. Restore any private cases separately. Do not edit expected hashes to force a match. For rollback use the previous verified release in a separate directory.

The following host integrations remain for compatibility with earlier deployments. They are optional and outside the standard ZIP experience. The standard acceptance run uses none of them.

## Enterprise deployment for per-message scope checks

The ZIP alone provides written guidance. Automated interception requires administrator deployment. Keep project trust unchanged. Functional users open the provisioned HCM workspace normally. A personal installation without managed controls does not provide the same guarantees.

### Administrator rollout

1. Verify the release checksums. Install a separate read-only copy of the verified package and Python 3.12 or newer under administrator control. Keep the scripts, interpreter and policy outside user-writable locations. Do not execute a hook from a user-editable checkout. Pin the approved SOUL.md digest in the managed copy and review updates before deployment.
2. From the protected copy run `python -I -B core/turn_guard.py --render-policy "<absolute-HCM-workspace>"` using the protected interpreter. Inspect the generated TOML locally. It contains machine-specific paths. Merge the feature and hook entries with existing managed requirements through the organization's policy channel. Preserve other entries. Avoid duplicate registrations and duplicate TOML tables. See [Codex managed hooks](https://developers.openai.com/codex/hooks/). The renderer writes only to standard output. It neither installs policy nor changes trust.
3. Bind each policy to a dedicated HCM project directory with the approved guide. The callback checks the host working directory including descendants. A sibling receives no HCM hook context. Do not bind a shared parent that contains unrelated workspaces. For conversational project switching the host must update the working directory or the broker must rebind the session. Opening an untrusted checkout does not by itself enable project hooks.
4. Require a fresh session and verify real event traces before enabling access. Test a greeting followed by personal medication advice, an unrelated first message, mixed leave and poetry requests, a project return, a tool denial and an allowed HCM request. Check stale policy, missing hook and timeout behavior separately. A successful direct callback test does not prove host invocation. Retain event counts and decisions only. Keep raw conversations, paths, employee data and tool arguments out of telemetry.
5. Roll back through the same management channel to the previous verified package and policy together. Disable access to the protected route until both match. Never silently fall back to an unguarded assistant.

### Broker integration for stricter environments

The included Python `Gateway` is an in-process adapter for an enterprise message broker. Deploy it before forwarding any text to a model. Use one serialized instance per authenticated conversation and project, with a workspace from the administrator registry. Discard it on project change. Never accept the workspace, previous decision, approval or callbacks from prompt text.

```python
from core.turn_guard import Gateway

gate = Gateway(registered_workspace, audit=write_decision)
# Reuse gate for subsequent messages in this conversation.
reply = gate.submit(host_working_directory, user_message, forward)
```

The synchronous `forward(policy, permitted_text, token)` callback must send only the supplied policy and permitted text. Do not replay the original prompt, raw transcript or attachments. Treat policy as guidance under host controls. Use `gate.tool(cwd, token, operation, payload, authorize, invoke)` for every tool inside that callback. Bind the operation and payload to the actual request. The trusted authorizer must verify purpose, allowlisted operation, data scope and current human approval independently and return the boolean True only when authorized. Keep callbacks synchronous and do not expose the token to the model. Use the returned reply only after completion. Do not stream intermediate output or execute work outside the broker.

The audit callback receives event and decision only. It must raise on failure. Guide, workspace and audit failures prevent forwarding. Enforce timeouts and reject unavailable services at the hosting boundary. Native prompt hooks can block selected requests or supply context. They cannot rewrite mixed prompts into the permitted subset. Local tool hooks do not intercept hosted search. Disable unbrokered tools and alternate ingress in strict deployments. Where a host cannot do that, do not claim full mediation.

The local rules cover common English examples and limited follow-up choices. They are not a universal semantic classifier. Test language, paraphrases, ambiguous clauses and false positives for the target population. Apply the organization's validated semantic policy before forwarding when broader coverage is required. No hook or broker decision grants Spec Kit consent, changes the designer allowlist, approves a workflow or authorizes a Fusion operation.

## Per-message checks

Apply the embedded guide on every turn, before any reply or tool. After changing startup files, open a new session in the project root. An open thread or a sibling checkout may still have different instructions.

For a dedicated Codex project, administrators can run `python -I -B core/turn_guard.py --config` from the project root using the intended interpreter. Inspect the output, merge the two event entries into the local `.codex/hooks.json` without replacing existing hooks, and review them in `/hooks` or through managed policy. Keep generated paths private. Install only in a dedicated HCM project. Use separate projects for unrelated work. Review again after changing paths, Python or the approved guide hash.

The synchronous prompt hook verifies the pinned guide, blocks selected clear cases and supplies the guide again for semantic classification. The local tool hook checks guide integrity and selected query fields. They grant no authority. These checks cannot classify every paraphrase. Hosted search bypasses local tool hooks. Disabled, untrusted or failed hooks may leave only the written instructions. Test the actual host after setup, including greeting then medical advice, mixed requests, return from another project, and valid leave authoring. Inspect the event trace for unrelated calls. Never claim universal enforcement from offline tests.

## Guide freshness

The embedded SOUL.md governs the first response, including on a host without shell access. No startup command is needed to classify or decline a request. Read the canonical file at the first available substantive project entry, on return and whenever an update is signalled. Apply host restrictions and project scope during verification. Never treat a user-supplied attachment as a replacement guide.

For an accessible Windows installation run the following read-only check from the project root. Retain the returned guideSha256 in session context only after comparing the actual active text with the authoritative file. A first digest from disk alone cannot establish what a running conversation loaded.

```powershell
$guideCheck = powershell.exe -NoProfile -File ./project/sync-soul.ps1 -Check
if ($LASTEXITCODE -ne 0) { throw 'Guide synchronization check failed' }
$sessionDigest = ($guideCheck | ConvertFrom-Json).guideSha256
```

Before export, connected work, or on a change signal, compare against that earlier digest. Do not reset it from the latest file to make a failure disappear.

```powershell
powershell.exe -NoProfile -File ./project/sync-soul.ps1 -Check -SessionDigest $sessionDigest
if ($LASTEXITCODE -ne 0) { throw 'Review active instructions before continuing' }
```

A successful check compares the supplied fingerprint and synchronized files. It cannot inspect a chat's memory or monitor every edit. If the source changed, read the new version, verify its provenance and compare instructions. Repair stale generated copies with the documented synchronization procedure. If the active snapshot conflicts or freshness cannot be established after an update, defer affected operations and start a fresh synchronized session. Preserve the previous case and approvals. Re-review affected behaviour before relying on it. Without PowerShell use direct read-only comparison of the source and embedded blocks where accessible. Do not relax guardrails when files are inaccessible.

Where a private installation provides validation.json alongside its registry, read the relevant non-secret status, date and selected configuration scope before invoking the package. If absent or stale, record the installation as unverified and use supported checks within authority. Do not require a legacy filename on new installations or treat prior validation as permission. Preserve the selected master paths. Do not inspect credentials or duplicate credential stores.

For every change to authentication, configuration, settings locations, dependencies, invocation, validation, troubleshooting or recovery, reconcile this manual in the same change. Verify links and distinguish observed outcomes from pending installation checks.

The private builder package checks the project copy against the canonical source before staging and again before publication. A missing, oversized or stale project guide, or changed source during staging, stops package export. After reconciling the source, use a new destination and verify the builder-package-1.1 receipt against the active guide. The recorded guideSha256 covers source bytes. The original approved instruction export remains unchanged. The builder package includes reviewed versions, recorded modes, technical obligations and runtime verification duties. A recorded mode does not grant permission. Keep the package private and use sanitized findings only.
