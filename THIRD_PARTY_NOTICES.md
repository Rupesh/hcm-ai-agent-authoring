# External dependencies and attribution

The root MIT license covers framework-owned material. It does not license or redistribute Oracle packages or grant access to Oracle services.

| Reference/dependency | Relationship | Included here |
| --- | --- | --- |
| [Socratic Thinking v1.0.1](https://github.com/Rupesh/socratic-thinking/releases/tag/v1.0.1) | Distribution conventions reviewed; see [the comparison](docs/release-consistency.md) | No upstream source, skill, references, image or distribution assets copied |
| FSCR | Optional customer-setup reference and authorized discovery integration; obtain separately from its owner | No package source, skills, binaries, credentials or exports |
| [Oracle fusion-ai-studio](https://github.com/oracle/fusion-ai-studio) | Separately installed aistudio skill and bundled CLI own technical build work | No upstream package, implementation, dependencies or credential store |
| Oracle public documentation | Product reference; verify against installed release | Links only; no downloaded Oracle PDF or seeded workflow |
| [Matt Pocock skills](https://github.com/mattpocock/skills) | Selected interviewing/documentation practices adapted in original project guidance | Retained [MIT notice](references/licenses/mattpocock-skills-MIT.txt) and [adaptation record](references/authoring-practices.md); no upstream plugin/runtime package |
| Spec Kit / Specify CLI | Bundled HCM prompt registrations and optional separately obtained CLI; see [the integration](integrations/spec-kit/README.md) | Framework-owned HCM extension only; no Specify CLI package or inherited registration evidence |
| Harbor / Langfuse / other QA references | Optional development references, not runtime dependencies | No deployed service or vendored upstream package |

Maintainers must complete the provenance/content review of the exact inventory before publication. Do not assume that a public link or an excluded dependency makes all local learning/reference material distributable.

Full-suite development dependencies are declared in requirements-dev.txt (jsonschema and its pinned dependency graph). They are obtained separately through the approved package index; no installed dependency, wheel or compiled library is redistributed in this source pack. The [jsonschema package](https://pypi.org/project/jsonschema/) supplies Draft 2020-12 checks used by schema regressions. Preserve each dependency's own notices when separately installing or redistributing it.
