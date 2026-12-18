from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import Field

from models.base import UUIDSchema


class RiskSeverity(str, Enum):
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class RiskType(str, Enum):
    HEALTH = "health"
    EMOTIONAL = "emotional"
    CARDIAC = "cardiac"
    RESPIRATORY = "respiratory"
    MENTAL = "mental"
    EMERGENCY = "emergency"


class RiskAssessment(UUIDSchema):
    user_id: UUID

    risk_type: RiskType

    severity: RiskSeverity

    risk_score: float = Field(
        ge=0,
        le=100,
    )

    ai_analysis: str

    anomaly_detected: bool = False

    escalation_required: bool = False

    emergency_triggered: bool = False

    confidence_score: float = Field(
        ge=0,
        le=1,
    )

    detected_patterns: List[str] = Field(
        default_factory=list
    )

    recommendations: List[str] = Field(
        default_factory=list
    )

    assessed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )