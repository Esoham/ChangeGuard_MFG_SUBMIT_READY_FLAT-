# ChangeGuard MFG

**Agentic Engineering Change Reconciliation for Manufacturing**

> **Recruiter / AI generalist quick review (2–5 minutes):**
> - **Problem:** an engineering change may be approved while ERP/BOM, inventory, orders, work-in-process, and quality records disagree.
> - **Approach:** read-only evidence tools, configurable AI-assisted source selection, deterministic reconciliation rules, an independent verifier, and a human approval gate.
> - **Proof:** [five-minute walkthrough](docs/JUDGE_WALKTHROUGH.md) · [architecture](docs/ARCHITECTURE.md) · [evaluation approach](docs/EVALUATION_PLAN.md) · [reproducible quick start](docs/REPRODUCTION.md).
> - **Scope:** a synthetic manufacturing tenant and benchmark; **not** a production ERP integration or independently validated field performance.

ChangeGuard MFG answers one operational question:

> **Are engineering, ERP/BOM, inventory, purchasing, production, and quality synchronized enough for this engineering change to be released safely?**

It does not replace an ERP or PLM. It reconciles evidence from disconnected manufacturing records, returns **READY** or **HOLD**, explains every conflict, and keeps the final action with a human reviewer.

## Intended user and bottleneck

**User:** manufacturing engineer, planner, quality engineer, production control specialist, or change coordinator at a small/midsize manufacturer.

**Bottleneck:** a revision can be approved in engineering while stale information remains in a released BOM, old-revision stock, supplier commitments, WIP, serial-effectivity rules, substitute-part rules, or quality documentation. The human reviewer must manually cross-check several systems before release.

## Why this is agentic

The project deliberately separates **agent decisions** from **manufacturing truth**:

1. **Change Interpreter** normalizes the engineering change.
2. **Evidence Source Selector** can dynamically choose evidence domains with DeepSeek tool calling, or use a transparent offline policy for reproducibility.
3. **Impact & Reconciliation Investigator** queries read-only manufacturing tools and applies effectivity / revision / quantity / substitution rules.
4. **Disposition Planner** converts verified conflicts into proposed actions.
5. **Independent Verifier** checks evidence support, citation integrity, duplicate findings, and the human-approval gate.

The dynamic model is never given a write tool. Consequential actions remain proposals.

## Synthetic tenant manufacturing database

The repository ships with a seeded SQLite tenant: `NORTHSTAR-MFG`.

Tables:
- `engineering_changes`
- `bom_items`
- `inventory`
- `purchase_orders`
- `work_orders`
- `quality_docs`
- `substitution_rules`

The 12 evaluation cases include revision conflicts, quality/safety changes, use-up exceptions, effective-date behavior, serial-number cutover, BOM quantity changes, unauthorized substitutions, in-transit supplier material, active WIP, document-only changes, and one fully synchronized negative control.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
python demo_data/seed_database.py
python -m app.cli EC-1012
pytest -q
python -m evals.run_evaluation
python scripts/verify_submission.py
```

### Run the optional UI

```bash
pip install -e ".[demo]"
streamlit run app/ui/streamlit_app.py
```

## Optional DeepSeek dynamic agent mode

Offline mode is the default so judges can reproduce the project with no API key.

```bash
export CHANGEGUARD_AGENT_MODE=deepseek
export DEEPSEEK_API_KEY=...
python -m app.cli EC-1012
```

In dynamic mode, the model decides which read-only evidence tools to call. Tool arguments are allow-listed and tenant/part identity is pinned to the trusted engineering-change object before execution.

## Evaluation

Primary metric: **Critical Impact Recall**

> Of the critical downstream consequences in the human-authored ground truth, what fraction did the method identify?

The same 12 cases are used for every stage.

Current local synthetic benchmark:

| Stage | Precision | Recall | F1 | Exact case accuracy |
|---|---:|---:|---:|---:|
| Basic dated PO/WO script | 71.4% | 22.7% | 34.5% | 8.3% |
| Cross-system scan | 76.0% | 86.4% | 80.9% | 58.3% |
| + Effectivity / use-up rules | 90.5% | 86.4% | 88.4% | 75.0% |
| Final exception-aware workflow | 100% | 100% | 100% | 100% |

**Important:** these are results on the included synthetic benchmark, not a claim of production accuracy. A real deployment requires plant-specific master data, engineering rules, and qualified human validation.


## Judge in five minutes

For the shortest review path, see [`docs/JUDGE_WALKTHROUGH.md`](docs/JUDGE_WALKTHROUGH.md). The final demo script is in [`docs/FINAL_DEMO_SCRIPT.md`](docs/FINAL_DEMO_SCRIPT.md), and the architecture is summarized in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Reproduction

See [`docs/REPRODUCTION.md`](docs/REPRODUCTION.md). A single judge-facing verification command (`python scripts/verify_submission.py`) re-seeds the tenant, runs tests and both evaluations, regenerates the EC-1012 review packet and trajectory, and checks the frozen headline benchmark.

## Improvement changelog

See [`IMPROVEMENT_CHANGELOG.md`](IMPROVEMENT_CHANGELOG.md).

## Demo case

`EC-1012` is the challenge case. It contains a correctly revised BOM and quality plan, but old-revision inventory, a post-effectivity PO, and old material already issued to active WIP. ChangeGuard returns **HOLD**, identifies those three conflicts, and leaves disposition to a reviewer.

## Project planning documents

- [`docs/PRODUCT_REQUIREMENTS.md`](docs/PRODUCT_REQUIREMENTS.md) — product scope and definition of done
- [`docs/TENANT_PROFILE.md`](docs/TENANT_PROFILE.md) — synthetic manufacturer and data-domain rationale
- [`docs/AGENT_CONTRACTS.md`](docs/AGENT_CONTRACTS.md) — agent roles, tool permissions, stopping and failure behavior
- [`docs/EVALUATION_PLAN.md`](docs/EVALUATION_PLAN.md) — baseline, metrics, cases and reporting policy
- [`docs/UI_WIREFRAME.md`](docs/UI_WIREFRAME.md) — competition-demo interface design
- [`docs/ui_mockup.html`](docs/ui_mockup.html) — static visual mockup of the EC-1012 review console
- [`docs/SUBMISSION_CHECKLIST.md`](docs/SUBMISSION_CHECKLIST.md) — micro1 deliverables and rubric checklist
- [`docs/THREE_DAY_PLAN.md`](docs/THREE_DAY_PLAN.md) — hackathon execution plan
- [`docs/PITCH.md`](docs/PITCH.md) — concise project pitch and hot take

## Verifier safety demonstration

The submission includes `evals/trajectories/verifier_injected_fault.md`, a deliberately corrupted synthetic example proving the verifier catches a recommendation that cites missing evidence and removes the human-approval gate.

## Submission summary

See [`SUBMISSION.md`](SUBMISSION.md) for the judge-facing one-page project story and [`docs/JUDGING_MAP.md`](docs/JUDGING_MAP.md) for a direct rubric-to-evidence map.


## Inventory dashboard

[Inventory Reconciliation Dashboard](inventory_dashboard/README.md) compares an ERP export against physical cycle counts by part, revision, and bin. See the screenshot, sample CSVs, SQL, and startup instructions. It uses fictional data and never changes inventory records.
