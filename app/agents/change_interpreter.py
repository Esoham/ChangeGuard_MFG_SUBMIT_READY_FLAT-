from __future__ import annotations

from app.schemas.manufacturing import EngineeringChange, TraceEvent
from app.tools.manufacturing_tools import ManufacturingTools


class ChangeInterpreter:
    name = "Change Interpreter"

    def __init__(self, tools: ManufacturingTools):
        self.tools = tools

    def run(self, change_id: str, step: int = 1) -> tuple[EngineeringChange, TraceEvent]:
        raw = self.tools.get_change(change_id)
        raw["use_up_allowed"] = bool(raw["use_up_allowed"])
        change = EngineeringChange.model_validate(raw)
        trace = TraceEvent(
            step=step,
            agent=self.name,
            decision=(
                f"Normalize {change.change_id}: {change.part_number} "
                f"Rev {change.old_revision}→{change.new_revision}, effective {change.effective_date}."
            ),
            tool="get_change",
            result_summary=f"severity={change.severity}; use_up_allowed={change.use_up_allowed}",
        )
        return change, trace
