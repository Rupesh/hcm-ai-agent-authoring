# Generic artifact instruction

Profile: <infer from business outcome using the registry>. Builder route: <assigned internally; do not ask the functional user for a tool choice>. Current requirements/specification: <versions>. Stage: instruction review; no build/execution approval implied.

## Business outcome and acceptance

<Complete business purpose, users/audience, permitted population, inputs/outputs, allowed actions, rules/mappings/measures/events, exclusions, privacy, success and empty/partial/error/recovery outcomes. Use stable REQ IDs. Include profile-specific business decisions; no unresolved critical business placeholders in a prepared instruction.>

## Builder task

Use the assigned supported domain route to discover technical capabilities and prepare the implementation plan or build prompt. Own schemas, physical mappings, interfaces, queries, functions, credentials and implementation choices. Verify supported capabilities/access before use. If required tooling is unavailable, report a builder dependency without inventing support or making the functional user inspect technical details. Ask only when a real limitation changes business behavior. Respect the route's own creation/approval rules.

## Acceptance scenarios and handoff

<Observable normal, missing-information, scope/access-boundary and dependency-failure cases mapped to every requirement; profile-specific boundary/reconciliation cases. All authored cases start not run.>

Return a plain-language summary, technical plan/build prompt, requirement/test coverage and builder-owned dependencies. Stop at BUILD_PLAN_READY_FOR_REVIEW before artifact creation. Keep read-only reference packages unchanged and writable output in the owning project. Execution, notifications, remote saves, tests and release retain independent scope. Instruction approval does not prove build support or permission. For workflows use the specialized workflow-build-prompt.md template as well.
