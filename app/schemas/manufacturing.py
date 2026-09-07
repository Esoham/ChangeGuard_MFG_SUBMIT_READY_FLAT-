from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class ReleaseStatus(str, Enum):
    READY = "READY"
    HOLD = "HOLD"
    REVIEW = "REVIEW"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class EngineeringChange(BaseModel):
    change_id: str
    tenant_id: str
    part_number: str
    old_revision: str
    new_revision: str
    effective_date: date
    reason: str
    severity: Literal["normal", "quality", "safety"] = "normal"
    use_up_allowed: bool = False
    serial_cutover: int | None = None
    old_qty: float | None = None
    new_qty: float | None = None


class EvidenceItem(BaseModel):
    impact_id: str
    source_type: str
    source_key: str
    finding: str
    expected: str | None = None
    observed: str | None = None
    critical: bool = True
    confidence: float = Field(default=1.0, ge=0, le=1)
    source_record: dict[str, Any] = Field(default_factory=dict)


class Recommendation(BaseModel):
    action: str
    rationale: str
    evidence_ids: list[str] = Field(default_factory=list)
    requires_human_approval: bool = True


class TraceEvent(BaseModel):
    step: int
    agent: str
    decision: str
    tool: str | None = None
    result_summary: str | None = None


class ChangeReport(BaseModel):
    change: EngineeringChange
    release_status: ReleaseStatus
    risk_level: RiskLevel
    evidence: list[EvidenceItem]
    recommendations: list[Recommendation]
    verifier_warnings: list[str] = Field(default_factory=list)
    trace: list[TraceEvent] = Field(default_factory=list)

    @property
    def impact_ids(self) -> set[str]:
        return {item.impact_id for item in self.evidence if item.critical}
