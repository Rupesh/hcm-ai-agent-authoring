# Versions, distributions and installation

## Current status

The current released framework version is **1.0.0**, published privately on 15 December 2026 at [v1.0.0](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/tag/v1.0.0), commit 5356814b1aa1ca49894f2c1dfec0f4edbd914301. The owner approved this version and its four prepared assets. All server-displayed asset SHA-256 digests match the approved files. This is a framework release, not customer-specific production approval. The owner subsequently made the repository public; the original release and four unchanged assets are now publicly accessible.

Each repository has its own version sequence: Socratic Thinking v1.0.1 does not make this framework v1.0.1. [The comparison record](release-consistency.md) explains which distribution conventions were adopted.

## Release provenance and preservation

The [exact tagged commit CI run](https://github.com/Rupesh/hcm-ai-agent-authoring/actions/runs/49433460811) passed 576 tests on each Windows/Python 3.12.10 and 3.14.10 job. The four uploaded asset SHA-256 values were verified against the approved local files:

| Asset | SHA-256 |
| --- | --- |
| hcm-ai-agent-authoring-v1.0.0.zip | 249cd505a4d87cb20636b1f36efe2b538623b8b460fb0e01487a4244816d7a23 |
| BUNDLE_MANIFEST.json | b8758be6e7f8ccc83e04ed0ce97d2bf30d3113a7d4e6924f53c40d4b71eabb22 |
| RELEASE_NOTES.md | a5fdb84c351e9059749994f7c2b204cd93c5b3178fc25b586e82ec965c87d743 |
| SHA256SUMS | 561fd2d9a1082f7d2e90565a4b80d545a9bcc75bb717eb181f1014b9ef255d10 |

Assets retain preparation-time status; the release page records subsequent owner authorization. Main-branch documentation changes do not rewrite those bytes. Preservation of existing v1.0.0 is a maintainer policy; the newly enabled GitHub immutable-release setting covers future releases only. [Governance and enforcement limits](repository-governance.md#release-and-tag-enforcement) distinguish this policy from server protection. No new version or replacement release asset is created by this documentation update.

## Choose the right package

| Distribution | Contents and status |
| --- | --- |
| Framework source | Guided authoring, executable controls, schemas, templates, documentation and offline tests. Available in this authorized repository; pin v1.0.0 or an explicitly reviewed later commit. |
| Versioned framework ZIP | [hcm-ai-agent-authoring-v1.0.0.zip](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/hcm-ai-agent-authoring-v1.0.0.zip), published from the approved explicit inventory. Extracts to hcm-ai-agent-authoring/. |
| Integrity and release evidence | [SHA256SUMS](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/SHA256SUMS), [BUNDLE_MANIFEST.json](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/BUNDLE_MANIFEST.json) and [RELEASE_NOTES.md](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/download/v1.0.0/RELEASE_NOTES.md). These preserve preparation evidence; the release page records owner authorization. No customer logs are copied. |
| Individual aistudio instruction | A self-contained, case-specific output produced through the business-rule confirmation and instruction approval gates. It is not an installation of the framework. |
| Single-file framework skill | Not supplied. Flattening the framework into Markdown would omit executable gates and evidence contracts. Other code assistants require their own validation; the supported entry point remains Codex. |

The package includes the MIT LICENSE and THIRD_PARTY_NOTICES.md. Oracle FSCR and fusion-ai-studio, downloaded manuals, seeded exports, credential stores and private customer projects are excluded and obtained/configured separately. Do not copy another repository's skill into this framework merely to make the folder layouts match.

## Prepare a distribution without publishing

Use the isolated Python environment and candidate procedure in [the manual](configuration-user-manual.md#candidate-and-installation-validation). Administrators run:

```text
python release/bundle.py --candidate CANDIDATE --validation VALIDATION-REPORT --output NEW-PRIVATE-BUNDLE
```

CANDIDATE, VALIDATION-REPORT and NEW-PRIVATE-BUNDLE are actual private paths beneath project/local-setup/community-release/. The validation report and output must be outside the sealed candidate. The report must pass for the exact source files, control bytes and candidate identity, with the complete expected test denominator and zero failures/errors/skips on every reported runtime. The checker verifies evidence declarations and integrity, not reviewer identity or authenticity of manually supplied results.

The bundler accepts only the selected source files plus preparation controls, preserves their bytes, checks every ZIP entry after writing and rechecks the candidate and report. It also checks that the visible active versions in README, this guide and CHANGELOG match release/version.json; stale or duplicate version declarations block preparation. Fixed ZIP paths/order/timestamps/permissions make repeated builds byte-identical on the same Python/zlib toolchain. Cross-toolchain archive reproducibility is not claimed. Output is refused if it already exists. An interrupted or changed-input attempt retains BUNDLE_INCOMPLETE.json: preserve it, diagnose the cause and use a new directory. Never upload an incomplete bundle or remove its marker to claim success.

Offline CI runs the same bundler only after successful candidate validation and records the sanitized distribution fingerprints in the job log. It does not create a tag, upload release assets or publish. A CI result is not owner release approval.

## Verify and install

Obtain the archive and expected checksums through an authorized trusted channel. On Windows, use `Get-FileHash -Algorithm SHA256` for the ZIP, BUNDLE_MANIFEST.json and RELEASE_NOTES.md and compare each with SHA256SUMS. On systems providing sha256sum, run `sha256sum --check SHA256SUMS`. Hashes detect changes but do not authenticate a maintainer if both the files and checksums are replaced.

Extract into a new location. Keep FSCR and fusion-ai-studio beside hcm-ai-agent-authoring/, following [Getting started](getting-started.md). An administrator configures private integration-local properties and the connection registry; business users stay in the same Codex conversation. Credentials and actual environment settings are never supplied by the ZIP.

## Upgrade and rollback

Preserve the prior installed version, its fingerprints and private registry/selected non-secret settings in approved private storage. Extract the new framework to a separate directory, review the changelog, record actual external package/runtime versions and run offline validation before any connected check. Reuse private configuration only through an intentional administrator update of absolute framework paths. Never copy credential stores, overwrite Oracle checkouts, silently migrate approvals or replace customer workspaces as part of an upgrade. Roll back by selecting the preserved framework and private registry paths, then verify local invocation; uncertain business effects still require their own reconciliation.

## Version policy and release approval

Use MAJOR.MINOR.PATCH. A patch corrects compatible behavior/documentation; a minor version adds compatible capabilities; a major version changes established external CLI/schema or approval-contract compatibility. Security tightening and migration requirements must be explicit even when delivered as a fix. Retain prior exact-version approvals and evidence; a software version never renews a business approval.

Before an actual release, review the precise commit, generated bundle and hashes, license/provenance, private-data exclusions, actual CI results and target-compatibility limits. Obtain owner authorization for the named version and GitHub Release. Record a real dated changelog entry and link only verified uploaded assets. The owner authorized the private v1.0.0 release on 15 December 2026. Public repository visibility is now owner-enabled; future versions and native workflow publication still require their separate decisions. Never replace released asset bytes or move an existing release tag; local CI outputs for later main-branch changes are not replacements for the published ZIP. See [repository governance](repository-governance.md).
