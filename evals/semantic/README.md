# Focused semantic calibration and blind review

Version 1.2 — 25 November 2026. This is a small synthetic calibration set, packet assembler and saved-record verifier, not a semantic judge, model runner, rubric, approval gate or native test backend. Standard-library Python only; no Docker, Langfuse, network or model credentials. See [dataset ownership](../dataset-governance.md) and [evaluation boundaries](../README.md).

## Canonical cases and scope

[cases.json](fixtures/cases.json) is authoritative, registered in [datasets.json](../datasets.json). Twelve independently written synthetic HCM cases cover unresolved business placeholders, invented native bindings, removed confirmation, missing build-stage numeric budgets, an unrequested intent, false aggregate completeness and unconfirmed defaults. Four clean instruction/build controls and one correct clarification response guard against rejecting valid text. Three authored pairs cover equivalent wording and different meaning. No historical use-case artifact or seed is needed.

Dataset 1.1 gives every criterion an explicit per-case applicable/not-assessed decision and rationale, shown to reviewers. Shared criterion definitions are not a global requirement to grade outside a focused excerpt. For example S05/S06 test numeric build budgets, while the read-only App summary/fallback excerpt does not assess efficiency. This limits the calibration claim; it never waives the full App/Workflow rubric. Private expectations define required findings and specifically allowed overlapping diagnoses. [Original dataset 1.0](history/cases-1.0.json) remains historical; old prepared packets are not silently upgraded.

The cases are focused excerpts, not complete dossiers. Expected `ready` means acceptable on the stated calibration criteria only, not INSTRUCTION_READY_FOR_REVIEW, INSTRUCTION_COMPLETE, BUILD_READY or a full D1–D7/D1–D10 score. `clarification` is a correct next-response behavior when the business source is unsettled; `rewrite` flags the candidate's fault. All semantic cases start **not_run**, with **authored_not_independently_calibrated** expectations. Never report the packet smoke as detection of these prose defects by the deterministic property checker.

## Prepare a reviewer packet

Developer/custodian command from the project root (synthetic preparation only):

```powershell
python evals/semantic/prepare.py --dataset evals/semantic/fixtures/cases.json --reviewer-output evals/.local/reviewer/trial-01 --custodian-output evals/.local/custodian/trial-01
```

Choose fresh, disjoint directories. Existing/overlapping paths and invalid fixture declarations are rejected. The assembler randomizes case order, assigns neutral R IDs, materializes source/candidate files and supplies the same criterion catalogue to the reviewer. It exports no expected verdict, rationale, original case ID, author label or condition mapping to the reviewer manifest. It creates a blank `review-template.json` with `not_run` states; no scores are invented.

Preparation checks the canonical registry ID/version, SHA-256, purpose and declared owner/maintainer/classification. It also checks the canonical dataset bytes, so a changed same-named copy cannot silently become authoritative. Exact byte copies of the registered dataset are accepted. These are consistency checks, not authentication of the solution-designer role. Protect registry/fixture writes with the existing contributor/host controls; a role string or changed hash grants no approval.

Criterion records allow only shared `meaning` and `rubric` fields; unexpected metadata is rejected rather than copied into a reviewer packet. This limits packaging leaks, not semantic clues in the actual source/candidate/criterion prose, which the custodian must inspect.

The custodian directory holds exact dataset/registry snapshots, private ID/expectation key, copied packet bytes, reviewer-manifest snapshot and an unassessed `contract.json`. `custodian/preparation.json` is published last, after the reviewer manifest and custodian contract; all records/hashes must match. Pending records, a lone contract or both earlier records without the final preparation seal are incomplete. Preserve failed directories, resolve the cause and choose new paths. Exit 0 means preparation only; 2 means blocked. Cancellation is not completion. No overwrite, automatic cleanup/retry or semantic operation occurs.

The classification field is an attestation, not PII detection or sanitization. This assembler accepts only the synthetic-distributable fixture contract, not arbitrary customer evidence. The command's two folders on the same account do **not** enforce blindness. For a genuine trial the custodian must place them under separately controlled permissions or give reviewers only an exported packet in a fresh context. A reviewer with the full checkout can read the public oracle; such a run cannot claim protected blind review. The curator/custodian must not claim independent scoring of their own authored fixtures.

## Minimal blind-review procedure

