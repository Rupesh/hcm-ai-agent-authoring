# Experience authoring record checks

These optional standard-library helpers compare declared application/Fusion Claw interpretations, clarification topics and review evidence. They perform no model generation, Oracle operation or approval.

```text
python evals/experience/verify.py --run tests/fixtures/experience-comparison
python -m unittest discover -s tests -p test_experience_evaluation.py
python -m unittest discover -s tests -p test_app_trial_verifier.py
```

The [synthetic fixtures](../../tests/fixtures/README.md) preserve original comparison inputs and declared judgments for component regressions, without depending on private historical folders. Do not write results into frozen fixtures. For a new experiment use a new private run workspace and actual independently obtained outputs/review.

The record grammar requires complete coverage, actual nonempty responses and required drafts/questions, input bindings, valid nonempty equivalent/different relations and output-bound review digests. Changed output invalidates review; do not rehash edited output to retain approval. Equivalent questions may differ in wording/order while preserving the same facts and open choices. Identical unknowns cannot complete an instruction.

The App comparator checks held-out expected verdicts, quotations and input/candidate fingerprints; it is not an independent semantic judge, full rubric scorer or identity verifier. Use [the scenarios](../experience-authoring-scenarios.md) for actual fresh authoring trials, preserve exposure and isolation limitations, and keep numerical rubric approval separate. aistudio retains post-INSTRUCTION_COMPLETE discovery and ATLAS remains primary for built artifacts.
