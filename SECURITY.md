# Security reporting and deployment

Never put credentials, employee records, customer connection settings or sensitive execution logs in a public issue or pull request. Share a minimal synthetic reproduction.

## Version coverage

There is no published HCM framework version or versioned support commitment yet. The proposed framework version is not a supported-release declaration. For the current private source, report the exact commit and minimal synthetic reproduction through the route below. A release-specific support policy and any security-maintenance commitment must be explicitly established; template version tables from another repository do not apply.

## Private collaborator reporting route

While Rupesh/hcm-ai-agent-authoring remains private, **existing authorized collaborators** report sanitized findings through [repository Issues](https://github.com/Rupesh/hcm-ai-agent-authoring/issues). Issues and the New issue entry point were verified available on 15 December 2026. Use New issue, select Framework defect, start the title with [Security], and include the affected commit/version, impact and a minimal synthetic reproduction. Do not include actual credentials, employee/customer data, exploit payloads or sensitive logs. The maintainer handles triage through the same private issue; no response-time commitment is implied.

These reports are visible to people who already have repository/issue access. They are not a confidential channel restricted only to a security team. No new collaborator or outsider access is granted by this route. If you cannot access this private repository, there is currently no announced external submission channel; do not send sensitive details through public issues or an assumed mailbox.

This is **not GitHub's built-in private vulnerability-reporting feature**, which GitHub documents for public repositories. No security mailbox or public-reporting feature is claimed enabled. Before changing visibility or publishing, the maintainer must establish and verify an appropriate external reporting route and review existing issue confidentiality. See [repository governance](docs/repository-governance.md).

Protect installation files, case workspaces and the external designer authority. The offline gates validate declared evidence and integrity; they do not authenticate a human reviewer or prevent someone who controls all source/evidence files from forging declarations. Atomic registration detects observed changes and preserves complete manifests, but does not lock out arbitrary concurrent editors. Serialize case maintenance.

Use the external packages' own authentication and authorized services. Keep package checkouts read-only and private credential stores outside source control. Scope declarations, role names and successful authentication do not prove record-level access. Review runtime authorization and data isolation in the actual customer environment before deployment.
