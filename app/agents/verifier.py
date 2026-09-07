from __future__ import annotations

from app.schemas.manufacturing import EngineeringChange, EvidenceItem, Recommendation, TraceEvent


class IndependentVerifier:
    name = "Independent Verifier"

    def run(self, change: EngineeringChange, evidence: list[EvidenceItem], recs: list[Recommendation], step: int) -> tuple[list[str], TraceEvent]:
        warnings: list[str] = []
        seen: set[str] = set()
        evidence_ids = {e.impact_id for e in evidence}

        for e in evidence:
            if e.impact_id in seen:
                warnings.append(f"Duplicate impact id: {e.impact_id}")
            seen.add(e.impact_id)
            if not e.source_record:
                warnings.append(f"Unsupported finding (no source record): {e.impact_id}")
            if e.expected is None or e.observed is None:
                warnings.append(f"Finding lacks explicit expected/observed values: {e.impact_id}")

        for r in recs:
            missing = [eid for eid in r.evidence_ids if eid not in evidence_ids]
            if missing:
                warnings.append(f"Recommendation cites missing evidence: {missing}")
            if not r.requires_human_approval:
                warnings.append("Consequential recommendation lacks human approval gate")

        trace = TraceEvent(
            step=step,
            agent=self.name,
            decision="Challenge every finding for source support, uniqueness, and approval safety.",
            tool="evidence_validation",
            result_summary=("PASS" if not warnings else f"{len(warnings)} warning(s)"),
        )
        return warnings, trace
