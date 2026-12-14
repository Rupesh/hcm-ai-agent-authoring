# Bounded builder investigation

Apply after an instruction handoff to any assigned builder. Keep one coordinator and the existing instruction/build approval gates. This protocol is reusable for workflow, application, conversion, reporting and integration authoring; it does not add executable backends for unsupported profiles.

## Prove the smallest dependency first

Before expanding a generated artifact, the builder identifies uncertain runtime contracts and uses the smallest permitted compatibility check. For Studio these can include CODE producer/consumer values, JOB state, caller identity, loop convergence, business-object envelopes and paging. Check only contracts the design needs. Static validation and mocked tests do not establish native runtime compatibility. Real employee reads, saves and notifications require their existing authorization; compatibility work cannot unlock them implicitly.

Reuse evidence matching the package revision, relevant artifact fingerprint, environment and scope. Recheck when those inputs change or the next decision needs stronger evidence. Keep raw records private. Do not rediscover settled customer setup or invoke FSCR after INSTRUCTION_COMPLETE for Studio work.

## Limit investigation at one boundary

Record each actual attempt with its kind, result, evidence and side effects. After an initial failure, allow at most one focused diagnostic cycle and one evidence-backed repair/verification cycle. Stop automatic investigation if that repair fails or the same boundary has three failed attempts. A preflight that prevented execution is not a runtime failure or pass. Do not split the same failure into renamed boundaries to reset the limit.

Produce a technical blocker receipt: affected boundary, package/artifact versions, expected versus observed behavior, minimal sanitized reproduction, attempts/evidence, side-effect status, owner and next action. Classify an upstream defect only when evidence establishes it. Do not accumulate speculative case-specific workarounds or weaken identity, access, paging or delivery checks to get a pass.

Resume through a new investigation linked to the blocked one only when material new evidence, a changed dependency or an owner-provided correction supports a concrete next action. Elapsed time or repeated approval alone does not resolve the failure. Existing authorization persists within its scope; a new business review is needed only for changed intended behavior.

Any possible or confirmed protected side effect takes precedence: reconcile before another attempt. Email failure or uncertain delivery never triggers automatic resend. A successful observation grants no permission and does not prove complete acceptance coverage.

## Durable feedback without pilot bureaucracy

For each consequential finding, separate reusable learning from fixture-specific facts. Record the reusable rule, implementation location, regression/evaluation evidence, documentation and known limits. Promote only evidence-supported changes; do not copy employee data, seeded implementation or unverified platform assumptions into reusable guidance. This is a reviewed feedback loop, not autonomous self-modification.

The offline [attempt assessor](../core/builder_investigation.py) checks one boundary ledger. Required fields are builderRoute, artifactProfile, boundaryId and attempts. Each attempt has a unique id, kind (initial/diagnostic/repair/preflight), outcome (pass/fail/blocked/not_run), nonempty evidenceRefs and explicit sideEffectState (none/possible/confirmed). It reports observed_pass, bounded_triage, needs_evidence, blocked or reconcile. Invalid input fails closed. References are declarations: the coordinator must inspect the evidence. The attempt helper does not authenticate approval. The managed aistudio launcher now invokes core/builder_controls.py before changes/runs, requiring current instruction handoff and a case-local builder-control.json index. Each registered ledger has a case-relative path and SHA-256. A missing/malformed index, changed ledger, missing/escaping evidence, incompatible profile/mode, duplicate boundary or stopped assessment blocks before settings/native invocation. Help, metadata inspection, local workflow/BO validation and authenticate/whoami remain available; existing access authorization still applies. The solution-owned FSCR adapter rejects post-handoff discovery and reference-only mode before transport. Direct upstream calls are not intercepted and must not bypass these routes.

Copy the starter builder-control.json into a new case. Its initially empty investigations list declares no active investigations. Managed native calls now record starts, normalized outcomes and failure ledgers automatically through [native outcome recording](native-outcomes.md). Preflight consumes that journal independently of the manual index, including incomplete invocations. The adapter recognizes assessed result envelopes/test summaries; unknown output fails closed. The manual index remains for historical, externally established or explicitly classified investigations. Retain stopped ledgers/evidence. Automatic records require an appended, evidence-pinned technical reconciliation; they cannot be cleared through an index change. A technical owner can register a linked successor for a manual investigation only with material new evidence and an explained index change; this remains reviewed coordinator work, not an authenticated recovery service. Do not silently delete a stop or replace it with a renamed boundary.

Record effort as attempt counts and repeated discovery where available. Report token/cost figures only from actual telemetry; do not invent savings or add telemetry collection to this pilot.
