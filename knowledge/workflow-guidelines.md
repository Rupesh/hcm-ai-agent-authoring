# Reusable guidelines from internal workflow study

The project owner has designated supplied seeded workflows as initial learning material only. They are not distributable components, implementation templates, or runtime dependencies of this solution. "Learning" here means inspecting examples and writing general guidance; no model training or fine-tuning has been performed.

## General principles to carry forward

These independently worded guidelines capture lessons from the initial inspections. They describe design questions and checks, not proof of supported Oracle behavior or a complete extraction of every seed detail.

| Area | Reusable guideline | Authoring implication |
| --- | --- | --- |
| Workflow boundary | Decide whether the target is standalone or supports an application | Include screens, app stages, navigation, and communications only when requested |
| Population | Define whose records are in scope and how the current user relates to them | Clarify direct reports, hierarchy, or assigned HR population; test allowed and excluded cases |
| Identity ambiguity | Resolve ambiguous people and assignments before dependent actions | Specify clarification or selection rather than silently taking a first match |
| Metrics | Define formula, units, aggregation key, filters, and date boundaries | Distinguish people from assignments; ask policy questions before choosing calculation defaults |
| Missing information | Distinguish no records, incomplete inputs, insufficient evidence, access denial, and technical failure | Give each condition an appropriate outcome and avoid fabricated results |
| Transactions | Separate reading, proposing, confirming, submitting, and final business approval | State the exact intended side effects and observable outcome at each stage |
| Confirmations | Bind confirmation to a specific target and proposed change | Define rejection, correction, and cancellation behavior and test it |
| Guidance | Distinguish recorded evidence, descriptive observations, and decisions | State permitted interpretation and retain human discretion where required |
| Dependencies | Trace what downstream capabilities can read or change | A read-only description alone cannot establish that every reachable operation is read-only |
| Presentation | Keep user-visible outputs understandable and grounded | Specify needed information without exposing implementation identifiers |
| Verification | Treat local definitions and prompts as design evidence | Verify real functions, access enforcement, and runtime outcomes separately |

## Extracting additional lessons

When inspecting an internal example, identify the general problem it solves, describe the principle in original language, and create a synthetic acceptance scenario. Mark it as an observed design pattern until independently supported. Keep proprietary prompt wording, source code, identifiers, package dependencies, and customer data out of reusable guidance. Preserve detailed internal provenance separately if needed; it must not become an operational lookup required by the released framework.

Use public product documentation, approved customer policy, and authorized environment discovery to establish actual requirements and supported implementation. If a seed appears to contain a necessary special behavior that cannot be independently established, record a gap instead of copying it into the solution.

## Distribution boundary

Keep supplied archives and extracted copies unchanged under `references/internal/` for internal study. This path and active `project/` workspaces are ignored by Git and excluded by archive attributes as preventive measures. These controls do not remove already tracked files and do not govern arbitrary ZIP tools or deployment systems.

Before a release, review the complete staged/package inventory, exclude all internal seed exports and extracted contents wherever located, and check that no released file requires their paths. Build from an explicit reviewed inventory rather than copying the whole development folder. Document any other third-party components and their licenses separately; this restriction does not remove the intended Oracle CLI dependency.

Run the seed-independent intake evaluation in [the scenario set](../evals/intake-scenarios.md). Passing requires a fresh context without the internal ZIPs or their extracted contents. Historical study notes may refer to them internally, but cannot be a prerequisite for the released process.
