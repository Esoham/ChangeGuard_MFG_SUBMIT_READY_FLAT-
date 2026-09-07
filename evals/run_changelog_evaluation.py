from __future__ import annotations

import json
from pathlib import Path

from app.baseline import run_simple_baseline
from app.orchestration.workflow import ChangeGuardWorkflow
from evals.iteration_models import broad_scan, effectivity_scan

ROOT = Path(__file__).resolve().parents[1]
GT = json.loads((ROOT / "evals" / "cases" / "ground_truth.json").read_text())
OUT = ROOT / "evals" / "changelog_results.json"


def aggregate(fn):
    tp = fp = fnc = exact = 0
    for cid, exp in GT.items():
        truth = set(exp); pred = set(fn(cid))
        tp += len(pred & truth); fp += len(pred - truth); fnc += len(truth - pred); exact += int(pred == truth)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fnc) if tp + fnc else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp":tp,"fp":fp,"fn":fnc,"precision":precision,"recall":recall,"f1":f1,"exact_case_accuracy":exact/len(GT)}


def agent(cid):
    return ChangeGuardWorkflow().run(cid).impact_ids


def main():
    result = {
        "baseline_direct_script": aggregate(run_simple_baseline),
        "iteration_1_cross_system_scan": aggregate(broad_scan),
        "iteration_2_effectivity_rules": aggregate(effectivity_scan),
        "final_exception_aware_agent": aggregate(agent),
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
