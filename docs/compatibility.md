# Runtime and external-package evidence matrix

Recorded 15 December 2026. These are observations with explicit limits, not an Oracle compatibility certification or a supported-version range. Both Oracle packages remain external, separately licensed and read-only during authoring.

| Component | Observed version/source | Evidence and limit |
| --- | --- | --- |
| Framework offline checks | Python 3.12.14; earlier candidate also checked on 3.14.5 | For the approved v1.0.0 distribution, 576 tests passed locally on Python 3.12.14. Exact source/test scope is in [validation evidence](validation-evidence.md). A result for an earlier candidate does not prove the current revision. CI requests the latest available patch in 3.12/3.14 and records the actual resolved version. |
| Hosted framework CI | Python 3.12.10 and 3.14.10 on Windows | Both jobs passed 576 tests for the exact v1.0.0 commit 5356814, with zero failures/errors/skips; see the linked evidence page. These are framework checks, not Oracle-package compatibility tests. |
| FSCR current source observation | 7cc94a6c93e5178f90e29dede61b661e67ea63da | Read-only local HEAD observation, 15 December; no integration test at this hash is claimed |
| fusion-ai-studio current source observation | e60b14fa19590809bcf15c706d17e9ea1e1a9cba | Read-only local HEAD observation, 15 December; no integration test at this hash is claimed |
| Managed external-package help | Python 3.12.14, Node 24.22.3 | Local invocation-only evidence recorded 14 December; package commits were not pinned in that report, so this does not validate the HEADs above, OAuth or native operations |
| Historical FSCR reference | 38164c41c44be936e1c35ca252668bd3c1f6dfa5 | Reference baseline recorded 20 November; not the current tested installation |
| Historical Studio reference | release-26D, 5122bd97bc3ed8f12ee8586a30a007e6a3e259ff; CLI 1.2610.1794892979073 | Historical documentation/contract review, not generic customer certification |
| User entry point | Codex conversation | Current designed/tested assistant route; other coding assistants are not certified |
| Native Fusion/ATLAS | Customer target required | No distributable native runtime acceptance result; verify through the installed aistudio skill and scoped ATLAS plan |

For a new installation or package upgrade, record exact package commits/releases, skill/CLI versions, runtime paths/versions and target Fusion release privately. Run local help first, then separately authorized identity/metadata checks. Revalidate affected contracts and native acceptance before relying on previous build results. Preserve failed evidence and rollback instructions; do not edit upstream repositories or carry another customer's credentials/evidence into the installation.
