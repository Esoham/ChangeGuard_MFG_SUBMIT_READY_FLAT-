from __future__ import annotations

import os

from app.llm.deepseek_tool_planner import DeepSeekToolPlanner
from app.schemas.manufacturing import EngineeringChange, TraceEvent
from app.tools.manufacturing_tools import ManufacturingTools


class EvidenceSourceSelector:
    """Hybrid selector: model-directed when configured; transparent deterministic fallback otherwise."""

    name = "Evidence Source Selector"
    ALL = ["where_used", "get_inventory", "get_purchase_orders", "get_work_orders", "get_quality_docs", "get_substitution_rules"]

    def __init__(self, tools: ManufacturingTools):
        self.tools = tools

    def select(self, change: EngineeringChange, step: int) -> tuple[list[str], TraceEvent]:
        mode = os.getenv("CHANGEGUARD_AGENT_MODE", "offline").lower()
        if mode == "deepseek":
            result = DeepSeekToolPlanner(self.tools).plan(change)
            selected = result.selected_tools
            # Safety floor: if the planner returns nothing, fall back to full read-only reconciliation.
            if not selected:
                selected = list(self.ALL)
            trace = TraceEvent(step=step, agent=self.name, decision="Model dynamically selected evidence domains.", tool="DeepSeek tool-calling loop", result_summary=", ".join(selected))
            return selected, trace

        # Offline demo mode deliberately keeps the full evidence set so the repository is reproducible with no API key.
        selected = list(self.ALL)
        trace = TraceEvent(step=step, agent=self.name, decision="Offline reproducibility mode selects the complete read-only evidence set.", tool="deterministic policy", result_summary=", ".join(selected))
        return selected, trace
