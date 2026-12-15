# Release-convention review: Socratic Thinking and HCM AI Agent authoring

Reviewed 15 December 2026. Reference: [Socratic Thinking v1.0.1](https://github.com/Rupesh/socratic-thinking/releases/tag/v1.0.1), annotated tag 937c0145176cb9a4395e2ac0c6b9f6ea0755245c pointing to f16b598be5f71e149205b5f5a988c663a0152fbf. The published release page was observed directly. Its current main README at 1683d6921fa9119e89b25d3973007baad3cc48db was inspected separately from the tagged snapshot. No source, skill, image or runtime reference was copied into this framework.

| Reference convention | HCM decision |
| --- | --- |
| Versioned ZIP and downloadable assets | Prepare an explicit-inventory framework ZIP with its own proposed 1.0.0 version; retain release authorization separately |
| SHA-256 values in release notes | Generate SHA256SUMS and a bundle manifest bound to exact validated source/control/evidence fingerprints |
| Modular skill and generated single-file edition | Keep the complete HCM project framework. Case-specific instructions are already exportable; a flattened framework would lose executable controls |
| Simple installation and example prompts | Keep first-use/resume examples, the synthetic business walkthrough and clear external-package setup; add archive installation and rollback |
| Generator drift check | Reuse source/candidate audits and add deterministic bundle construction, source/report rechecks and incomplete-output handling |
| Cross-assistant portability claims | Keep Codex as the supported entry point; do not infer other-assistant compatibility from the reference skill |
| Release-specific tests | Keep HCM offline/semantic evidence distinct from native ATLAS acceptance and production approval |

Two inconsistencies in the reference were deliberately not adopted: the v1.0.1 tagged README still links v1.0.0 downloads (current main corrects them), and SECURITY.md contains template support-version/reporting text. HCM retains its actual private-collaborator reporting policy, does not invent a supported release/SLA, and documents download links only after the corresponding assets exist. The reference changelog also labels its changes Unreleased; HCM explicitly distinguishes a proposed version from a real dated release.

This review aligns distribution discipline, not business behavior. FSCR/aistudio remain external; ATLAS remains primary for built artifacts; the single coordinator, HCM scope, approval gates and paused use cases are unchanged. No Socratic coaching, learner-grading or assessment mode is added to HCM business intake.

## Documentation reference

Concise headings and task-first examples follow the clarity principles in [OpenAI prompt-engineering guidance](https://developers.openai.com/api/docs/guides/prompt-engineering). This is a documentation choice, not an OpenAI-required README template or endorsement.
