from __future__ import annotations

from app.schemas.manufacturing import EngineeringChange, EvidenceItem, Recommendation, RiskLevel, ReleaseStatus, TraceEvent


class DispositionPlanner:
    name = "Disposition Planner"

    def run(self, change: EngineeringChange, evidence: list[EvidenceItem], step: int) -> tuple[ReleaseStatus, RiskLevel, list[Recommendation], TraceEvent]:
        ids = [e.impact_id for e in evidence]
        recs: list[Recommendation] = []

        for e in evidence:
            if e.source_type == "Inventory":
                action = f"Quarantine or disposition {e.source_key} before release."
            elif e.source_type == "PurchaseOrder":
                action = f"Review supplier commitment {e.source_key}; revise, return, or approve deviation."
            elif e.source_type == "WorkOrder":
                action = f"Place {e.source_key} on controlled review before continuing production."
            elif e.source_type == "BOM":
                action = f"Reconcile released BOM {e.source_key} with the approved engineering change."
            elif e.source_type == "QualityDocument":
                action = f"Update and approve quality document {e.source_key} before release."
            else:
                action = f"Resolve {e.source_key} before release."
            recs.append(Recommendation(action=action, rationale=e.finding, evidence_ids=[e.impact_id]))

        status = ReleaseStatus.HOLD if evidence else ReleaseStatus.READY
        if not evidence:
            risk = RiskLevel.LOW
        elif change.severity == "safety":
            risk = RiskLevel.CRITICAL
        elif change.severity == "quality" or any(i.startswith("wo:") for i in ids):
            risk = RiskLevel.HIGH
        else:
            risk = RiskLevel.MEDIUM

        trace = TraceEvent(
            step=step,
            agent=self.name,
            decision=f"Convert {len(evidence)} verified conflict(s) into a human-controlled release decision.",
            tool=None,
            result_summary=f"release_status={status.value}; risk={risk.value}; recommendations={len(recs)}",
        )
        return status, risk, recs, trace
