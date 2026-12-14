# FSCR customer configuration discovery and validation

Where the user selects guidance or setup checks at the optional intake checkpoint, use FSCR to support clarification with customer-specific Fusion setup facts before reviewing the build prompt. The intended flow is:

Business request -> FSCR-supported clarification -> authorized Fusion lookup/validation through FSCR -> reviewed instruction -> aistudio technical discovery and detailed build prompt -> review -> authorized Studio artifacts.

Working deployment assumption: FSCR and AI Studio packages are present as read-only repositories with OAuth already configured. Their supported tools may invoke Fusion services. Package files stay immutable; writable operational state and evidence use separate approved storage. This assumption does not claim that a live lookup has run or that every selected operation already supports an external writable workspace.

## Responsibilities

| Question type | Responsible source |
| --- | --- |
| What the workflow should do, which policy applies, what success means | Functional user or authoritative business policy |
| What is configured in this customer's Fusion environment | Supported FSCR workflow with environment-scoped evidence |
| Which objects/functions and artifact contracts support the build | Oracle Studio skill and supported discovery tools |
| Whether intended roles can actually access records or execute actions | Authorized environment tests with intended identities |

Read existing evidence first. A business answer establishes intent; a setup lookup establishes observed configuration. When they disagree, expose the difference for review. Do not redefine the requirement silently. A configured role or email address alone does not prove permitted disclosure or successful delivery.

## Routed lookup process

For “which business units are associated with this LDG?”, select the registered
[read-only organization discovery route](organization-discovery.md). It is a
solution-owned consumer of FSCR's generic REST client. It reads existing setup
without invoking the Legal Entity HCM Information maintenance task. That upstream
task's synchronization prerequisite still applies when that task is selected;
it is not a prerequisite imposed on all Fusion reads. Missing optional mappings
and incomplete visibility must be reported without inventing a BU list. Preserve
the last confirmed requirement until the user chooses its replacement.

1. Identify the setup fact needed and its affected requirement. State why it changes the design and whether current evidence already answers it.
2. Consult FSCR reference guidance locally. For actual implementation/configuration discovery, begin with its [implementation router](../../../Fusion-Setup-Configuration-Registry/router/implementation-router/SKILL.md), read its full current instructions, and follow the selected skills. Authentication guidance starts with [FSCR onboarding](../../../Fusion-Setup-Configuration-Registry/core/getting-started/onboarding/SKILL.md). Validation scope follows [the validation entry point](../../../Fusion-Setup-Configuration-Registry/knowledge/validation-rules/README.md).
3. Resolve target environment/release, configured authenticated identity, permitted read scope, selected workflow, required writable destinations, and declared checks. Reuse preconfigured OAuth and authorization already given for this scope; do not ask twice or make fresh credential setup a default intake question. Handle actual authentication/scope failures through the package's declared recovery route. An OAuth token enables access but does not supply a missing supported workflow.
4. Execute only declared read-only lookup/validation steps with the workflow's client and prerequisites. This authoring flow does not authorize setup changes, test transactions, loads, notifications, or environment mutations. A validation workflow with side effects needs separate scope and its own gates.
5. Invoke declared FSCR tools from the read-only package as supported, directing required state, audit/diagnostics, usage records, and evidence to separate approved writable storage. Keep both package repositories unchanged. Verify supported workspace/configuration mechanisms per operation; if an operation requires writes under the immutable package and cannot redirect them, report that operation's compatibility gap. Do not create a project in the package checkout or invent an unsupported override.
6. Bring back the minimal relevant findings and sanitized evidence references to the authoring specification. Record environment, release, selected skill/workflow and source version, retrieval time, identity/role scope, result/completeness, and freshness. Keep raw/customer-sensitive evidence untracked in approved storage; never put credentials in any project file.
7. Return to clarification only for unresolved business choices or conflicts. If a route is missing/unsupported, lookup fails, or evidence is incomplete, record the dependency, owner, and next action. Continue independent authoring; do not claim validation or use an undeclared fallback. A solution-owned adapter must have an explicit scope/contract, reuse FSCR transport and authentication, validate live metadata, and be tested before operational use. It must not execute or claim an upstream setup task while skipping that task's prerequisites.

## Independent execution modes

FSCR and Studio discovery can both be connected/read-only using preconfigured OAuth. Offline/reference-only remains available when a lookup is unnecessary or cannot run. Artifact build mode can independently remain local. FSCR setup evidence does not authorize Studio remote saves/tests, and Studio connectivity does not bypass FSCR routing. A prompt can remain provisional when a particular capability or writable destination is unresolved.

## Synthetic absence-score example: candidate setup questions

For a synthetic absence-score request, offer checks for the selected organization, configured absence types, approval semantics, work schedules, effective-date conventions and HR responsibility. These are candidate questions, not supported-route claims. The owner decides population, formula/window, threshold, trigger and notification behavior. Studio separately verifies runtime data and notification functions.

If no supported route can establish an episode-grouping or recipient rule, surface that gap. Do not infer it from sample code or replace it with a fabricated customer default.

## Early discovery timing

Use this integration during intake/clarification as soon as target scope permits, not only after a prompt has been drafted. Register setup/role/population/recipient facts in the use-case readiness manifest under [the readiness contract](../../authoring/readiness.md). A declared skill or authenticated session does not clear a criterion without the relevant result. Missing technical evidence remains an aistudio/builder obligation with verify-before-use stops; it does not block a complete business instruction or become an API question for the functional user.


## HCM retrieval metadata verification

For an explicit request to verify workforce/absence retrieval interfaces, use the narrowly scoped [HCM retrieval verification operation](hcm-retrieval-verification.md). It selects FSCR's standard Core client for three GET resource describes only, with central properties and external evidence. It does not enumerate employee rows, complete a setup task or extend the organization-discovery adapter. Studio bindings and runtime completeness remain separate checks.


Instruction-stage completion does not require exhaustive FSCR endpoint/schema investigation. Consult configuration only where it resolves a business ambiguity; leave Studio retrieval bindings and function creation to aistudio. The optional HCM retrieval-metadata reference is retained for explicitly authorized pre-handoff technical verification only, not standard intake. After INSTRUCTION_COMPLETE, use aistudio and do not invoke this FSCR operation.

## Enforced solution-owned entry point

The organization-discovery adapter checks the case stage, discovery mode and current instruction handoff through core/builder_controls.py before constructing FSCR transport. Post-handoff requests and reference-only discovery fail locally. This protects this adapter; it does not intercept arbitrary direct package commands. The coordinator must use supported routes and keep all other FSCR operations within pre-handoff authoring.

## User-controlled intake checkpoint

Apply [the checkpoint contract](../../authoring/fscr-configuration-checkpoint.md) before using FSCR guidance or connected discovery for a new intake. Explicitly invite customer setup questions with relevant examples. The user may skip both skills and checks, select guidance only, or request specific setup checks; do not infer consent from silence or repeat a current decision on resume. An already explicit scoped check request need not be reapproved at this checkpoint. Retain actual offer/answer and outcomes in case-local evidence; a declared capability is not a lookup result. Pending/declined choices prohibit new FSCR use for that intake, while ordinary authoring continues. Existing supported operation routing, permissions and post-handoff restrictions still apply. The evidence assessor does not intercept arbitrary package calls; the coordinator must honor the choice.

An initial explicit refusal is an existing user_declined disposition, not an unanswered offer; honor it without asking again. Reuse suitable dated facts without manufacturing a new connected check. Keep current activity separate from historical observation provenance.
