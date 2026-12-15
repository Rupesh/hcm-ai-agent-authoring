# Private repository governance

Status checked 15 December 2026 for Rupesh/hcm-ai-agent-authoring. The owner-authorized v1.0.0 tag and private GitHub Release are published. Public visibility, future releases, account transfer and paid-plan changes require separate authorization. No Oracle package or private customer workspace is part of the repository.

## Branch protection: blocked, not enforced

The authenticated GitHub Branches settings page permits opening a classic rule form, but explicitly states: “Your rules won't be enforced on this private repository until you” move to an eligible organization account. No rule was saved or represented as active protection. A saved but unenforced rule would not establish a release control. See [GitHub's protection availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

The intended main-branch policy, to configure after eligibility is resolved, is:

- Require a pull request and one approving reviewer, with stale approvals dismissed after new changes.
- Require conversation resolution before merge and apply protection to administrators/bypass roles.
- Disallow force pushes and branch deletion.
- Require only actual configured, observed CI checks; no check name or CI success is invented here. Offline local tests remain separate from GitHub CI evidence until an actual CI run is observed.

This is a proposed pending configuration, not an enabled GitHub setting. One approval requires another eligible reviewer; a sole owner cannot approve their own pull request. Do not invite collaborators, upgrade a plan, transfer ownership, enable bypass or change visibility without the corresponding authorization. Once eligible, configure the policy, read it back and verify enforcement through a disposable branch/PR under explicit test scope. A written policy is not equivalent to server enforcement.

## Release and tag enforcement

The authenticated settings were checked on 15 December 2026: repository visibility is **Private**. **Enable release immutability** was enabled and read back as checked after reload. GitHub applies this setting only to future releases; it does not retroactively make the already-published v1.0.0 immutable. See [GitHub immutable-release configuration](https://docs.github.com/en/enterprise-cloud%40latest/code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/prevent-release-changes).

The Rulesets page also states that rulesets will not be enforced on this private repository until it moves to a GitHub Team organization account. No unenforced tag rule was created. No account transfer, plan upgrade or visibility change was performed. See [ruleset availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets).

For existing v1.0.0, preserving the tag and four asset bytes is a **maintainer policy**, supported by recorded checksums and readback, not a server-enforced immutability guarantee. Do not delete/recreate the release, move its tag or replace assets to retrofit protection. For the next separately authorized release, verify the immutable state after publishing and retain the resulting evidence. Until branch/tag enforcement is available, restrict write access and review exact commits and fingerprints; those procedural controls do not prevent an authorized writer from changing an unprotected ref.

## Supported private reporting route

The owner selected private repository Issues for **existing authorized collaborators only**. The Issues page and New issue control were observed available. [SECURITY.md](../SECURITY.md) describes how to submit a sanitized report, who can see it and the lack of an external intake channel. No live issue was submitted just to test configuration or trigger notifications. No repository access was expanded.

GitHub's [built-in private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository) is documented for public repositories. It was not enabled here, and the repository was not made public to obtain it. Reassess reporting and issue confidentiality before any future visibility change. No mailbox or response-time SLA is invented.

## Release gates

### Version pinning and release discipline

The current framework version is recorded in [release/version.json](../release/version.json). Use [the versioned distribution procedure](releases.md) to prepare the exact validated ZIP/checksums/manifest/notes without publishing. A planned version section in CHANGELOG is not a release record. On actual release, bind the tag to the reviewed commit, verify uploaded asset hashes and only then publish working download links; preserve a failed/uncertain upload outcome rather than repeating blindly.

Pin the released v1.0.0 tag (commit 5356814b1aa1ca49894f2c1dfec0f4edbd914301), or the full reviewed commit for later development source, rather than floating main. Record it together with the tested files/control fingerprints, exact external package commits/releases, runtimes and native acceptance scope. The CHANGELOG's Unreleased section describes pending changes; it is not a release record. Commit count, stars and forks are not release-quality gates.

For a future version, the maintainer reviews the exact source snapshot, provenance, private-data exclusions, actual CI results, target compatibility and security-reporting route. Obtain explicit publication/release authorization before creating a version tag or GitHub Release; identify pre-release status and attach only the tested source archive and sanitized evidence. Verify repository visibility and issue confidentiality before and after the operation. Never include local installation settings, real cases, Oracle package contents or old development Git history. This remains the authorization process for future releases; v1.0.0 does not authorize another version or broader visibility.

The offline workflow supplies observable checks after it actually runs. It does not resolve private-repository branch-protection eligibility or prove native ATLAS behavior. No upgrade, account transfer or public visibility change is implied.

Keep exact candidate hashes, human approval and actual test evidence separate. Source upload to this private repository does not grant publication or production readiness. The remaining protection eligibility and external-reporting decisions cannot be closed by a passing local suite. Preserve failures/blocked settings rather than claiming success from documentation alone.
