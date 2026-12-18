from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional
from uuid import UUID

from pydantic import Field

from models.base import UUIDSchema


class MemoryType(str, Enum):
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"
    EPISODIC = "episodic"
    HEALTH = "health"


class EmotionalContext(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    STRESSED = "stressed"
    ANXIOUS = "anxious"


class ContextData(UUIDSchema):
    user_id: UUID

    memory_type: MemoryType

    conversation_id: Optional[str] = None

    content: str = Field(
        min_length=1,
        max_length=10000,
    )

    embedding_id: Optional[str] = None

    embedding_metadata: Dict = Field(
        default_factory=dict
    )

    emotional_context: EmotionalContext = (
        EmotionalContext.NEUTRAL
    )

    health_patterns: List[str] = Field(
        default_factory=list
    )

    contextual_insights: List[str] = Field(
        default_factory=list
    )

    user_preferences: Dict = Field(
        default_factory=dict
    )

    ai_generated_summary: Optional[str] = None

    importance_score: float = Field(
        default=0.5,
        ge=0,
        le=1,
    )

    vector_ready: bool = True

    expires_at: Optional[datetime] = None

    last_accessed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )