# Judge Walkthrough — ChangeGuard MFG

A judge should be able to understand and reproduce the project quickly.

## 1. Understand the problem
Read `SUBMISSION.md` first. The central question is:

> Are engineering, ERP/BOM, inventory, purchasing, production, and quality synchronized enough for this engineering change to be released safely?

## 2. Run the challenge case

```bash
python demo_data/seed_database.py
python -m app.cli EC-1012
```

Expected headline result:

- Release readiness: **HOLD**
- Risk: **HIGH**
- Critical conflicts: **3**
- Verifier: **PASS**

## 3. Launch the UI

```bash
python -m streamlit run app/ui/streamlit_app.py
```

Open EC-1012 and inspect:

- Critical findings
- Source evidence
- Human actions
- Agent trajectory
- Evaluation
- Export packet

## 4. Run the full verification

```bash
python scripts/verify_submission.py
```

This should re-seed the tenant, run automated tests, regenerate evaluation outputs, regenerate the EC-1012 packet/trajectory, and validate the frozen synthetic benchmark.

## 5. Inspect the improvement evidence
Read:

- `IMPROVEMENT_CHANGELOG.md`
- `evals/results.json`
- `evals/changelog_results.json`
- `evals/cases/ground_truth.json`

The same 12 synthetic cases are used at each stage.

## 6. Inspect agent behavior and safety
Read:

- `evals/trajectories/EC-1012.md`
- `evals/trajectories/verifier_injected_fault.md`
- `SECURITY.md`

The injected-fault example demonstrates that a recommendation can be rejected when evidence is missing or the human-approval gate is removed.

## 7. Reproducibility claim
The repository intentionally defaults to an offline, deterministic-evidence mode so the main result can be reproduced without an API key. Dynamic model-directed tool selection is optional.
