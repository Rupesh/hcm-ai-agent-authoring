# Authoring and component evaluations

Oracle ATLAS through aistudio remains primary for built workflow/application tests. Local code tests, saved authoring-record comparisons and actual independent semantic trials provide different evidence; none grants business approval or native-operation permission.

- [Intake scenarios](intake-scenarios.md), [Workflow rubric scenarios](workflow-instruction-rubric-scenarios.md) and [App scenarios](agentic-app-rubric-scenarios.md) define authoring challenges.
- [FSCR checkpoint scenarios](fscr-intake-scenarios.md) cover refusal, guidance-only choices and consent without requiring Fusion calls.
- [Final business-rule scenarios](business-rule-confirmation-scenarios.md) cover current confirmation and approval boundaries.
- [Dataset governance](dataset-governance.md), [semantic controls](semantic/README.md) and [portable checks](portable/README.md) support versioned fixtures, blind-review preparation and Docker-free saved-output comparisons.
- [Experience record checking](experience/README.md), [Workflow comparison](workflow/README.md) and [optional Harbor smoke](harbor/README.md) are development tools, not runtime dependencies.

Run `python -m unittest discover -s tests` from the framework root. Tests use synthetic fixtures and fake native/package processes. The [fixture inventory](../tests/fixtures/README.md) identifies promoted frozen inputs; it is not a new semantic or runtime trial. No original internal run directories, private customer projects or package installations are required.

Preserve actual responses, expected/observed results, source versions, failures and reviewer exposure/method in private versioned runs. Shared-filesystem separation is not OS isolation; a checker matching declared judgments cannot infer meaning or authenticate the reviewer. Scenarios are authored until actually executed; report native gaps blocked/deferred/not-run. Do not rerun a business operation to attach judging. No Langfuse hosting or remote export is enabled.
