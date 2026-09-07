from __future__ import annotations

import csv
import json
from pathlib import Path

from app.baseline import run_simple_baseline
from app.orchestration.workflow import ChangeGuardWorkflow

ROOT = Path(__file__).resolve().parents[1]
GT_PATH = ROOT / "evals" / "cases" / "ground_truth.json"
OUT_JSON = ROOT / "evals" / "results.json"
OUT_CSV = ROOT / "evals" / "results.csv"


def metrics(pred: set[str], truth: set[str]) -> dict[str, float | int]:
    tp = len(pred & truth)
    fp = len(pred - truth)
    fn = len(truth - pred)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def aggregate(rows: list[dict], prefix: str) -> dict[str, float | int]:
    tp = sum(r[f"{prefix}_tp"] for r in rows)
    fp = sum(r[f"{prefix}_fp"] for r in rows)
    fn = sum(r[f"{prefix}_fn"] for r in rows)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    exact = sum(r[f"{prefix}_exact"] for r in rows) / len(rows)
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1, "exact_case_accuracy": exact}


def main() -> None:
    gt = json.loads(GT_PATH.read_text())
    workflow = ChangeGuardWorkflow()
    rows: list[dict] = []

    for change_id, expected in gt.items():
        truth = set(expected)
        baseline = run_simple_baseline(change_id)
        report = workflow.run(change_id)
        agent = report.impact_ids
        bm = metrics(baseline, truth)
        am = metrics(agent, truth)
        rows.append({
            "change_id": change_id,
            "truth_count": len(truth),
            "baseline_pred_count": len(baseline),
            "agent_pred_count": len(agent),
            "baseline_tp": bm["tp"], "baseline_fp": bm["fp"], "baseline_fn": bm["fn"],
            "baseline_precision": bm["precision"], "baseline_recall": bm["recall"], "baseline_f1": bm["f1"],
            "baseline_exact": int(baseline == truth),
            "agent_tp": am["tp"], "agent_fp": am["fp"], "agent_fn": am["fn"],
            "agent_precision": am["precision"], "agent_recall": am["recall"], "agent_f1": am["f1"],
            "agent_exact": int(agent == truth),
            "release_status": report.release_status.value,
            "verifier_warnings": len(report.verifier_warnings),
        })

    summary = {
        "cases": len(rows),
        "primary_metric": "critical impact recall",
        "baseline": aggregate(rows, "baseline"),
        "agent_solution": aggregate(rows, "agent"),
    }
    payload = {"summary": summary, "cases": rows}
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n")

    with OUT_CSV.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader(); writer.writerows(rows)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
