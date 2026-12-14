# Automatic native outcome recording

The managed aistudio launcher uses [core/native_outcomes.py](../core/native_outcomes.py) around every actual native invocation. It is a standard-library local journal and result adapter, not another agent, remote client or retry service. It uses the existing ignored case Studio workspace. No upstream package changes or new configuration are required.

## Recording and automatic enforcement

1. Check existing approval, mode, manual investigations and automatic journal stops.
2. Acquire the workspace execution lock and repeat preflight under that lock.
3. Publish and flush `.hcm-native-outcomes/<attempt-id>/started.json` before spawning the native process.
4. Stream stdout/stderr to the existing caller. Inspect at most 1 MiB of characters per stream in memory; do not persist response bodies, command arguments, credentials or employee values in the journal.
5. Publish `outcome.json` with operation, timestamps, duration, exit code, normalized outcome, side-effect state and starting-record fingerprint. If required, embed its failure ledger in this same atomic record. This avoids a gap between writing an outcome and registering a separate index entry.
6. Future managed preflights scan automatic records independently of builder-control.json. Missing terminal records, corrupt records and uncertain results stop changes/runs. Three recorded failures at the same case/operation reach the investigation limit. Renaming a test or changing argument wording does not reset the operation boundary.

Only framed native JSON envelopes (after assessed authentication log lines) and the installed native Workflow Test summary are assessed. Human previews containing JSON snippets are not accepted as native envelopes. Control-field types, failure counters, contradictory summaries and nonterminal runtime states are checked conservatively. Explicit failure overrides process exit zero or an outer success flag. Skipped mutations, malformed/duplicate-key control JSON and unrecognized or oversized output remain unconfirmed. Traversal is limited to control/result containers; business `payload` content is not treated as a result instruction. This bounded adapter does not understand every future CLI format; unsupported formats require technical assessment.

Normalized states are pass, fail, blocked, process_completed and continuation_required. Pass describes the native operation only, not complete workflow acceptance. Help/auth output can establish process completion without semantic success. The documented needs-model-test-data handback is a continuation, not a completed test or an invented failure. Required continuations remain the installed skill's responsibility.

Non-passing outcomes automatically include a failure ledger. Runtime calls also include a ledger even after a native pass, because emails or other protected effects may need reconciliation. Failed/unclear writes are conservatively possible side effects; successful remote saves are recorded as confirmed saves, not delivery/publication evidence. Post-save quality failure is journaled as a failure with a possibly committed save. Nothing is resent, retried or rolled back automatically.

All changing commands consume automatic stops. After confirmed local shutdown, metadata reads consume stops for their own operation, so a different readback can support diagnosis while the failed read cannot repeat indefinitely. Help, authentication and local validation remain subject to local-execution safety: no native command starts with an unfinished, invalid or locally unconfirmed journal record. Stored success records receive the same required-field/version/type and exit-code consistency validation as failures. The exclusive execution lock prevents concurrent native calls; a stale lock requires technical recovery.

## Technical reconciliation

Records are never silently cleared by later success or an empty manual index. Reconciliation acquires the same exclusive execution mutex for its entire transaction; a check of lock existence alone is insufficient. A technical owner supplies independent case-local evidence and appends `resolution.json`, pinning both evidence and the original outcome. The original failure stays intact. Changed evidence makes the resolution invalid. This is an explicit review declaration, not authenticated authorization or proof the evidence is true.

The code assistant/admin can use the configured Python:

```text
core/native_outcomes.py reconcile --studio <case>/studio --attempt <attempt-id> --evidence <case-relative-evidence> --reviewer <technical-owner> --reason <technical-finding>
```

This local operation invokes no native command and grants no permission. A resolution does not clear a separate manual blocker or any later unresolved attempt. Keep reconciliation text free of secrets and employee details. Do not resolve merely to retry.

An accidentally reused evidence filename can invalidate an earlier resolution. Preserve the original resolution and outcome; never edit their hashes or delete them. After reviewing the corruption, original receipt and actual effects, a technical owner may use `amend-reconciliation` with a new independent case-local evidence file and an explicit reason. This appends one immutable `resolution-amendment.json`, pinning both the original resolution and replacement evidence. Changed original records or corrected evidence still stop preflight. The amendment requires the exclusive execution lock, does not rerun native work or clear other blockers, and cannot overwrite an earlier amendment. Use unique, exclusively created evidence paths per attempt and verify a report was freshly produced before associating it with a new run.

After interruption, the launcher performs bounded termination/exit confirmation, then kill/exit confirmation if needed, and bounded output-drain confirmation. It retains the execution lock when shutdown is unconfirmed. The recorded unconfirmed-local-process stop also survives removal of the lock directory; only evidence-pinned technical reconciliation can clear it. First establish that the original launcher/child and any remote operation have stopped or been reconciled. Preserve evidence. If its exclusive lock is orphaned, remove only that confirmed orphan lock directory through the local filesystem; never remove a live lock or discard the journal. The reconciliation helper can append an unconfirmed terminal outcome for a started-but-unfinished attempt before appending the reviewed resolution. Preserve abandoned `.pending` files as evidence before a technical owner repairs a failed local publication. No automated liveness or remote rollback is claimed.

## Limits

Recording and stop consumption no longer require coordinator registration. Technical reconciliation, command-specific authorization and interpretation of business correctness still need appropriate owners. Direct upstream calls or deliberate deletion/editing of local records are outside this managed-route safeguard; host access controls remain necessary. No telemetry service, background retry loop, deadline policy or employee-data collection was added. Interrupted remote work can outlive a terminated local process; its side effects remain unconfirmed until independently reconciled.

Tests: [native outcome regressions](../tests/test_native_outcomes.py) and [managed composition tests](../tests/test_managed_controls.py), using synthetic in-memory processes only.

Regression tests exercise recording, consumption, framing and failure stops using synthetic subprocesses. These are not customer operation or runtime results.

Preserve framing, child-exit confirmation, reconciliation locking and terminal-record validation controls. A source change needs fresh scoped regression evidence.

Successful component tests do not authenticate a reviewer, reconcile an actual business effect or authorize the next operation.
