# Local artifact quality gate

Version 1.2 — assessed 2026-11-21 against the installed aistudio references and the user-observed Studio duplicate-name validation. This independent static check complements Oracle validation. It is neither an artifact generator nor a replacement validator. Both package repositories remain read-only. Functional users review business behavior; the builder owns these technical checks.

## Stages

1. **Design:** identify required inputs, explicit branches, error handling, loop state/stopping behavior, output contracts, dependencies and acceptance paths before assembly. Verify unfamiliar features against the installed skill.
2. **Local build:** mutate through supported commands, normalize, then use the managed launcher for `validate-workflow` and `validate-bo`. The gate runs before preparing settings or invoking the native CLI. Inspect native `result.ok`/`errorCount` as well as process status.
3. **Before save:** the same gate covers `do-save-workflow` and `do-save-bo`. Failure returns exit 2 and `LOCAL_ARTIFACT_QUALITY_FAILED`, without native invocation. No bypass flag is provided.
4. **After save:** successful native saves are checked again against their normalized local source. Failure returns exit 2 with `POST_SAVE_QUALITY_FAILED` and `remoteSaveMayHaveSucceeded:true` on stderr, and the automatic native journal persists the failure and a possibly committed save before return. Preserve native stdout and reconcile through supported remote readback before considering another write. Never retry or roll back automatically. Independently read back changed artifacts and confirm identities, contracts and source locks.
5. **Runtime:** execute only the authorized test scope, preserving source locks and expected assertions. Separate safe-path passes, blocked cases and unexecuted cases from calculation, access and delivery evidence.

[run.py](run.py) is the managed entry point. Covered commands must select exactly one artifact of the expected kind inside the selected Studio workspace. Help passes through. Direct invocation bypasses this solution-owned check and must not be used for covered validation/save operations. The launcher additionally applies the registered investigation and instruction-handoff controls before changes/runs, as described in ../builder-investigation.md. Local validation can still diagnose a stopped build. No sandbox or package-wide interception is claimed.

## Coverage and regressions

[node-contracts.json](node-contracts.json) declares START, END, RETURN, LLM, CODE, SWITCH, CONDITION, WHILE, LOOP, SET_FIELDS, BO_FUNCTION, EMAIL and the ORA_USER_SESSION_TOOL variant of TOOL. The [offline regressions](../../tests/test_aistudio_quality.py) cover positive and negative cases:

| Family | Checks |
| --- | --- |
| Required configuration | Missing/blank/non-string inputs, WHILE with SWITCH inputs, LLM prompt and EMAIL fields |
| Identity and wiring | Duplicate IDs/codes, workflow-wide display names across nested scopes, scoped roots/container boundaries, dangling normal/error edges, convergence, terminal edges, disconnected nodes and explicit graph cycles |
| Variables and loops | Undeclared reads/writes, scope/type/schema declarations, unsupported defaults, loop mode/collection and missing condition-state writer |
| Outputs and code | Schema JSON/types, CODE result/timeout/error wrapper and return type, producer/declared field references, JavaScript compile failure/unavailable compiler |
| Business objects | Metadata/functions/examples, parameter descriptions/types, placeholder definitions and local function/input bindings |
| Integrity and coverage | Malformed source/registry, duplicate JSON properties, unknown types and unassessed variants |
| Launcher | Workspace escape, file selection, failure before settings/native invocation, help passthrough, post-save possible committed save without retry |

Configured Node compiles JavaScript without invoking function bodies. No employee-data function is executed. Standalone assessment may omit compilation and reports `javascriptSyntax:not_run`; the managed launcher supplies Node.

Unknown types/variants block as unassessed, which means missing coverage rather than unsupported Oracle functionality. Extend contracts after inspecting installed feature references, adding positive/negative regressions and versioned evidence, and updating this document and the manual. Applications, conversions, reporting and integrations do not yet have equivalent coverage here; their builders must define and verify profile-specific contracts before claiming a gate pass.

## Limits and feedback

Version 1.2 rejects duplicate explicit nonblank executable-node display names across the entire workflow, not only within one nested pipeline. The local comparison trims surrounding whitespace and folds case conservatively; this normalization is a project prevention policy, not a claim about every Oracle release's comparison algorithm. Structural START/END/ADD labels are excluded. Missing display names retain the prior contract rather than introducing an unrelated required-field rule. A display-name repair must preserve workflow/node codes, IDs and references. Five synthetic regressions cover same-scope and cross-scope duplicates, normalization, distinct names and structural labels.

This bounded static subset does not prove expression semantics, deeper JSON Schema validity, dataflow/dominance, branch feasibility, loop termination, complete paging, calculations, permissions, employee-data safety, delivery or every Oracle build rule. External BOs without local contracts produce an explicit warning and remain subject to native discovery. A body writer does not prove termination. A file can change between check and use; local and remote writes are not atomic together.

For each defect, preserve failing source/native diagnostics, identify the missing contract, add a minimal synthetic regression, repair through supported commands, rerun affected checks and retain before/after evidence. Update coverage and the manual. Do not change approved behavior, source locks or expected tests to pass. New failure patterns become reviewed checks; no production self-modification is introduced.

Keep component regression evidence and native workflow runtime evidence separate. No private case artifact or prior runtime result is a required distributed input.


## Reader activation requires separate connected evidence

A field appearing in an output schema does not establish that it is queryable. Before activating an employee-data reader, the builder must establish its supported scope filters and population semantics, and—when data access is authorized—run a bounded, minimally projected read probe through aistudio. Check filter acceptance, actual returned scope/identity, paging, dated coverage and missing/empty/error behavior. Without authorization or required evidence, keep activation unverified; this does not block completion of an otherwise complete business instruction.

Preserve rejected filter probes, alternative-route results, empty responses and complete-population proof separately. An alternative successful reader does not repair a failed original reader or prove historical/secondary-assignment coverage. Synthetic fixtures and static quality passes never substitute for connected evidence.


The checker supports the assessed built-in user-session TOOL variant and canonical Content-Type/duplicate-header checks; unassessed variants remain blocked. Synthetic component coverage does not establish workflow runtime or delivery behavior.

Native mutation exit status is insufficient: inspect applied/skipped edge details. Verify branch labels and nested-loop convergence through installed contracts and native normalization. Preserve native example indexing and remove only generated blank slots, retaining actual response provenance. Do not infer runtime success from a local repair.
