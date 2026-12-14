# HCM retrieval contract verification

Stage restriction: historical optional route for explicitly authorized **pre-handoff** verification only. It is not required for instruction completion. After INSTRUCTION_COMPLETE, all Studio technical discovery belongs to aistudio; do not invoke FSCR through this reference. Unlike organization discovery, this document has no dedicated executable stage guard, so coordinator routing must enforce the restriction.

This solution-owned, read-only operation supports HCM AI Agent authoring capability investigation. It is not an FSCR setup task, implementation review, data export or runtime access test. It invokes the unchanged `core.fusion-api.rest-api-client` standard client through the configured external dependency launcher and central `--properties` file. Read its SKILL.md and `references/fusion-rest-api.md` before use. No custom OAuth or HTTP client is introduced.

## Current verification scope

For an explicit retrieval-verification request and selected customer/use-case, issue GET only to these documented metadata paths:

- `/hcmRestApi/resources/11.13.18.05/absences/describe`
- `/hcmRestApi/resources/11.13.18.05/workers/describe`
- `/hcmRestApi/resources/11.13.18.05/employmentAssignmentHistoryDetails/describe`

Use the configured standard service origin/profile, `REST-Framework-Version=9`, a 30-second client timeout and a new evidence directory under the selected workspace. Bound the initial pass to three calls. Core owns origin validation, authentication and its one-refresh policy; do not add retries or token overrides. Record operation, selected environment, actual response status, source revision, timestamp and hashes. Keep native credentials private and package roots read-only.

Read attributes/queryability, finder parameters, child resources and collection operations from returned metadata. Schema/describe success establishes only a visible interface, never complete data, worker-role access or policy compliance. Missing metadata/access remains a gap. Do not invent finder parameters or follow unverified action endpoints.

This operation retrieves no worker or absence collection rows. Business-data probes, sample values, collection traversals, new adapters and any later Studio BO binding need their own verified scope/contract. No create/update/delete, POST action, export job, ESS job, notification, workflow artifact, remote save or test transaction is included. The existing organization-discovery adapter is not extended or reused for unrelated paths.

## Sources

Oracle HCM REST reference, resource version 11.13.18.05 (accessed 2026-11-21; version is not a tenant quarterly release assertion):

- https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-absences-get.html
- https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-workers-get.html
- https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-absences-absencesuniqid-child-absenceentrydetails-get.html

Live describe evidence and Studio function contracts must agree before proposing a binding. Pagination controls supported by Fusion do not imply the selected Studio function exposes those controls.
