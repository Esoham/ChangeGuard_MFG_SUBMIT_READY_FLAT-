# Reproduction Guide

## Environment
- Python 3.11 or newer
- SQLite (provided through Python stdlib)
- No API key required for the reproducible offline evaluation

## Clean setup

```bash
git clone <submission-repository>
cd changeguard_mfg
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
python demo_data/seed_database.py
```

Expected seed output:

```text
Seeded .../demo_data/changeguard.db with 12 evaluation cases
```

## Run the final solution

```bash
python -m app.cli EC-1012
```

Expected high-level result:
- Release readiness: `HOLD`
- Risk: `HIGH`
- 3 critical conflicts
- verifier: `PASS`

## Run the baseline

```bash
python - <<'PY'
from app.baseline import run_simple_baseline
print(run_simple_baseline("EC-1012"))
PY
```

## Run automated evaluation

```bash
python -m evals.run_evaluation
python -m evals.run_changelog_evaluation
pytest -q
```

Outputs:
- `evals/results.json`
- `evals/results.csv`
- `evals/changelog_results.json`

Approximate runtime on a laptop: well under one minute in offline mode.
Approximate offline evaluation cost: $0.

## Optional dynamic model mode

```bash
export CHANGEGUARD_AGENT_MODE=deepseek
export DEEPSEEK_API_KEY=<key>
python -m app.cli EC-1012 --json
```

The external model is used only to select read-only evidence sources. Production truth continues to come from deterministic tools. External-model runtime/cost varies by provider and is not required to reproduce the submitted benchmark.

## One-command submission verification

```bash
python scripts/verify_submission.py
```

This command re-seeds the synthetic tenant, runs the test suite and both evaluations, exports the EC-1012 Markdown review packet and representative agent trajectory, and checks the frozen synthetic benchmark. In the current container run it completed in about 4 seconds; hardware will vary.

## Submitted dependency versions

- Python: 3.11+ (core verification run used Python 3.13.5)
- Pydantic: 2.13.4
- pytest: 9.0.2
- Streamlit demo UI: 1.62.0

The core offline workflow and evaluation do not require Streamlit or an external model API.

## Safety / verifier trajectory

`evals/trajectories/verifier_injected_fault.md` is a clearly labeled injected-fault demonstration. It adds a fake recommendation with missing evidence and no human-approval gate; the independent verifier produces warnings and rejects the unsafe proposal.
