# Validation evidence and remaining acceptance

## Version 1.2.0

Use the [release page](https://github.com/Rupesh/hcm-ai-agent-authoring/releases) for the tagged commit, its offline CI results and asset checksums. The selected inventory expects 620 tests. Verify the named ZIP before extraction. Run the release checks on the extracted files in a fresh workspace. No Oracle credentials are needed for offline tests.

## Exact v1.0.0 evidence

[Offline assurance run 49433460811](https://github.com/Rupesh/hcm-ai-agent-authoring/actions/runs/49433460811) passed on commit [5356814b1aa1ca49894f2c1dfec0f4edbd914301](https://github.com/Rupesh/hcm-ai-agent-authoring/commit/5356814b1aa1ca49894f2c1dfec0f4edbd914301), the exact target of [v1.0.0](https://github.com/Rupesh/hcm-ai-agent-authoring/releases/tag/v1.0.0). It was triggered by the source push before the tag was created, not by a separate tag event. Both Windows jobs passed **576 tests, zero failures/errors/skips**, on Python **3.12.10** and **3.14.10**, and completed local distribution preparation. Observed 15 December 2026.

The tagged selected-source files digest is 7c411e259bfae364ccc72dd3374bd433483350c4938497665292244900f85af9. The approved local distribution was validated on Python 3.12.14 with 576 passes; its controls digest is 8d5feef0f966ed81f4c7e3d977ca51e1a4e4cb5dccd0973a0c27c34ed38f5519 and candidate identity is d7875936a1893eebc4f9c8d85f7a9db3567c9f7888fd7c8538b2ce1c6f99ea89. Hosted restaging records its own control fingerprints; it does not replace the owner-approved release assets. See [release provenance](releases.md).

Later main-branch changes require their own [observed CI result](https://github.com/Rupesh/hcm-ai-agent-authoring/actions/workflows/offline.yml); the tagged result does not approve changed bytes.

## Historical hosted source snapshot

The independently reviewed source snapshot [13e664d](https://github.com/Rupesh/hcm-ai-agent-authoring/commit/13e664d2ba631be8dab286b48b71b71de901038b) passed its first [hosted Offline assurance run](https://github.com/Rupesh/hcm-ai-agent-authoring/actions/runs/49428013861) on 15 December 2026. Both Windows jobs audited the inventory, prepared a fresh candidate and passed all 566 tests with zero failures, errors or skips: Python 3.12.10 and Python 3.14.10. The same source files passed local final-candidate validation on isolated Python 3.12.14. These are actual observed results, not an inferred status from the workflow definition.

Its source files digest is cae05433b2ab0b03c8e512426a62660f78c09681878dd28ade348cf4d01ede54. All 266 remote blobs and normal Windows-checkout bytes matched the reviewed candidate. Independent source/package reviewers found and verified fixes for four image-control defects. Heuristic privacy screening and exact-byte review found no identified private-data or Oracle-package inclusion; this is not comprehensive DLP or an authenticated security certification.

The initial successful run reported Node 20 Action deprecation warnings. The next revision pins official Node 24-based Action commits; its result must be checked separately. Branding/documentation revisions do not inherit the earlier snapshot's exact control fingerprint or approval. Actual job logs contain each prepared candidate's own controls digest; restaging can change preparation controls while preserving the same selected source digest.

## Preserved earlier source evidence

The prior source snapshot [5a85954](https://github.com/Rupesh/hcm-ai-agent-authoring/commit/5a85954ae32524aec8df7245e29351f37ebdaf4b) passed 558 offline tests on Windows with isolated Python 3.12.14 on 15 December 2026: zero failures, errors or skips. Its 260 remote blobs were verified against the prepared candidate. An independent reviewer separately fetched that snapshot, verified its inventory/receipt and ran the original 36 focused release tests successfully. Later fixes require their own fresh results; these counts do not approve newer bytes.

| Snapshot fingerprint | Value |
| --- | --- |
| Files digest | 56865aabe813e567ffd316eb3c87094793d651d6a44bf7d1aa8926c3ca31d40c |
| Controls digest | ab53dc6a66dcf279e4fa42058528461ac9c58153d34741507aabbaa22cdb871c |
| Candidate identity | d742e62e3fca13487f7ae032c43c6e8a3133bb34754b3a1d9d2bd76bd57de143 |

The checked-in CANDIDATE_MANIFEST.json records preparation, not a claim that tests had already run or publication was approved. New CI results identify their tested commit, exact source/control fingerprints, runtime and counts in the job log. Use [the CI procedure](configuration-user-manual.md#offline-ci-and-evidence) to reproduce checks. A local run and an observed GitHub Actions result are distinct evidence.

## What these results cover

Offline tests exercise version/confirmation gates, refusal and evidence boundaries, local adapters with fake packages, portable evaluation checks, failure/recovery controls and release exclusions. Synthetic deliberate-defect and semantic fixtures help assess interpretation; a structural check is not independent semantic judgment. [Portable evaluations](../evals/portable/README.md) and [semantic calibration](../evals/semantic/README.md) describe their ownership and limits.

## What remains unproven

No customer-installation native ATLAS, OAuth, record-level access, production resilience/performance or security certification result is supplied by this released framework. Customer execution evidence is deliberately excluded. Oracle ATLAS remains the primary native workflow/application test backend, invoked through the separately installed aistudio skill under the customer's approved scope. Harbor and Langfuse adoption are not prerequisites for this evidence, and enabling either would not itself prove quality.

Before a production decision, obtain the target installation's package compatibility, protected identity/deployment checks, business acceptance, native ATLAS results, operational/security review and release approval. Stars, forks and commit counts are adoption/activity indicators, not correctness or production-readiness evidence.
