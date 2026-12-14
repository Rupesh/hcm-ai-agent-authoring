# Read-only organization relationship discovery

This solution-owned route addresses the user's requested discovery fix. It uses FSCR `core.fusion-api.rest-api-client` as transport and OAuth owner; it does not invoke or claim completion of the upstream Manage Legal Entity HCM Information setup task. That task and its synchronization prerequisites remain unchanged.

Implementation: [discover_business_units.py](discover_business_units.py). GET only on HCM setup describes/collections for `legislativeDataGroupsLOV`, `payrollStatutoryUnits`, `legalEmployersLov`, `legalEmployers`, and metadata-matched, server-advertised EFF collections. Inspect live metadata before selecting fields/filters. No workers, assignments, payroll transactions, setup synchronization, Data Loader, actions, writes, or notification calls. All evidence stays in ignored owning project storage; packages stay read-only. Reuse the central FSCR properties and native OAuth cache.

## Resolution and completion contract

1. Resolve one exact LDG through `legislativeDataGroupsLOV`; retain its ID and returned legislation code. Ambiguous/missing results stop the route. Do not expand the name search silently.
2. Read PSUs with that legislation code at the explicit business date. This narrows candidates only. For each PSU, read its exact category's polymorphic metadata and find the stored/display pair labelled `Associated Legislative Data Group`.
3. Follow its returned EFF envelope and metadata-matched context links. Match the stored LDG identifier, never country or display-name similarity. Report a zero-row/null LDG association separately; do not include that PSU as a member.
4. For each verified PSU, query `legalEmployersLov` using its `PayrollStatutoryUnitId`. Read each employer root by its returned `OrganizationId`. Do not substitute `LegalEntityId` or infer that PSU and employer IDs are identical.
5. Resolve the category-specific stored/display pair labelled `Business Unit`, and follow its returned context link. Return configured BU identities/names and their employer provenance. Deduplicate BUs by ID while retaining all employers. Missing or ambiguous metadata is an incomplete result, never an empty list.

Every dated root/envelope/context must cover the requested date and every context's organization must agree with its root. Collections use a maximum of 20 pages each, 100 requested rows per page, and actual returned row count for offset advancement. A run has a maximum of 250 service calls. Bounds, missing `hasMore`, repeated pages, missing links, access failures and identity mismatches fail closed. A failed route writes `status=incomplete`, not success. Each invocation uses a fresh run directory under the selected project's `evidence/`; existing output directories and paths outside that workspace are rejected. FSCR itself enforces the selected HTTPS service origin. The adapter rejects action paths and unrelated resources before invoking it.

Results:

| Status | Meaning |
| --- | --- |
| `configured_associations_found` | All selected visible collections were read; configured BU associations were returned with provenance |
| `no_configured_associations_returned` | All selected visible collections were read, but no optional BU association rows were returned; does not mean no BUs or worker assignments exist |
| `incomplete` | At least one required identity, metadata contract, link, permission or collection could not be established; do not claim a complete list |

`completeForVisibleConfiguredAssociations` describes traversal completeness under the configured identity only. It is not enterprise-wide visibility, access enforcement proof, or a synchronized configuration audit. BUs can be associated with multiple legal employers, and this optional EFF does not define an employee population. A business-unit requirement and an LDG filter are different choices. User selection of an LDG does not replace the last confirmed BU requirement.

## Evidence and verification

Each new run writes raw setup responses and `result.json` with environment/profile, effective date, UTC timestamps, relationship results, limitations, and a GET call ledger containing response paths and SHA-256 hashes. Output is local and ignored; do not promote customer setup into release examples. A timeout/access failure requires the native FSCR recovery route and a fresh run, never automatic synchronization or elevated grants.

Offline synthetic tests are in [test_organization_discovery.py](../../tests/test_organization_discovery.py). Real relationship/association results must be recorded for the selected environment, identity, effective date and scope; no customer setup result is included here. Authentication and Fusion transport remain in external FSCR. Synthetic/empty results are not proof of actual configuration or visibility.

## Sources

Reviewed 2026-11-21: Oracle's current online HCM REST reference, resource version `11.13.18.05`, and organization setup guide. The resource version does not establish the tenant's quarterly release. Live describes remain authoritative for tenant-specific EFF fields and categories; do not hard-code the category suffix or encoded context names observed in the pilot.

- [Get all legislative data groups](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-legislativedatagroupslov-get.html): exact Name, ID and LegislationCode.
- [Get all legal employers](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-legalemployerslov-get.html): PayrollStatutoryUnitId is a queryable relationship identifier.
- [Define Legal Entities HCM Information for India](https://docs.oracle.com/en/cloud/saas/human-resources/faeii/manage-legal-entities-for-hcm-for-india.html): PSU-to-LDG configuration.
- [Associate Business Unit with Legal Employer](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/associate-business-unit-with-legal-employer.html): optional Associated Business Units EFF and many-to-many associations.
- FSCR transport: `../Fusion-Setup-Configuration-Registry/core/fusion-api/rest-api-client/SKILL.md`, version 0.6.1; its generic client is selected directly for this registered integration route. The upstream maintenance task retains its own synchronization contract.
