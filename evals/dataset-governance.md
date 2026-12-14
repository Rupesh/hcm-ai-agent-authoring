# Authoring dataset ownership and evidence handling

Version 1.1 — 25 November 2026. Applies to the portable/semantic enhancement; historical scenario suites keep their own source records until explicitly migrated. No Workbook-to-JSON synchronization is claimed or installed.

## Authority and responsibilities

The [dataset registry](datasets.json) identifies each canonical dataset file, version, purpose and accountable owner role. Versioned JSON is authoritative for these datasets. A spreadsheet, reviewer packet, report, snapshot or future dashboard is a derived view; do not edit one to redefine expected results. The deterministic tool smoke and semantic calibration set have distinct purposes and are not duplicate versions of one benchmark.

Registry 1.1 pins SHA-256 fingerprints. The semantic preparer now consumes its registration and canonical bytes before writing packets; the semantic saved-record verifier checks the frozen registry/dataset against the reconstructed packet. This enforces consistency, not contributor identity or approval. Protect canonical registry/file writes through existing host/contributor controls. Old unpinned registrations/prepared packets remain historical and are not silently trusted by the new semantic route. The portable property checker retains its original dataset-hash route; this does not claim a new registry gate for all legacy tooling.

| Responsibility | Accountable role | Required evidence |
| --- | --- | --- |
| Dataset purpose, expected business meaning and consequential changes | Solution designer (dataset owner) | Versioned source, rationale, review disposition and approved baseline when actually granted |
| Fixture, packet tool, regression and documentation maintenance | Evaluation maintainer, delegated by solution designer | Actual file changes, test evidence and known limitations |
| Held-out expectations, random labels, reviewer access and unblinding | Evaluation custodian separate from assigned reviewers | Packet/input hashes, private key, actual access arrangement and frozen reviews |
| Semantic scoring and challenges | HCM/domain reviewer(s) who did not author the assigned candidate | Candidate/source quotations, criterion, reason and actual reviewer identity/provenance |
| Customer evidence location, retention, permissions and egress validation | Customer security/platform operations | Approved storage/access policy and observed checks within a defined deployment/test scope |

These roles assign responsibilities, not authenticated identities. A customer must nominate actual people/accounts before an operational trial. No maintainer, custodian or security administrator is claimed to be enrolled by this document. If independent staffing/access is unavailable, keep the run blocked or explicitly nonblind/self-reviewed; do not invent independence. Dataset ownership does not grant the ability to change protected HCM scope policy or release permissions.

Canonical semantic fixtures retain authored/not-run metadata as source provenance. Actual executions and challenges belong in separately versioned private run records. Retain initial reviews, peer/key exposure declarations and failures before comparison. Scoped synthetic judgments do not make an oracle infallible or establish customer-wide accuracy; component tests remain separate evidence.

## Version and review procedure

1. Preserve original request, consequential clarifications and the intended evaluation stage in the canonical JSON. Define expected behavior before collecting the output under test. For mutations, retain the clean source and describe the deliberate change in the custodian-only expectation.
2. Keep stable case IDs; version changed source facts, candidate bytes, criteria and oracle interpretations. Preserve prior inputs, expectations, reviews and failures. Update the registry version/path when promoting a new dataset version; existing runs retain byte-pinned snapshots.
3. Separate semantic faults from deterministic format checks. A literal keyword is not proof of an invented intent, a write-control omission or an unsupported business object. Score actual prose against sources; apply stage-specific numeric-budget obligations. Record per-case applicability/N/A reasons for the focused calibration rather than letting the whole shared catalogue imply a full rubric pass. Required and explicitly acceptable overlapping diagnoses belong in the private oracle. Unexpected findings require adjudication and cannot be ignored just because the expected defect was also reported.
4. Follow [the blind-review procedure](semantic/README.md). Record reviewer disagreements before adjudication/unblinding. Do not relabel an exposed review as blind or edit expectations to erase a missed defect.
5. Keep case-level failures and missing execution visible. No aggregate score authorizes instruction/build approval, connected calls or publication. Existing full Workflow/App rubrics and exact-version approvals still apply independently.

## Privacy and distribution

Only explicitly reviewed synthetic or approved sanitized fixtures/evidence belong in committed `evals/` folders. Never commit real instruction text containing customer configuration, organization details, employee data, tenant identifiers, credentials, tool transcripts or raw customer responses. Customer-specific evaluations belong in approved private storage outside the checkout. If a non-sensitive disposable local workspace inside the checkout is necessary, `evals/.local/` is ignored; it is not approved confidential storage merely because Git ignores it.

Before promoting any run evidence, classify it and record a sanitization/release review. Avoid storing private source paths or reveal keys in distributable reports. `.gitignore` does not protect existing tracked files, prevent force-add, redact content, authenticate identities or replace filesystem permissions. Never copy credential stores or broaden package data access for evaluation. The synthetic semantic cases are independently written and do not use seeded exports or paused customer artifacts.

## Support and review triggers

Support covers documented standard-library tooling, fixture/record integrity and regression reproduction on tested targets. It excludes automatically deciding HCM policy, unrestricted semantic correctness, hosting Langfuse, customer security administration and unverified OS/runtime support. Record an actual maintainer assignment and target-host smoke results before customer support commitments.

Reassess after the first substantive authoring benchmark, a material false pass, a changed rubric/source contract, failed target-server validation, or recurring difficulty coordinating repeated/multiple-reviewer runs. Collect actual effort/failure data before choosing numeric workload thresholds. A suitable supported non-container Langfuse deployment is a separate reconsideration trigger, not permission to adopt it.

A pilot comparison of model-generated instructions should predeclare repeated fresh authoring trials (three per selected case/condition is a starting proposal), preserve each result and report case-level spread/failures. Rechecking one saved output is not another trial. No repeated trial or spread aggregation has been executed/implemented by this refinement. Missing observations stay missing, and a critical failure is never averaged away.
