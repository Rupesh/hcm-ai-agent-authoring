# Workflow authoring comparison

`verify_trials.py` compares separately recorded reviewer observations with frozen case/pair expectations. It validates source/candidate hashes, literal evidence, criterion coverage, valid judgments, pair relations and critical findings. It does not infer prose meaning or authenticate reviewer identity.

```text
python -m unittest discover -s tests -p test_workflow_trial_verifier.py
```

For a real development trial freeze inputs, outputs and expectations in a new private workspace, obtain the independent review without exposing expected verdicts, then supply the actual files through the helper's --run, --contract and --observations options. Preserve original failures and create versioned repairs. The unit tests construct synthetic records in temporary directories; there is no distributed historical-run dependency.

A declared ready judgment with a critical finding is inconsistent even when an expected record says ready. Missing evidence, cases, observations or unknown statuses fail. Changed reviewed bytes require actual renewed review. Use [Workflow scenarios](../workflow-instruction-rubric-scenarios.md); actual instruction rubrics and exact-version approvals remain separate. ATLAS remains primary for built workflows/applications. No model calls, native operations or publication are authorized by this helper.
