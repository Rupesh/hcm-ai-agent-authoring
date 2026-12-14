# Private repository governance

Status checked 15 December 2026 for Rupesh/hcm-ai-agent-authoring. Source publication, public visibility, tags/releases, account transfer and paid-plan changes remain deferred. No Oracle package or private customer workspace is part of the repository.

## Branch protection: blocked, not enforced

The authenticated GitHub Branches settings page permits opening a classic rule form, but explicitly states: “Your rules won't be enforced on this private repository until you” move to an eligible organization account. No rule was saved or represented as active protection. A saved but unenforced rule would not establish a release control. See [GitHub's protection availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

The intended main-branch policy, to configure after eligibility is resolved, is:

- Require a pull request and one approving reviewer, with stale approvals dismissed after new changes.
- Require conversation resolution before merge and apply protection to administrators/bypass roles.
- Disallow force pushes and branch deletion.
- Require only actual configured, observed CI checks; no check name or CI success is invented here. Offline local tests are separate evidence until integrated.

This is a proposed pending configuration, not an enabled GitHub setting. One approval requires another eligible reviewer; a sole owner cannot approve their own pull request. Do not invite collaborators, upgrade a plan, transfer ownership, enable bypass or change visibility without the corresponding authorization. Once eligible, configure the policy, read it back and verify enforcement through a disposable branch/PR under explicit test scope. A written policy is not equivalent to server enforcement.

## Supported private reporting route

The owner selected private repository Issues for **existing authorized collaborators only**. The Issues page and New issue control were observed available. [SECURITY.md](../SECURITY.md) describes how to submit a sanitized report, who can see it and the lack of an external intake channel. No live issue was submitted just to test configuration or trigger notifications. No repository access was expanded.

GitHub's [built-in private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository) is documented for public repositories. It was not enabled here, and the repository was not made public to obtain it. Reassess reporting and issue confidentiality before any future visibility change. No mailbox or response-time SLA is invented.

## Release gates

Keep exact candidate hashes, human approval and actual test evidence separate. Source upload to this private repository does not grant publication or production readiness. The remaining protection eligibility and external-reporting decisions cannot be closed by a passing local suite. Preserve failures/blocked settings rather than claiming success from documentation alone.
