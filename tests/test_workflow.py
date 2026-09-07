from __future__ import annotations

import json
from pathlib import Path

from app.orchestration.workflow import ChangeGuardWorkflow

ROOT = Path(__file__).resolve().parents[1]


def test_all_ground_truth_cases_match_exactly():
    gt = json.loads((ROOT / "evals" / "cases" / "ground_truth.json").read_text())
    workflow = ChangeGuardWorkflow()
    for change_id, expected in gt.items():
        report = workflow.run(change_id)
        assert report.impact_ids == set(expected), (change_id, report.impact_ids, set(expected))
        assert not report.verifier_warnings


def test_negative_control_is_ready():
    report = ChangeGuardWorkflow().run("EC-1011")
    assert report.release_status.value == "READY"
    assert report.impact_ids == set()


def test_challenge_case_is_hold():
    report = ChangeGuardWorkflow().run("EC-1012")
    assert report.release_status.value == "HOLD"
    assert len(report.evidence) == 3