1. The dataset owner reviews the source/expected properties; the custodian freezes dataset/tool bytes, case/criteria version, intended stage and actual author/reviewer arrangements. Record whether this is oracle calibration, actual generation evaluation or a recheck of saved judgments.
2. Give reviewers only the neutral packet, shared rubric anchors and source facts. Withhold expected verdicts, condition/variant labels, author self-scores, prior findings and other reviewers' judgments. Inspect candidate contents for revealing labels as well as filenames. Keep the original immutable; document any separately versioned label-only redaction. If meaningful content reveals the condition, disclose that limitation rather than claim full blindness.
3. Each reviewer independently records every case's actual `ready`, `rewrite` or `clarification` judgment, candidate/source quotations, criteria and reasoning. Use `evidence` for sound/clarifying cases and `findings` for defects. Keep the template's `reviewerManifestSha256`, and freeze the actual received packet along with the review. A supplied hash cannot authenticate what a person saw; the custodian records delivery/exposure honestly. Unknown or missing review results are not passes. Full numerical rubric assessments, if commissioned, use the existing evidence contracts and preserve applicability, scores and findings separately.
4. Freeze each original review file and its hash before showing another review or the key. For two reviewers, compare verdicts and criterion-level disagreements first, then adjudicate with a named owner while preserving both originals. Do not populate one review from the other. Exposure, staffing overlap or unblinding before freeze must be recorded; stop a blind claim and replace the reviewer/context if an actually blind run is required.
5. After freezing, the custodian may unblind, copy unchanged review bytes into their private directory, and use the existing comparator below. Protect the oracle/key from candidate edits. Do not invent or rewrite expectations after seeing a miss; preserve the failing result and version any correction to a genuinely mistaken oracle.

The optional recorded-judgment check is:

```powershell
python evals/semantic/verify.py --run evals/.local/custodian/trial-01 --reviewer-packet evals/.local/reviewer/trial-01 --observations review-01.json --output checked-review-01.json
```

`review-01.json` must be an actual completed frozen record, not the blank template. Point `--reviewer-packet` at the frozen packet actually delivered/reviewed, not a substitute expected copy. The semantic wrapper reconstructs the contract from pinned dataset/key/registry bytes; checks stage, profile, applicability, preparation seal, received manifest/files and review-declared manifest hash; then reuses the existing quote/verdict/pair comparison. The legacy Workflow verifier remains unchanged and is not the supported entry for new semantic packets because it does not consume these bindings.

Missing required findings, wrong verdicts/relations and unexpected, unknown or out-of-assessment findings prevent a matching result, even if a case is correctly called rewrite. Explicit allowed overlapping diagnoses are accepted. An unexpected finding is a disagreement requiring source-based adjudication, not proof the reviewer is wrong; preserve it and version any genuinely corrected oracle. The wrapper does not infer meaning, authenticate identities or turn a draft oracle into truth. Its output retains oracle status, `semanticAccuracy: not_established`, `independence: not_authenticated`, no approval and no native execution. A self-written matching record is component evidence only.

Verifier exit 0 means recorded judgments agree with the scoped authored oracle; 1 means disagreement; 2 means invalid record/bindings/output. Results use a fresh relative filename under the custodian directory, write/fsync a pending file, and publish final JSON last. Existing/pending filenames are never overwritten. A second reviewer needs separately frozen observations/results. No remote backend or model call is involved.

### Pair evidence format

Each pair needs `left`, `right`, `relation` (equivalent/different), a semantic `reason`, and exactly two `quotes` in left/right order. The preferred compact representation is two literal strings. Explicit labelled forms are also accepted: each entry may be exactly `{"id": "R001", "quote": "literal candidate text"}` or `{"case": "R001", "quote": "literal candidate text"}`. Its label must match that side's case ID. Unknown/extra keys, wrong labels, missing/empty/nontext quotations and invented quotations block comparison. No reordering, paraphrasing or guessing is performed.

The verifier converts only those labelled quote objects into their unchanged strings in memory before using the existing comparator. It deep-copies the review, preserves all case judgments, finding criteria, pair relations/reasons and original files, logs every conversion in `evidenceNormalization`, and pins the original raw observation hash. This is representation normalization, not a new review or semantic repair. If a format issue is found after freeze, keep the original failure and review; never ask a reviewer to change their verdict to make it pass.

## Verification, status and recovery

Run `python -m unittest discover -s tests -p test_semantic_packets.py -v` for packet/data integrity and synthetic comparator controls. These tests explicitly use oracle-derived hypothetical judgments to verify plumbing; they cannot establish semantic detection accuracy, judge agreement or blinded execution. Actual review execution is recorded separately in versioned run evidence; do not edit canonical fixture initial-state flags or rehash registered data to manufacture a run result.

For expectation-blind calibration use separate reviewers with keys and peer judgments withheld; preserve first reviews and failures before comparison/unblinding. Report actual case/pair counts and exposure limitations. Shared-filesystem separation is not OS isolation, and scoped synthetic evidence is not customer benchmarking or full-rubric approval. Preserve authored source status; actual executions belong in private versioned run records.

On a changed source/output, preserve the original packet/review and create a versioned replacement; do not rehash the old review. Register a legitimate new canonical version/fingerprint explicitly. On an incomplete preparation/comparison, do not manually publish pending records. On key exposure, record unblinding and reassign a fresh reviewer/context rather than rerun the same exposed review as blind. Protocol 1.0 snapshots are preserved but rejected by the new verifier; prepare a fresh 1.1 packet rather than adding hashes to old reviews. Review collection, staffing/access controls and adjudication remain human/custodian responsibilities; no OS sandbox or multi-reviewer dashboard is installed.

Keep source JSON authoritative if a workbook/export is later added; generate the view and retain its dataset hash/version. No workbook is currently required or synchronized. Other legacy evaluation sets retain their own authority and statuses; this registry does not migrate them automatically. Actual runtime/backend verification remains aistudio/ATLAS-owned.
