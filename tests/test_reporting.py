from app.orchestration.workflow import ChangeGuardWorkflow
from app.reporting import report_to_markdown, trajectory_to_markdown


def test_challenge_case_exports_auditable_packet():
    report = ChangeGuardWorkflow().run("EC-1012")
    packet = report_to_markdown(report)
    assert "Release Readiness Packet" in packet
    assert "**HOLD**" in packet
    assert "PO-1200" in packet
    assert "Human approval required: **YES**" in packet


def test_all_recommendations_require_human_approval():
    report = ChangeGuardWorkflow().run("EC-1001")
    assert report.recommendations
    assert all(r.requires_human_approval for r in report.recommendations)
    assert "Human checkpoint" in trajectory_to_markdown(report)
