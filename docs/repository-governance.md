# Repository governance

## Current visibility and scope

On 15 December 2026, the owner reported making Rupesh/hcm-ai-agent-authoring public; GitHub's unauthenticated repository API independently returned visibility=public and private=false. Repository source, Git history, Issues and pull requests are publicly accessible. The existing v1.0.0 release/assets are now accessible without collaborator membership. No new version, asset replacement or native publication is authorized by this visibility change.

Oracle FSCR and fusion-ai-studio remain external. Customer workspaces, settings and credentials remain excluded. The selected-source inventory does not establish the privacy of existing GitHub discussions, attachments or historical private reports: maintainers must review those surfaces separately.

## Branch protection: reassess after visibility change

The earlier private-repository settings were ineligible for enforced branch/tag rules. That is a **historical** observation, not the current public repository's eligibility. GitHub makes protection/rulesets available for public repositories under its documented plans; see [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets).

The public rulesets API returned an empty list on 15 December 2026. The unauthenticated main-branch protection read returned HTTP 401, so current classic protection is **unverified**, not proven absent or enforced. No protection was configured in this documentation-only update. An administrator should inspect actual settings and verify enforcement before claiming protection.

The intended policy remains: require reviewed pull requests and one eligible approving reviewer; dismiss stale approvals; resolve conversations; require actual CI checks; prevent force pushes/deletions; and review administrator/bypass access. A sole author cannot provide their own independent approval. Do not create a cosmetic rule or claim that a green CI run enforces merge restrictions.

## Release and tag enforcement

Before the owner's visibility change, Enable release immutability was enabled and read back after reload. That setting applies only to future releases; current persistence has not been rechecked in authenticated Settings after the visibility change. The public release API still identifies existing v1.0.0 as immutable=false. See [GitHub immutable-release configuration](https://docs.github.com/en/enterprise-cloud%40latest/code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/prevent-release-changes).

Preserve the existing v1.0.0 tag and four asset bytes as maintainer policy, supported by recorded fingerprints and readback. Do not delete/recreate the release, move its tag or replace assets to retrofit protection. Before the next separately authorized release, verify future-release immutability in Settings and the resulting immutable release state after publication. Current v1.0.0 retention is not a server-enforced guarantee.

## Public security reporting

The previous private-collaborator Issues route is retired. GitHub's public API currently reports private vulnerability reporting as disabled. [SECURITY.md](../SECURITY.md) documents a public contact-request fallback that contains no vulnerability details, administrator enablement steps and the private Advisories form to use only after enablement is verified. No confidential channel, mailbox or response-time SLA is invented.

Do not post vulnerability details or sensitive attachments in public Issues/PRs. Review former private issue content separately; no historical issue/attachment privacy clearance is claimed by this documentation update. See [GitHub private reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository) (accessed 15 December 2026).

## Release gates

### Version pinning and release discipline

Pin released v1.0.0 (commit 5356814b1aa1ca49894f2c1dfec0f4edbd914301), or a reviewed full commit for later development source. Record exact package releases/commits, runtimes, candidate fingerprints and native acceptance scope. [release/version.json](../release/version.json) is the version source; CHANGELOG Unreleased entries are not a release record.

For a future release, review source/provenance, exclusions, actual CI, compatibility and reporting/protection settings; obtain authorization for the named tag/release and verify uploaded hashes. Follow [distribution and rollback](releases.md). Public visibility does not grant future-release, employee-data, email or native publication approval, nor establish production readiness. A passing offline suite cannot close an unverified governance or native acceptance gate.
