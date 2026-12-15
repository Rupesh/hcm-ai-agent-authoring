# Security reporting and deployment

The repository, Issues, pull requests and their attachments are **public**. Never post vulnerability details, exploit steps, credentials, employee records, customer configuration or sensitive execution logs there. Use synthetic data for ordinary non-security defects.

## Version coverage

Version 1.0.0 is publicly accessible. The release does not establish a security-maintenance SLA or customer deployment approval. Identify the affected version/full commit when a confidential reporting route is established; no response-time or supported-version commitment is implied.

## Reporting a vulnerability

**Current status, checked 15 December 2026:** GitHub's public API reports private vulnerability reporting as **disabled**. The former private-collaborator Issues route is retired: public Issues are not confidential. No security mailbox or alternative private channel is currently announced.

Until a confidential route is enabled, you may open a public issue titled **Security contact request** containing only: "Please enable private vulnerability reporting or provide a confidential contact route." Do not include the affected component, impact, reproduction, payload, attachments or vulnerability details. This requests a route; it is not a vulnerability submission. Wait for a verified confidential channel before sharing the report.

Once GitHub private vulnerability reporting is enabled and verified, use **Security → Advisories → Report a vulnerability** in [this repository's Advisories](https://github.com/Rupesh/hcm-ai-agent-authoring/security/advisories). Verify that GitHub presents a private report form rather than a public Issue form. Submit the affected version/commit, impact and minimal synthetic reproduction through that form; omit actual credentials, employee/customer data and private logs. If the button is absent or the route fails, use only the contact-request fallback above; do not move the report into a public Issue or PR.

## Maintainer enablement and verification

A repository administrator can enable private vulnerability reporting in **Settings → Security and quality → Advanced Security → Private vulnerability reporting → Enable**. Follow [GitHub's configuration guide](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository) (accessed 15 December 2026). After enabling it, verify both the enabled setting and the Report a vulnerability entry point. Update this status and the user manual only after readback; do not submit a fake vulnerability just to test notifications.

Review existing issue/PR bodies and attachments for earlier private submissions; public visibility must not be treated as consent to disclose them. A source scan does not prove that GitHub discussions, attachments or past private reports are safe. Incident response, credential rotation or removal of exposed material requires its appropriate owner and scope.

## Deployment boundaries

Protect installation files, customer workspaces and external designer authority. Offline gates validate declared evidence/integrity, not human identity or native record-level permissions. Keep Oracle checkouts read-only and private credential stores outside Git. Review runtime authorization, data isolation and operational controls in the actual customer environment. See [repository governance](docs/repository-governance.md).
