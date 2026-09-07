from __future__ import annotations

from datetime import date

from app.tools.manufacturing_tools import ManufacturingTools


def broad_scan(change_id: str) -> set[str]:
    """Iteration 1: add cross-system reads, but without effectivity/exception logic."""
    t = ManufacturingTools(); c = t.get_change(change_id); out: set[str] = set()
    for b in t.where_used(c["tenant_id"], c["part_number"]):
        if b["component_revision"] != c["new_revision"]:
            out.add(f"bom:{b['assembly']}:stale_revision")
    for inv in t.get_inventory(c["tenant_id"], c["part_number"]):
        if inv["revision"] == c["old_revision"] and inv["qty_on_hand"] > 0:
            out.add(f"inventory:{c['part_number']}:{inv['revision']}:quarantine")
    for po in t.get_purchase_orders(c["tenant_id"], c["part_number"]):
        if po["revision"] == c["old_revision"] and po["status"] in {"OPEN", "SHIPPED"}:
            suffix = "in_transit_old_revision" if po["status"] == "SHIPPED" else "stale_revision"
            out.add(f"po:{po['po_number']}:{suffix}")
    for wo in t.get_work_orders(c["tenant_id"], c["part_number"]):
        if wo["revision"] == c["old_revision"]:
            suffix = "issued_old_revision" if wo["material_issued"] else "released_old_revision"
            out.add(f"wo:{wo['wo_number']}:{suffix}")
    for d in t.get_quality_docs(c["tenant_id"], c["part_number"]):
        if d["status"] == "ACTIVE" and d["revision"] != c["new_revision"]:
            out.add(f"quality:{d['doc_id']}:stale_revision")
    return out


def effectivity_scan(change_id: str) -> set[str]:
    """Iteration 2: add effectivity + use-up + WIP risk, but not serial/quantity/substitution exceptions."""
    t = ManufacturingTools(); c = t.get_change(change_id); out: set[str] = set(); eff = date.fromisoformat(c["effective_date"])
    for b in t.where_used(c["tenant_id"], c["part_number"]):
        if b["component_revision"] != c["new_revision"]:
            out.add(f"bom:{b['assembly']}:stale_revision")
    for inv in t.get_inventory(c["tenant_id"], c["part_number"]):
        if inv["revision"] == c["old_revision"] and inv["qty_on_hand"] > 0 and not c["use_up_allowed"]:
            out.add(f"inventory:{c['part_number']}:{inv['revision']}:quarantine")
    for po in t.get_purchase_orders(c["tenant_id"], c["part_number"]):
        if po["revision"] == c["old_revision"] and po["status"] in {"OPEN", "SHIPPED"} and po["expected_date"] and date.fromisoformat(po["expected_date"]) >= eff:
            suffix = "in_transit_old_revision" if po["status"] == "SHIPPED" else "stale_revision"
            out.add(f"po:{po['po_number']}:{suffix}")
    for wo in t.get_work_orders(c["tenant_id"], c["part_number"]):
        if wo["revision"] != c["old_revision"]:
            continue
        starts_after = bool(wo["start_date"] and date.fromisoformat(wo["start_date"]) >= eff)
        issued_high_risk = bool(wo["material_issued"] and c["severity"] in {"quality", "safety"})
        if wo["material_issued"] and (starts_after or issued_high_risk):
            out.add(f"wo:{wo['wo_number']}:issued_old_revision")
        elif starts_after:
            out.add(f"wo:{wo['wo_number']}:released_old_revision")
    for d in t.get_quality_docs(c["tenant_id"], c["part_number"]):
        if d["status"] == "ACTIVE" and d["revision"] != c["new_revision"]:
            out.add(f"quality:{d['doc_id']}:stale_revision")
    return out
