from __future__ import annotations

from pathlib import Path

from app.agents.change_interpreter import ChangeInterpreter
from app.agents.disposition_planner import DispositionPlanner
from app.agents.investigator import ReconciliationInvestigator
from app.agents.verifier import IndependentVerifier
from app.agents.tool_selection import EvidenceSourceSelector
from app.schemas.manufacturing import ChangeReport
from app.tools.database import DEFAULT_DB
from app.tools.manufacturing_tools import ManufacturingTools


class ChangeGuardWorkflow:
    """Purposeful four-stage agentic workflow with deterministic manufacturing tools."""

    def __init__(self, db_path: str | Path = DEFAULT_DB):
        self.tools = ManufacturingTools(db_path)
        self.interpreter = ChangeInterpreter(self.tools)
        self.selector = EvidenceSourceSelector(self.tools)
        self.investigator = ReconciliationInvestigator(self.tools)
        self.planner = DispositionPlanner()
        self.verifier = IndependentVerifier()

    def run(self, change_id: str) -> ChangeReport:
        change, t1 = self.interpreter.run(change_id, 1)
        selected, t2 = self.selector.select(change, 2)
        evidence, traces = self.investigator.run(change, selected_tools=selected, start_step=3)
        next_step = max([t.step for t in traces], default=1) + 1
        status, risk, recs, t_plan = self.planner.run(change, evidence, next_step)
        warnings, t_verify = self.verifier.run(change, evidence, recs, next_step + 1)
        return ChangeReport(
            change=change,
            release_status=status,
            risk_level=risk,
            evidence=evidence,
            recommendations=recs,
            verifier_warnings=warnings,
            trace=[t1, t2, *traces, t_plan, t_verify],
        )
