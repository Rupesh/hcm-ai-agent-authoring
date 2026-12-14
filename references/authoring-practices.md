# Adapted interviewing and documentation practices

Project integration: selected practices are expressed in [guided authoring](../authoring/guided-authoring.md), its templates, and [manual evaluation scenarios](../evals/intake-scenarios.md). No upstream plugin, slash command, package installer, or runtime dependency is installed. Oracle's `aistudio` skill remains the technical build authority within the project's approved scope.

Source repository: [mattpocock/skills](https://github.com/mattpocock/skills), commit `abeeaf95660ba9e8b7c753eb38f441ca707a8823`, reviewed on 20 November 2026.

| Source skill at recorded commit | Practice used here | Local adaptation |
| --- | --- | --- |
| [grill-me](https://github.com/mattpocock/skills/blob/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/productivity/grill-me/SKILL.md) and [grilling](https://github.com/mattpocock/skills/blob/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/productivity/grilling/SKILL.md) | Interview decisions in prerequisite order and look up available facts | Small neutral rounds; explicit unknowns; no automatic upstream orchestration or requirement for subagents |
| [grill-with-docs](https://github.com/mattpocock/skills/blob/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/grill-with-docs/SKILL.md) and [domain-modeling](https://github.com/mattpocock/skills/blob/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/domain-modeling/SKILL.md) | Clarify language and record durable meaning | Scoped glossary plus every consequential answer in use-case decisions; architecture records only where justified |
| [to-spec](https://github.com/mattpocock/skills/blob/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/to-spec/SKILL.md) | Synthesize known decisions into a specification | Local requirements, review, and prompt/test traceability; no automatic issue publication |
| [to-questionnaire](https://github.com/mattpocock/skills/blob/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/productivity/to-questionnaire/SKILL.md) | Ask the person who holds missing knowledge | Local questionnaire tied to dependencies; no automatic sending |
| [writing-for-agents](https://github.com/mattpocock/skills/blob/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/productivity/writing-for-agents/SKILL.md) | Clear completion conditions and selective reference loading | Triggered AGENTS links, concise steps, and one authoritative process document |

These are HCM-specific adaptations, not a claim that the upstream skills are invoked unchanged. They retain the code assistant plus bundled CLI route, local-only default, evidence boundaries, and human review. Upstream changes require explicit review before updating this record or adopting new behavior.

The upstream repository is MIT licensed. Retain [the upstream license notice](licenses/mattpocock-skills-MIT.txt) with these adaptations.
