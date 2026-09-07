# micro1 Judging Map

## Problem & User Value — 15

**Claim:** A manufacturing reviewer must decide whether disconnected downstream records are synchronized enough to safely release an engineering change.

**Evidence:**
- `README.md` — intended user and bottleneck
- `docs/TENANT_PROFILE.md` — synthetic plant context
- `SUBMISSION.md` — concise end-user story

## Agent Solution & Engineering — 30

**Claim:** Agent roles are purposeful, tool use is read-only, manufacturing truth is deterministic, and unsafe recommendations are independently challenged.

**Evidence:**
- `docs/AGENT_CONTRACTS.md`
- `app/orchestration/workflow.py`
- `app/tools/manufacturing_tools.py`
- `app/llm/deepseek_tool_planner.py`
- `tests/test_deepseek_planner.py`
- `evals/trajectories/verifier_injected_fault.md`

## End-to-End Quality — 20

**Claim:** One change ID produces an operator-usable READY/HOLD review with exact evidence, proposed dispositions, verifier status, and an exportable audit packet.

**Evidence:**
- `app/ui/streamlit_app.py`
- `demo_data/EC-1012_review_packet.md`
- `demo_data/sample_report_EC-1012.json`
- `docs/ui_mockup.html`

## Measured Improvement — 15

**Claim:** The same 12 cases demonstrate a documented progression from a basic baseline to the final exception-aware workflow.

**Evidence:**
- `IMPROVEMENT_CHANGELOG.md`
- `evals/cases/ground_truth.json`
- `evals/results.json`
- `evals/changelog_results.json`
- `evals/run_evaluation.py`
- `evals/run_changelog_evaluation.py`

## Reproducibility — 15

**Claim:** The project ships with a seeded SQLite tenant, exact setup commands, an offline no-key benchmark path, automated tests, and a one-command submission verification script.

**Evidence:**
- `docs/REPRODUCTION.md`
- `demo_data/seed_database.py`
- `scripts/verify_submission.py`
- `Makefile`
- `tests/`

## Hot Take / Insights — 5

**Insight:** The largest reliability gain came from grounding and exception-aware reconciliation rather than increasing agent count. A stale revision is not automatically wrong because effectivity, use-up, serial cutovers, and assembly-specific substitute rules can make it valid.

**Evidence:**
- `IMPROVEMENT_CHANGELOG.md`
- `docs/PITCH.md`
- `SUBMISSION.md`
