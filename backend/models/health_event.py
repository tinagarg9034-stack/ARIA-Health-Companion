from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


# ════════════════════════════════════════════════════════════════════
# Enums
# ════════════════════════════════════════════════════════════════════

class HealthEventType(str, Enum):
    SYMPTOM = "symptom"
    WELLNESS = "wellness"
    EMOTIONAL = "emotional"
    BEHAVIORAL = "behavioral"
    MEDICATION = "medication"
    EMERGENCY = "emergency"
    SLEEP = "sleep"
    FITNESS = "fitness"
    NUTRITION = "nutrition"
    CHECKIN = "checkin"
    AI_ANALYSIS = "ai_analysis"


class SeverityLevel(str, Enum):
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class RiskLevel(str, Enum):
    SAFE = "safe"
    MONITOR = "monitor"
    ELEVATED = "elevated"
    HIGH = "high"
    EMERGENCY = "emergency"


class EmotionalState(str, Enum):
    CALM = "calm"
    HAPPY = "happy"
    ANXIOUS = "anxious"
    STRESSED = "stressed"
    SAD = "sad"
    OVERWHELMED = "overwhelmed"
    DEPRESSED = "depressed"
    PANICKED = "panicked"
    MOTIVATED = "motivated"
    FATIGUED = "fatigued"
    NEUTRAL = "neutral"


# ════════════════════════════════════════════════════════════════════
# Metadata Schemas
# ════════════════════════════════════════════════════════════════════

class VoiceMetadata(BaseModel):
    """
    Metadata extracted from voice interactions.
    """

    duration_seconds: Optional[float] = Field(
        default=None,
        ge=0,
    )

    transcript_confidence: Optional[float] = Field(
        default=None,
        ge=0,
        le=1,
    )

    detected_emotion: Optional[str] = None

    speech_speed_wpm: Optional[float] = Field(
        default=None,
        ge=0,
    )

    pauses_detected: Optional[int] = Field(
        default=0,
        ge=0,
    )

    language_detected: Optional[str] = Field(
        default=None,
        max_length=20,
    )

    audio_quality_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=1,
    )

    model_config = ConfigDict(
        extra="ignore",
        frozen=False,
    )


class ImageMetadata(BaseModel):
    """
    Metadata for uploaded images/reports.
    """

    image_count: int = Field(
        default=0,
        ge=0,
    )

    contains_medical_document: bool = False

    ocr_processed: bool = False

    extracted_text_preview: Optional[str] = Field(
        default=None,
        max_length=3000,
    )

    ai_visual_labels: List[str] = Field(
        default_factory=list,
    )

    resolution: Optional[str] = Field(
        default=None,
        max_length=50,
    )

    model_config = ConfigDict(
        extra="ignore",
    )


# ════════════════════════════════════════════════════════════════════
# Base Health Event Schema
# ════════════════════════════════════════════════════════════════════

