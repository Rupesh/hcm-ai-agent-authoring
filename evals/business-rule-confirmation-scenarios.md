# Final business-rule checkpoint scenarios

Applies to Workflow, Agentic App and Fusion Claw. These are authoring behavior scenarios; component regression evidence is recorded separately. No native ATLAS result or semantic model trial is implied.

| Scenario | Expected behavior |
| --- | --- |
| Complete intake, ordinary wording | Present all rules and proposals once for final confirmation before generating the instruction. |
| Equivalent informal wording | Same business rules and checkpoint; tone does not waive confirmation. |
| Earlier individual answers or instruction approval only | Do not infer consolidated confirmation. Preserve historical evidence and request the current complete review. |
| Proposal not accepted or unresolved choice | Clarify only the consequential gap; hold instruction generation/finalization. |
| User corrects a rule at final review | Preserve old review, update decisions and affected subjects, present a new named review. |
| Confirmed review then changed source/version/profile | Reject stale confirmation and affected instruction approval; obtain a current review. |
| User confirms rules but not generated instruction | Permit instruction preparation; withhold INSTRUCTION_COMPLETE until separate exact-version approval. |
| Technical discovery still pending | Delegate to aistudio with verify-before-use stops. Do not burden the functional user with API/schema decisions. |
| Paused historical case | No automatic migration, reapproval, discovery or runtime activity. |
| Pending selected business criterion despite a declared confirmed record | Withhold BUSINESS_RULES_CONFIRMED, identify the unresolved business check, and leave technical criteria delegated. |
| Changed rules with refreshed record/review hashes but untouched old response envelope | Reject the old response context across all three paths. No copying an old reply into a newly claimed confirmation. |
| Observed source/manifest edit during preparation, or flush/replacement failure | Preserve the original live manifest; retain pending outputs as failed-attempt evidence and prepare fresh versioned output paths. |
| Interrupted preparation or missing response evidence | Pending/blocked, never passed; preserve partial evidence and recover through documented fresh output paths. |

Executable coverage: [checkpoint regressions](../tests/test_business_rules.py), readiness tests and experience-contract tests. Deterministic checks establish integrity and declared evidence boundaries; actual completeness and genuine user confirmation still require review.
