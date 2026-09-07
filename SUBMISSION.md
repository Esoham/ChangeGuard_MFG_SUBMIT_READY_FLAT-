# ChangeGuard MFG — micro1 Agentic Workflows Hackathon Submission

## One-line pitch

**ChangeGuard MFG catches engineering-change conflicts before they reach production by reconciling BOM, inventory, purchasing, WIP, quality, and effectivity evidence, then returning an evidence-backed READY or HOLD decision with a human approval gate.**

## Who has the problem?

Manufacturing engineers, planners, quality engineers, production-control specialists, and engineering-change coordinators at small and midsize manufacturers.

## What bottleneck makes it worth solving?

An engineering revision may be approved while downstream records remain inconsistent: a released BOM can be stale, old-revision inventory can still be available, a supplier can still be shipping superseded material, WIP can have old material issued, or a quality document can reference the wrong revision. Reviewers must manually reconcile these sources before release.

## What does the agentic workflow do?

1. **Change Interpreter** normalizes the engineering change.
2. **Evidence Source Selector** chooses the read-only manufacturing evidence domains to inspect. Offline mode uses a transparent full-coverage policy; optional DeepSeek mode demonstrates model-directed tool selection.
3. **Impact & Reconciliation Investigator** calls deterministic tools and applies revision, effectivity, use-up, quantity, serial-cutover, and substitution rules.
4. **Disposition Planner** turns verified conflicts into proposed human actions.
5. **Independent Verifier** rejects unsupported claims, duplicate evidence, broken evidence references, and recommendations that remove the human-approval gate.

The model never becomes the system of record and receives no write tools.

## End-to-end demo case — EC-1012

Engineering has already updated the released BOM and quality plan to Rev B. A superficial review could therefore appear safe. ChangeGuard continues across the rest of the plant evidence and finds:

- 18 units of Rev A remain available in inventory with no use-up authorization.
- PO-1200 still commits 75 units of Rev A after effectivity.
- WO-1200 has Rev A material already issued to active production.

Result: **HOLD / HIGH RISK**, with three evidence-backed human-controlled dispositions and verifier **PASS**.

## Measured improvement

The same 12 synthetic manufacturing cases and human-authored ground-truth impact IDs are used for every stage.

| Stage | Precision | Critical Impact Recall | F1 | Exact-case Accuracy |
|---|---:|---:|---:|---:|
| Baseline dated PO/WO script | 71.4% | 22.7% | 34.5% | 8.3% |
| Cross-system scan | 76.0% | 86.4% | 80.9% | 58.3% |
| + Effectivity / use-up rules | 90.5% | 86.4% | 88.4% | 75.0% |
| Final exception-aware workflow | 100% | 100% | 100% | 100% |

These are results on the included synthetic benchmark only, not a production-accuracy claim.

## Main learning

The broad scan improved recall but created false holds because **stale does not always mean wrong**. Old revisions can remain valid before effectivity, under use-up authorization, or below a serial-number cutover. Reliability improved when deterministic manufacturing rules were added, not when more autonomous agents were added.

## Hot take

> **Manufacturing agents should connect and challenge evidence, not become the system of record.**

## Safety and human control

- Synthetic data only.
- Read-only manufacturing tools.
- No ERP/PLM write tools.
- Recommendations are proposals only.
- Qualified human retains final authority.
- A deliberately injected unsafe recommendation is rejected by the verifier in `evals/trajectories/verifier_injected_fault.md`.

## Reproduce

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
python scripts/verify_submission.py
```

The verification command re-seeds the 12-case synthetic tenant, runs tests, regenerates evaluations, exports the challenge-case review packet and agent trajectory, and validates the frozen headline benchmark.

## Key evidence files

- `IMPROVEMENT_CHANGELOG.md`
- `evals/results.json`
- `evals/changelog_results.json`
- `evals/cases/ground_truth.json`
- `evals/trajectories/EC-1012.md`
- `evals/trajectories/verifier_injected_fault.md`
- `demo_data/EC-1012_review_packet.md`
- `docs/REPRODUCTION.md`
- `docs/DEMO_SCRIPT.md`
