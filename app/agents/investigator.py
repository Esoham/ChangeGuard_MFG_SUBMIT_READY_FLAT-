from __future__ import annotations

from datetime import date

from app.schemas.manufacturing import EngineeringChange, EvidenceItem, TraceEvent
from app.tools.manufacturing_tools import ManufacturingTools


class ReconciliationInvestigator:
    name = "Impact & Reconciliation Investigator"

    def __init__(self, tools: ManufacturingTools):
        self.tools = tools

    def run(self, change: EngineeringChange, selected_tools: list[str] | None = None, start_step: int = 2) -> tuple[list[EvidenceItem], list[TraceEvent]]:
        evidence: list[EvidenceItem] = []
        trace: list[TraceEvent] = []
        step = start_step
        tenant = change.tenant_id
        part = change.part_number
        eff = change.effective_date
        selected = set(selected_tools or ["where_used", "get_inventory", "get_purchase_orders", "get_work_orders", "get_quality_docs", "get_substitution_rules"])

        # 1) BOM: revision and quantity reconciliation.
        boms = self.tools.where_used(tenant, part) if "where_used" in selected else []
        trace.append(TraceEvent(step=step, agent=self.name, decision="Check every released BOM that uses the changed part.", tool="where_used", result_summary=f"{len(boms)} BOM row(s) found")); step += 1
        for b in boms:
            if b["component_revision"] != change.new_revision:
                evidence.append(EvidenceItem(
                    impact_id=f"bom:{b['assembly']}:stale_revision", source_type="BOM", source_key=b["assembly"],
                    finding=f"Released BOM {b['assembly']} still references Rev {b['component_revision']}.",
                    expected=change.new_revision, observed=b["component_revision"], source_record=b,
                ))
            if change.new_qty is not None and float(b["qty"]) != float(change.new_qty):
                evidence.append(EvidenceItem(
                    impact_id=f"bom:{b['assembly']}:quantity_mismatch", source_type="BOM", source_key=b["assembly"],
                    finding=f"BOM quantity is {b['qty']} but the change requires {change.new_qty}.",
                    expected=str(change.new_qty), observed=str(b["qty"]), source_record=b,
                ))

        # 2) Inventory: superseded stock is critical when use-up is not allowed.
        inventory = self.tools.get_inventory(tenant, part) if "get_inventory" in selected else []
        trace.append(TraceEvent(step=step, agent=self.name, decision="Check revision-controlled on-hand inventory and disposition rules.", tool="get_inventory", result_summary=f"{len(inventory)} inventory row(s) found")); step += 1
        for inv in inventory:
            if inv["revision"] == change.old_revision and float(inv["qty_on_hand"]) > 0 and not change.use_up_allowed:
                evidence.append(EvidenceItem(
                    impact_id=f"inventory:{part}:{inv['revision']}:quarantine", source_type="Inventory", source_key=f"{part}@{inv['location']}",
                    finding=f"{inv['qty_on_hand']} unit(s) of superseded Rev {inv['revision']} remain available; use-up is not allowed.",
                    expected=f"Rev {change.new_revision} or controlled disposition", observed=f"Rev {inv['revision']} / {inv['status']}", source_record=inv,
                ))

        # 3) Purchasing: only commitments landing on/after effectivity are conflicts.
        pos = self.tools.get_purchase_orders(tenant, part) if "get_purchase_orders" in selected else []
        trace.append(TraceEvent(step=step, agent=self.name, decision="Check open and in-transit supplier commitments against effectivity.", tool="get_purchase_orders", result_summary=f"{len(pos)} purchase-order row(s) found")); step += 1
        for po in pos:
            if po["revision"] != change.old_revision or po["status"] not in {"OPEN", "SHIPPED"}:
                continue
            if po["expected_date"] and date.fromisoformat(po["expected_date"]) < eff:
                continue
            suffix = "in_transit_old_revision" if po["status"] == "SHIPPED" else "stale_revision"
            evidence.append(EvidenceItem(
                impact_id=f"po:{po['po_number']}:{suffix}", source_type="PurchaseOrder", source_key=po["po_number"],
                finding=(f"{po['po_number']} commits {po['qty']} unit(s) of Rev {po['revision']} "
                         f"with status {po['status']} after the change becomes effective."),
                expected=change.new_revision, observed=po["revision"], source_record=po,
            ))

        # 4) Production: effectivity, WIP, material issue, and serial cutover.
        wos = self.tools.get_work_orders(tenant, part) if "get_work_orders" in selected else []
        trace.append(TraceEvent(step=step, agent=self.name, decision="Check production orders, issued material, serial effectivity, and substitutions.", tool="get_work_orders", result_summary=f"{len(wos)} work-order row(s) found")); step += 1
        rules = self.tools.get_substitution_rules(tenant, part) if "get_substitution_rules" in selected else []
        allowed_pairs = {(r["substitute_part"], r["allowed_assembly"]) for r in rules}
        for wo in wos:
            sub = wo.get("substituted_part")
            if sub and (sub, wo["assembly"]) not in allowed_pairs:
                evidence.append(EvidenceItem(
                    impact_id=f"substitution:{wo['wo_number']}:unauthorized", source_type="WorkOrder", source_key=wo["wo_number"],
                    finding=f"{wo['wo_number']} uses substitute {sub}, but no rule authorizes it for {wo['assembly']}.",
                    expected="authorized assembly/substitute pair", observed=f"{wo['assembly']} / {sub}", source_record=wo,
                ))

            if wo["revision"] != change.old_revision:
                continue

            if change.serial_cutover is not None and wo["serial_start"] is not None:
                if int(wo["serial_start"]) >= change.serial_cutover:
                    evidence.append(EvidenceItem(
                        impact_id=f"wo:{wo['wo_number']}:post_cutover_old_revision", source_type="WorkOrder", source_key=wo["wo_number"],
                        finding=f"{wo['wo_number']} starts at serial {wo['serial_start']}, after cutover {change.serial_cutover}, but still uses Rev {wo['revision']}.",
                        expected=change.new_revision, observed=wo["revision"], source_record=wo,
                    ))
                continue

            starts_after = bool(wo["start_date"] and date.fromisoformat(wo["start_date"]) >= eff)
            issued_high_risk = bool(wo["material_issued"] and change.severity in {"quality", "safety"})
            if int(wo["material_issued"]) and (starts_after or issued_high_risk):
                evidence.append(EvidenceItem(
                    impact_id=f"wo:{wo['wo_number']}:issued_old_revision", source_type="WorkOrder", source_key=wo["wo_number"],
                    finding=f"{wo['wo_number']} has old-revision material issued to production.",
                    expected=change.new_revision, observed=wo["revision"], source_record=wo,
                ))
            elif starts_after:
                evidence.append(EvidenceItem(
                    impact_id=f"wo:{wo['wo_number']}:released_old_revision", source_type="WorkOrder", source_key=wo["wo_number"],
                    finding=f"{wo['wo_number']} is scheduled after effectivity but still uses Rev {wo['revision']}.",
                    expected=change.new_revision, observed=wo["revision"], source_record=wo,
                ))

        # 5) Quality documentation should be synchronized before release.
        docs = self.tools.get_quality_docs(tenant, part) if "get_quality_docs" in selected else []
        trace.append(TraceEvent(step=step, agent=self.name, decision="Check active inspection and work-instruction revisions.", tool="get_quality_docs", result_summary=f"{len(docs)} quality document row(s) found")); step += 1
        for doc in docs:
            if doc["status"] == "ACTIVE" and doc["revision"] != change.new_revision:
                evidence.append(EvidenceItem(
                    impact_id=f"quality:{doc['doc_id']}:stale_revision", source_type="QualityDocument", source_key=doc["doc_id"],
                    finding=f"Active {doc['doc_type']} {doc['doc_id']} still references Rev {doc['revision']}.",
                    expected=change.new_revision, observed=doc["revision"], source_record=doc,
                ))

        return evidence, trace
