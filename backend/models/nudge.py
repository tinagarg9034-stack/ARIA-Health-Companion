from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import Field

from models.base import UUIDSchema


class NudgeType(str, Enum):
    HYDRATION = "hydration"
    MEDICATION = "medication"
    WELLNESS = "wellness"
    EXERCISE = "exercise"
    SLEEP = "sleep"
    CUSTOM = "custom"


class NudgePriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Nudge(UUIDSchema):
    user_id: UUID

    title: str = Field(
        min_length=3,
        max_length=200,
    )

    message: str = Field(
        min_length=3,
        max_length=2000,
    )

    nudge_type: NudgeType

    priority: NudgePriority = NudgePriority.MEDIUM

    ai_generated: bool = True

    scheduled_for: Optional[datetime] = None

    is_completed: bool = False

    completed_at: Optional[datetime] = None

    recurrence_rule: Optional[str] = None

    recommendation_source: Optional[str] = None