# Architecture

![High-level logical architecture](images/hcm-ai-agent-authoring-architecture-v1.png)

[Full-size PNG](images/hcm-ai-agent-authoring-architecture-v1.png), 1536 × 1024 pixels. This is the canonical component, diagram and trust-boundary guide. The older architecture-diagram.md path remains a compatibility pointer.

HCM AI Agent authoring uses one business-facing Codex coordinator. Independently requested development review is assurance work, not a multi-agent product runtime. Human business-rule confirmation, instruction approval, build approval and effect authorization remain distinct. Hashes and declared evidence do not establish semantic truth or authenticated identity.

## Architecture diagram and legend

The first row captures business meaning: a user stays in one Codex conversation while the single coordinator routes, clarifies and records requirements/specification/tests. Business-rule confirmation and exact-version instruction approval are distinct human decisions. The handoff marker is INSTRUCTION_COMPLETE. Optional FSCR setup checks belong only to pre-handoff clarification; no technical fallback to FSCR is shown after handoff.

The second row begins only after that marker. Oracle's external aistudio skill and bundled CLI own authorized reuse-first technical discovery, detailed build planning and implementation. A separate build-plan approval precedes local Studio artifacts. Connected saves and native workflow/application execution use the target Fusion environment under their authorized scopes. Oracle ATLAS remains primary for built workflow/application testing. Publication has its own approval; an arrow denotes logical sequence, not authorization or automatic execution. Tests may require separately scoped setup prerequisites; the row is not a fixed CLI command sequence.

The profiles are Workflow, Agentic App and Fusion Claw, which is an outcome-enabled App profile. The picture does not claim a separate Claw runtime or proof that every profile's native capabilities have been validated in a customer environment.

## Component coverage and responsibilities

| Component | Placement and responsibility |
| --- | --- |
| Codex coordinator and router/ | Single coordinator in the authoring row |
| authoring/, knowledge/, SOUL.md | Guidance foundation |
| schemas/, templates/ | Contracts foundation |
| core/, scope, readiness, exact approvals | Controls foundation |
| evals/, tests/, Workflow/App rubrics | Assurance foundation; authoring/component evidence stays separate from native ATLAS results |
| project/ customer/use-case records | Private workspace foundation: versions, decisions and evidence; generated artifacts remain outside Oracle package roots |
| integrations/, managed journals, bounded recovery | Managed integrations foundation; declared adapters provide controls rather than replacing native authentication |
| External FSCR | Dashed optional setup callout; separately installed read-only package |
| External aistudio skill/CLI | Oracle builder card; separately installed read-only package |
| Fusion identity, record access and configured OAuth | Native environment boundary; actual access must be verified |
| Oracle Studio artifacts and ATLAS | Native build/test row; no competing test backend |
| docs/, references/, governance/ | Supporting documentation, reference strip and cross-cutting approval/evidence policies; these are not separate deployed services |
| Matt Pocock / Spec Kit / Harbor / Langfuse | Optional development strip: adapted practices, optional entry, local verifier only and not adopted respectively |

## Quality and limits

The selected version was checked for canonical naming, exact handoff marker, visible forward connectors, distinct approvals, native/optional boundaries and absence of private data or invented infrastructure. Earlier variants with ambiguous connectors were rejected. Colors are a visual aid; the labels and written contracts govern responsibility. This is a logical illustration, not an editable native Studio design, automatic security enforcement, deployment topology, HA/fault-tolerance guarantee or production certification. Target deployment and actual capability evidence remain separate.

The [generation record and final prompt](images/architecture-v1-generation-prompt.md) preserve the creation input for future revisions. Distribution uses an explicit imageAssets entry in the release inventory, binding the PNG hash/dimensions and a pinned written visual-review record. Only selected files are copied; no Oracle package or private customer content is included. These declarations record actual coordinator review but do not authenticate a reviewer or provide pixel-content privacy detection. Future changes require renewed review and new fingerprints, never blanket binary admission.

## Image provenance

The diagram was generated with the built-in image-generation tool and visually reviewed against the router, shared contracts and integration responsibilities. PNG SHA256: 4bbfb2a57f38c1cc83f3109f12a9bd9d1364f84474dcd1f3f1b83a4ddee1e18e. The decorative banner is an authoring metaphor; it does not describe deployment topology. Both images require explicit pinned visual-review entries in the release inventory.
