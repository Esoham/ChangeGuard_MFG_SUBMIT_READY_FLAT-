from __future__ import annotations

from datetime import date
from pathlib import Path

from app.tools.database import DEFAULT_DB
from app.tools.manufacturing_tools import ManufacturingTools


def run_simple_baseline(change_id: str, db_path: str | Path = DEFAULT_DB) -> set[str]:
    """Reasonable basic script: checks obvious dated purchasing/production revision mismatches only.

    It deliberately has no BOM traversal, quality reconciliation, inventory disposition,
    substitution authorization, quantity checking, or serial-effectivity logic.
    """
    tools = ManufacturingTools(db_path)
    c = tools.get_change(change_id)
    eff = date.fromisoformat(c["effective_date"])
    impacts: set[str] = set()

    for po in tools.get_purchase_orders(c["tenant_id"], c["part_number"]):
        if po["revision"] == c["old_revision"] and po["status"] in {"OPEN", "SHIPPED"}:
            if po["expected_date"] and date.fromisoformat(po["expected_date"]) >= eff:
                suffix = "in_transit_old_revision" if po["status"] == "SHIPPED" else "stale_revision"
                impacts.add(f"po:{po['po_number']}:{suffix}")

    for wo in tools.get_work_orders(c["tenant_id"], c["part_number"]):
        if wo["revision"] == c["old_revision"] and wo["start_date"] and date.fromisoformat(wo["start_date"]) >= eff:
            suffix = "issued_old_revision" if int(wo["material_issued"]) else "released_old_revision"
            impacts.add(f"wo:{wo['wo_number']}:{suffix}")

    return impacts
