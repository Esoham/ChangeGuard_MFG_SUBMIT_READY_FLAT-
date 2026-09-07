from __future__ import annotations

from datetime import datetime, timezone

from app.schemas.manufacturing import ChangeReport


def report_to_markdown(report: ChangeReport) -> str:
    """Render a judge- and operator-friendly review packet without implying actions were executed."""
    c = report.change
    verifier = "PASS" if not report.verifier_warnings else "WARN"
    lines = [
        "# ChangeGuard MFG — Release Readiness Packet",
        "",
        f"**Engineering change:** {c.change_id}",
        f"**Tenant:** {c.tenant_id}",
        f"**Part:** {c.part_number}",
        f"**Revision:** {c.old_revision} → {c.new_revision}",
        f"**Effective date:** {c.effective_date.isoformat()}",
        f"**Reason:** {c.reason}",
        f"**Severity:** {c.severity.upper()}",
        f"**Use-up allowed:** {'YES' if c.use_up_allowed else 'NO'}",
        "",
        "## Release decision",
        "",
        f"**{report.release_status.value}** — Risk: **{report.risk_level.value}**",
        f"Critical conflicts: **{len(report.evidence)}**",
        "",
    ]

    if report.evidence:
        lines.extend(["## Evidence-backed conflicts", ""])
        for idx, e in enumerate(report.evidence, 1):
            lines.extend(
                [
                    f"### {idx}. {e.source_type} — {e.source_key}",
                    "",
                    e.finding,
                    "",
                    f"- Impact ID: `{e.impact_id}`",
                    f"- Expected: `{e.expected}`",
                    f"- Observed: `{e.observed}`",
                    f"- Confidence: {e.confidence:.0%}",
                    f"- Source record: `{e.source_record}`",
                    "",
                ]
            )
    else:
        lines.extend(["## Evidence-backed conflicts", "", "No critical conflicts were found in the inspected evidence domains.", ""])

    lines.extend(["## Proposed human actions", ""])
    if report.recommendations:
        for rec in report.recommendations:
            evidence = ", ".join(f"`{x}`" for x in rec.evidence_ids)
            lines.extend(
                [
                    f"- **Proposed:** {rec.action}",
                    f"  - Rationale: {rec.rationale}",
                    f"  - Evidence: {evidence}",
                    "  - Human approval required: **YES**",
                ]
            )
    else:
        lines.append("- No consequential action is proposed.")

    lines.extend(["", "## Independent verifier", "", f"**{verifier}**"])
    if report.verifier_warnings:
        lines.extend(f"- {w}" for w in report.verifier_warnings)
    else:
        lines.append("All findings are source-backed, uniquely identified, and all consequential recommendations remain human-controlled.")

    lines.extend(
        [
            "",
            "## Agent trajectory",
            "",
            "| Step | Agent | Decision | Tool | Result |",
            "|---:|---|---|---|---|",
        ]
    )
    for t in report.trace:
        decision = t.decision.replace("|", "\\|")
        tool = (t.tool or "—").replace("|", "\\|")
        result = (t.result_summary or "—").replace("|", "\\|")
        lines.append(f"| {t.step} | {t.agent} | {decision} | {tool} | {result} |")

    lines.extend(
        [
            "",
            "---",
            f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
            "",
            "> ChangeGuard MFG is a decision-support prototype. It does not execute ERP, PLM, supplier, inventory, production, or quality-system changes.",
            "",
        ]
    )
    return "\n".join(lines)


def trajectory_to_markdown(report: ChangeReport) -> str:
    """Export a compact representative trajectory suitable for the hackathon deliverable."""
    lines = [
        f"# Agent Trajectory — {report.change.change_id}",
        "",
        f"Part `{report.change.part_number}` Rev `{report.change.old_revision}` → `{report.change.new_revision}`",
        "",
    ]
    for t in report.trace:
        lines.extend(
            [
                f"## Step {t.step} — {t.agent}",
                "",
                f"**Decision:** {t.decision}",
                f"**Tool / control:** {t.tool or 'None'}",
                f"**Observed result:** {t.result_summary or 'None'}",
                "",
            ]
        )
    lines.extend(
        [
            "## Human checkpoint",
            "",
            f"Release status: **{report.release_status.value}**. Recommendations are proposals only; a qualified human reviewer retains final authority.",
            "",
        ]
    )
    return "\n".join(lines)
