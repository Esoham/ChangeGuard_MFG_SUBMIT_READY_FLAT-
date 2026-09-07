from __future__ import annotations

import argparse
from pathlib import Path

from app.orchestration.workflow import ChangeGuardWorkflow
from app.reporting import report_to_markdown


def _text_report(report) -> str:
    lines = [
        f"\n{report.change.change_id} | {report.change.part_number} Rev {report.change.old_revision} -> {report.change.new_revision}",
        f"Release readiness: {report.release_status.value} | Risk: {report.risk_level.value}",
        f"Critical conflicts: {len(report.evidence)}",
    ]
    lines.extend(f"  - [{item.impact_id}] {item.finding}" for item in report.evidence)
    lines.append("\nRecommended human actions:")
    lines.extend(f"  - {rec.action}" for rec in report.recommendations)
    lines.append(f"\nVerifier: {'PASS' if not report.verifier_warnings else 'WARN'}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="ChangeGuard MFG - engineering change reconciliation")
    parser.add_argument("change_id", help="Synthetic engineering change id, e.g. EC-1012")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of a concise report")
    parser.add_argument("--markdown", action="store_true", help="Print an auditable Markdown review packet")
    parser.add_argument("--output", type=Path, help="Optionally write the selected output to a file")
    args = parser.parse_args()

    if args.json and args.markdown:
        parser.error("Choose only one of --json or --markdown")

    report = ChangeGuardWorkflow().run(args.change_id)
    if args.json:
        content = report.model_dump_json(indent=2)
    elif args.markdown:
        content = report_to_markdown(report)
    else:
        content = _text_report(report)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content + ("\n" if not content.endswith("\n") else ""), encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(content)


if __name__ == "__main__":
    main()
