# Grouped calculation acceptance scenarios

Apply when a reviewed workflow aggregates records or calculates a threshold-based result. The builder translates these scenarios into native tests; this document does not claim execution or provide a separate runner.

| Scenario | Required result |
| --- | --- |
| Known score | Three eligible episodes and six eligible working days yield 54 for the selected business group. |
| Separate assignments | Two assignments of the same person each with two episodes and four days produce 16 each; pooling them to produce 128 is a failure. |
| Explicit business identity | Output carries the verified person number, assignment number and selected absence type. Validate the associated stable IDs rather than assuming display labels are unique. |
| Conflicting type identity | Two source type IDs unexpectedly share the selected label within a group: flag the affected group as incomplete; do not silently pool or choose one ID. |
| Isolated failure | A known assignment has unverified duration; a sibling assignment independently produces 54. Retain only the verified qualifier and mark the overall check incomplete. |
| Unknown attribution | An absence cannot be attributed between assignments: mark all groups potentially affected by that ambiguity incomplete; do not duplicate or divide it arbitrarily. |
| Exact threshold | Two episodes and 12.5 days produce exactly 50 and qualify. A score below 50 must not be rounded into qualification. |
| No reliable result | Distinguish a complete zero-qualifier check from incomplete retrieval/calculation. Apply the reviewed message for each. |
| Deferred effects | With email deferred, assert zero email-node executions on success, partial-result and failure paths. Retain requester/recipient controls. |
| Diagnostic evidence | A diagnostic may successfully expose a failure while business acceptance remains failed. Require known-value assertions before reporting calculation acceptance. |
| Unfinished iteration stage | A loop exits while queued retrieval or duration work remains: fail the stage explicitly, retain its reason and do not produce an all-clear. A normal container exit is insufficient. |
| Unverified source closure | Calculation reaches a done label without verified complete source closure: reject completion. Preserve any earlier failure reason. |
| Bounded stage completion | At the declared pilot volume, all retrieval/attribution work and all calculation/source-check work finish, and known group scores match. This does not establish larger-volume capacity. |

Do not require the functional user to specify schemas or endpoints. Their decisions establish the grouping grain, business rules and expected outcomes; aistudio owns bindings, executable tests and runtime evidence. Keep actual customer data in the private case workspace, and preserve the source version and original failed reports.
