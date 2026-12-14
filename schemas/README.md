# Framework schemas

Readiness requires reviewed `scope` bound to the active policy fingerprint and subject evidence. [Scope control](../authoring/scope-control.md) defines designer-only external administration and migration. A schema-valid label does not prove semantic classification or authenticated authority.

[project-state.schema.json](project-state.schema.json) validates durable workflow state, artifact references, modes, dependencies, and recorded versions. [Core contracts](../core/README.md) define its use.

Requirements, evidence, and review structures currently use the authoring templates. Their standalone machine-readable schemas and automatic generation/validation services are not implemented. A schema-valid state does not prove business approval, correct evidence, or successful execution.

## Readiness

[readiness.schema.json](readiness.schema.json) defines the separate per-use-case readiness manifest. State links it using `artifacts.readiness`; existing project-state format remains compatible. Structural schema validity alone is insufficient: [core/readiness.py](../core/readiness.py) enforces feature-dependent criteria, evidence references, versions, approval and export destination. A legacy state without the manifest cannot pass handoff.

## HCM quality review

[quality-review.schema.json](quality-review.schema.json) describes evidence-backed human ratings, current document versions and source fingerprints. [core/quality.py](../core/quality.py) enforces the six weighted dimensions and case-design contract, reports unknown/execution states separately, and can preserve exclusive history snapshots. State references the per-use-case review; the numerical scorer is optional advisory evidence. Readiness manifest 2.0 instead enforces seven instruction-quality findings, six source fingerprints, explicit builder obligations and exact-version subjectDigest approval. Schema validity alone does not produce a score or validate the truth of evidence.


## Instruction completion boundary

Follow [the separate instruction and build gates](../authoring/readiness.md). Business users review behavior and acceptance outcomes, not APIs. INSTRUCTION_READY_FOR_REVIEW becomes INSTRUCTION_COMPLETE only after exact-version approval. Aistudio owns technical discovery, supported function creation and detailed build-prompt preparation; pending builder obligations do not imply instruction failure or build readiness.


The [generic lifecycle and separation of duties](../authoring/lifecycle.md) reuse the same instruction markers across workflow/application, conversion, reporting and integration profiles. Builders own implementation detail; business owners approve meaningful outcomes. Future authoring profiles do not claim an executable backend.


Technical build approval additionally uses the optional buildContract field (required when buildReview is approved) and state.buildContext. The standalone checker requires actual plan/artifact/technical-evidence and approval-evidence fingerprints and a separate build-review digest for BUILD_READY; instruction-only dossiers do not need a fabricated technical plan. Profile registry loading and malformed top-level inputs fail in the structured gate result.

Instruction contract subjectRoles binds all six document roles to their reviewed paths, must match state.artifacts, and participates in subject_digest. A file-set match alone cannot authorize role reassignment. Legacy approvals require actual renewed review after adding this binding.

## Application and outcome instructions

[experience-contract.schema.json](experience-contract.schema.json) defines the application/outcome business companion. This is an implemented exception to the general template-only requirements structures described above. Readiness references it through instructionContract.experienceContract; autonomous_outcomes requires the application profile. core/experience.py additionally checks conditional cases, policy consistency, document anchors, requirement coverage and fingerprints. Schema shape alone proves neither business correctness nor runtime capability. See [migration and ownership](../authoring/experience-authoring.md).

## Seven-dimension workflow instruction review

[workflow-rubric-review.schema.json](workflow-rubric-review.schema.json) defines the D1-D7 instruction evidence record. Readiness requires its path/hash only for workflow profiles. core/workflow_rubric.py additionally checks actual quotes/source fingerprints, subject-role/version binding, applicability, reviewer method, ratings and full/unknown score handling. Shape-valid evidence does not establish semantic truth. See [the contract](../authoring/workflow-instruction-rubric.md).

[fscr-intake.schema.json](fscr-intake.schema.json) defines the optional setup-check opportunity, user choice, declared use and setup-question outcomes. Shape validity is not offer/consent/lookup proof; the workflow evidence gate additionally checks pinned source quotations and declaration consistency.