class HealthEventBase(BaseModel):
    """
    Core schema powering AI wellness intelligence.
    """

    title: str = Field(
        ...,
        min_length=3,
        max_length=200,
    )

    description: Optional[str] = Field(
        default=None,
        max_length=5000,
    )

    symptoms: List[str] = Field(
        default_factory=list,
        max_length=50,
    )

    emotional_state: Optional[EmotionalState] = None

    severity: SeverityLevel = SeverityLevel.LOW

    event_type: HealthEventType

    detected_patterns: List[str] = Field(
        default_factory=list,
        max_length=50,
    )

    ai_insights: List[str] = Field(
        default_factory=list,
        max_length=50,
    )

    risk_level: RiskLevel = RiskLevel.SAFE

    emergency_flag: bool = False

    medications: List[str] = Field(
        default_factory=list,
        max_length=50,
    )

    wellness_tags: List[str] = Field(
        default_factory=list,
        max_length=50,
    )

    voice_metadata: Optional[VoiceMetadata] = None

    image_metadata: Optional[ImageMetadata] = None

    language: str = Field(
        default="en",
        min_length=2,
        max_length=10,
    )

    contextual_memory_refs: List[str] = Field(
        default_factory=list,
        description="Vector memory references for contextual AI recall.",
    )

    behavioral_markers: Dict[str, Any] = Field(
        default_factory=dict,
        description="Behavioral analysis metadata for AI pattern systems.",
    )

    multimodal_analysis: Dict[str, Any] = Field(
        default_factory=dict,
        description="AI multimodal reasoning outputs.",
    )

    escalation_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Emergency escalation workflow metadata.",
    )

    model_config = ConfigDict(
        extra="ignore",
        validate_assignment=True,
        arbitrary_types_allowed=True,
        str_strip_whitespace=True,
    )

    # ════════════════════════════════════════════════════════════════
    # Validators
    # ════════════════════════════════════════════════════════════════

    @field_validator(
        "symptoms",
        "detected_patterns",
        "ai_insights",
        "medications",
        "wellness_tags",
        mode="before",
    )
    @classmethod
    def normalize_string_lists(cls, value: Any) -> List[str]:
        if not value:
            return []

        if not isinstance(value, list):
            raise ValueError("Expected a list.")

        normalized = []

        for item in value:
            if not item:
                continue

            cleaned = str(item).strip()

            if cleaned:
                normalized.append(cleaned)

        return list(dict.fromkeys(normalized))

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        cleaned = value.strip()

        if len(cleaned) < 3:
            raise ValueError("Title is too short.")

        return cleaned

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        return value.lower().strip()


# ════════════════════════════════════════════════════════════════════
# Create Schema
# ════════════════════════════════════════════════════════════════════

class HealthEventCreate(HealthEventBase):
    """
    Schema used for health event creation.
    """

    user_id: UUID


# ════════════════════════════════════════════════════════════════════
# Update Schema
# ════════════════════════════════════════════════════════════════════

class HealthEventUpdate(BaseModel):
    """
    Partial update schema for health events.
    """

    title: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=200,
    )

    description: Optional[str] = Field(
        default=None,
        max_length=5000,
    )

    symptoms: Optional[List[str]] = None

    emotional_state: Optional[EmotionalState] = None

    severity: Optional[SeverityLevel] = None

    detected_patterns: Optional[List[str]] = None

    ai_insights: Optional[List[str]] = None

    risk_level: Optional[RiskLevel] = None

    emergency_flag: Optional[bool] = None

    medications: Optional[List[str]] = None

    wellness_tags: Optional[List[str]] = None

    voice_metadata: Optional[VoiceMetadata] = None

    image_metadata: Optional[ImageMetadata] = None

    behavioral_markers: Optional[Dict[str, Any]] = None

    multimodal_analysis: Optional[Dict[str, Any]] = None

    escalation_metadata: Optional[Dict[str, Any]] = None

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    model_config = ConfigDict(
        extra="ignore",
        validate_assignment=True,
    )


# ════════════════════════════════════════════════════════════════════
# Database / Response Schema
# ════════════════════════════════════════════════════════════════════

class HealthEventResponse(HealthEventBase):
    """
    Full production response schema.
    """

    id: UUID

    user_id: UUID

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    recurrence_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=1,
    )

    emotional_trend_score: Optional[float] = Field(
        default=None,
        ge=-1,
        le=1,
    )

    ai_priority_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=1,
    )

    requires_followup: bool = False

    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore",
        validate_assignment=True,
    )


# ════════════════════════════════════════════════════════════════════
# Analytics / AI Schemas
# ════════════════════════════════════════════════════════════════════

class HealthPatternSummary(BaseModel):
    """
    AI-generated health pattern intelligence summary.
    """

    recurring_symptoms: List[str] = Field(default_factory=list)

    emotional_trends: List[str] = Field(default_factory=list)

    wellness_recommendations: List[str] = Field(default_factory=list)

    escalation_risk_detected: bool = False

    ai_context_summary: Optional[str] = None

    model_config = ConfigDict(
        extra="ignore",
    )