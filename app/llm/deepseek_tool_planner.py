from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from app.schemas.manufacturing import EngineeringChange
from app.tools.manufacturing_tools import ManufacturingTools


@dataclass
class PlannerResult:
    selected_tools: list[str]
    transcript: list[dict[str, Any]]


class DeepSeekToolPlanner:
    """Optional model-directed tool-selection loop.

    The model decides which read-only manufacturing domains to inspect. Tool arguments are
    validated and tenant/part identity is pinned to the approved EngineeringChange object.
    Consequential write actions are intentionally not exposed.
    """

    def __init__(self, tools: ManufacturingTools, api_key: str | None = None, model: str | None = None):
        self.tools = tools
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.model = model or os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        if not self.api_key:
            raise RuntimeError("DEEPSEEK_API_KEY is required for dynamic agent mode")

    @staticmethod
    def _tool_specs() -> list[dict[str, Any]]:
        def spec(name: str, description: str) -> dict[str, Any]:
            return {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "additionalProperties": False,
                    },
                },
            }
        return [
            spec("where_used", "Inspect released BOMs that use the changed component; use for revision or quantity reconciliation."),
            spec("get_inventory", "Inspect revision-controlled on-hand inventory for the changed part."),
            spec("get_purchase_orders", "Inspect open or shipped supplier commitments for the changed part."),
            spec("get_work_orders", "Inspect production orders, WIP, issued material, serial ranges, and substitutes for the changed part."),
            spec("get_quality_docs", "Inspect active quality plans and work instructions for the changed part."),
            spec("get_substitution_rules", "Inspect approved substitute-part rules and assembly restrictions."),
        ]

    def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"DeepSeek HTTP {exc.code}: {body}") from exc

    def plan(self, change: EngineeringChange, max_turns: int = 8) -> PlannerResult:
        messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": (
                    "You are ChangeGuard's manufacturing reconciliation investigator. "
                    "Your job is to decide which read-only evidence sources must be inspected before an engineering change can be released. "
                    "Use tools rather than guessing. Select only relevant tools, but inspect enough domains to catch downstream conflicts. "
                    "Do not request write actions. When evidence collection is sufficient, answer with a short completion note."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Change {change.change_id}: part {change.part_number}, Rev {change.old_revision} -> {change.new_revision}, "
                    f"effective {change.effective_date}, severity={change.severity}, use_up_allowed={change.use_up_allowed}, "
                    f"serial_cutover={change.serial_cutover}, quantity={change.old_qty}->{change.new_qty}. "
                    "Choose the evidence sources you need to inspect."
                ),
            },
        ]
        selected: list[str] = []
        transcript: list[dict[str, Any]] = []
        dispatch = {
            "where_used": self.tools.where_used,
            "get_inventory": self.tools.get_inventory,
            "get_purchase_orders": self.tools.get_purchase_orders,
            "get_work_orders": self.tools.get_work_orders,
            "get_quality_docs": self.tools.get_quality_docs,
            "get_substitution_rules": self.tools.get_substitution_rules,
        }

        for _ in range(max_turns):
            payload = {"model": self.model, "messages": messages, "tools": self._tool_specs(), "tool_choice": "auto", "temperature": 0}
            response = self._post(payload)
            msg = response["choices"][0]["message"]
            messages.append(msg)
            transcript.append({"assistant": msg})
            calls = msg.get("tool_calls") or []
            if not calls:
                break
            for call in calls:
                name = call.get("function", {}).get("name")
                if name not in dispatch:
                    result = {"error": "tool not allowed"}
                else:
                    # Arguments are intentionally ignored/pinned to trusted change identity.
                    result = dispatch[name](change.tenant_id, change.part_number)
                    if name not in selected:
                        selected.append(name)
                tool_msg = {"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result, default=str)}
                messages.append(tool_msg)
                transcript.append({"tool": name, "result_count": len(result) if isinstance(result, list) else 1})
        return PlannerResult(selected_tools=selected, transcript=transcript)
