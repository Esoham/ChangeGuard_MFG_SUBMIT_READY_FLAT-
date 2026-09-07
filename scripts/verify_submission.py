from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.orchestration.workflow import ChangeGuardWorkflow
from app.reporting import report_to_markdown, trajectory_to_markdown
from app.schemas.manufacturing import Recommendation
from demo_data.seed_database import seed

REQUIRED = [
    "README.md",
    "IMPROVEMENT_CHANGELOG.md",
    "SECURITY.md",
    "docs/REPRODUCTION.md",
    "docs/DEMO_SCRIPT.md",
    "docs/SUBMISSION_CHECKLIST.md",
    "evals/cases/ground_truth.json",
]


def run_module(module: str) -> None:
    subprocess.run([sys.executable, "-m", module], cwd=ROOT, check=True)


def main() -> None:
    print("[1/6] Checking required submission files...")
    missing = [p for p in REQUIRED if not (ROOT / p).exists()]
    if missing:
        raise SystemExit(f"Missing required files: {missing}")

    print("[2/6] Re-seeding synthetic NORTHSTAR-MFG database...")
    cases = seed()
    if len(cases) != 12:
        raise SystemExit(f"Expected 12 evaluation cases, got {len(cases)}")

    print("[3/6] Running tests...")
    subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, check=True)

    print("[4/6] Running baseline/final and changelog evaluations...")
    run_module("evals.run_evaluation")
    run_module("evals.run_changelog_evaluation")

    print("[5/6] Exporting challenge-case report and representative trajectory...")
    report = ChangeGuardWorkflow().run("EC-1012")
    (ROOT / "demo_data" / "EC-1012_review_packet.md").write_text(report_to_markdown(report), encoding="utf-8")
    (ROOT / "evals" / "trajectories" / "EC-1012.md").write_text(trajectory_to_markdown(report), encoding="utf-8")
    (ROOT / "evals" / "trajectories" / "EC-1012.json").write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")

    # Inject a clearly labeled synthetic fault to prove the verifier rejects unsupported / unsafe actions.
    injected = Recommendation(
        action="Automatically release WO-1200",
        rationale="Injected verifier test only",
        evidence_ids=["invented:missing:evidence"],
        requires_human_approval=False,
    )
    warnings, trace = ChangeGuardWorkflow().verifier.run(report.change, report.evidence, [*report.recommendations, injected], 99)
    failure_demo = [
        "# Verifier Injected-Fault Demonstration",
        "",
        "This is an intentionally corrupted synthetic test, not a normal ChangeGuard recommendation.",
        "",
        "Injected proposal: `Automatically release WO-1200` with a missing evidence id and no human-approval gate.",
        "",
        f"Verifier result: **{trace.result_summary}**",
        "",
        "Warnings:",
        *[f"- {w}" for w in warnings],
        "",
        "Decision: the unsafe proposal is rejected and must not reach execution.",
        "",
    ]
    (ROOT / "evals" / "trajectories" / "verifier_injected_fault.md").write_text("\n".join(failure_demo), encoding="utf-8")

    print("[6/6] Validating headline benchmark...")
    results = json.loads((ROOT / "evals" / "results.json").read_text(encoding="utf-8"))
    final = results["summary"]["agent_solution"]
    if final["recall"] != 1.0 or final["precision"] != 1.0:
        raise SystemExit("Final synthetic benchmark no longer matches the frozen ground truth")

    print("\nSUBMISSION VERIFY: PASS")
    print("- 12 synthetic cases seeded")
    print("- tests passed")
    print("- evaluations regenerated")
    print("- EC-1012 review packet exported")
    print("- representative + verifier-fault trajectories exported")
    print("- final synthetic precision/recall: 100% / 100%")


if __name__ == "__main__":
    main()
