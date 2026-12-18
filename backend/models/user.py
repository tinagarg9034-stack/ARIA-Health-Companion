from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import (
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    BaseModel,
)

from models.base import UUIDSchema


# ════════════════════════════════════════════════════════════════════
# Authentication Providers
# ════════════════════════════════════════════════════════════════════

class AuthProvider(str, Enum):
    LOCAL = "local"
    GOOGLE = "google"


# ════════════════════════════════════════════════════════════════════
# User Roles
# ════════════════════════════════════════════════════════════════════

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    CARE_PROVIDER = "care_provider"


# ════════════════════════════════════════════════════════════════════
# Emotional Profiles
# ════════════════════════════════════════════════════════════════════

class EmotionalProfile(str, Enum):
    CALM = "calm"
    ANXIOUS = "anxious"
    STRESSED = "stressed"
    OPTIMISTIC = "optimistic"
    SENSITIVE = "sensitive"
    RESERVED = "reserved"


# ════════════════════════════════════════════════════════════════════
# User Preference Models
# ════════════════════════════════════════════════════════════════════

class NotificationPreferences(UUIDSchema):

    email_notifications: bool = True

    push_notifications: bool = True

    emergency_alerts: bool = True

    medication_reminders: bool = True

    wellness_nudges: bool = True

    quiet_hours_enabled: bool = False

    quiet_hour_start: int = Field(
        default=22,
        ge=0,
        le=23,
    )

    quiet_hour_end: int = Field(
        default=7,
        ge=0,
        le=23,
    )


class WellnessPreferences(UUIDSchema):

    preferred_workout_types: List[str] = Field(
        default_factory=list
    )

    sleep_goal_hours: float = Field(
        default=8,
        ge=1,
        le=24,
    )

    hydration_goal_liters: float = Field(
        default=2.5,
        ge=0.5,
        le=10,
    )

    mindfulness_enabled: bool = True

    proactive_health_monitoring: bool = True

    ai_health_suggestions: bool = True


class ConversationalPreferences(UUIDSchema):

    preferred_tone: str = "empathetic"

    preferred_response_length: str = "balanced"

    multilingual_mode: bool = True

    voice_responses_enabled: bool = True

    ai_memory_enabled: bool = True

    contextual_recall_enabled: bool = True


# ════════════════════════════════════════════════════════════════════
# Base User Schema
# ════════════════════════════════════════════════════════════════════

class UserBase(UUIDSchema):

    full_name: str = Field(
        min_length=2,
        max_length=120,
    )

    email: EmailStr

    profile_image: Optional[str] = None

    preferred_language: str = Field(
        default="en",
        min_length=2,
        max_length=10,
    )

    timezone: str = Field(
        default="UTC",
        min_length=2,
        max_length=100,
    )

    emotional_profile: EmotionalProfile = (
        EmotionalProfile.CALM
    )

    notification_preferences: Dict[str, Any] = (
        Field(default_factory=dict)
    )

    wellness_preferences: Dict[str, Any] = (
        Field(default_factory=dict)
    )

    conversational_preferences: Dict[str, Any] = (
        Field(default_factory=dict)
    )

    last_login_at: Optional[datetime] = None

    model_config = ConfigDict(
        use_enum_values=True,
        from_attributes=True,
    )

    @field_validator("full_name")
    @classmethod
    def validate_full_name(
        cls,
        value: str,
    ) -> str:

        cleaned = value.strip()

        if len(cleaned) < 2:

            raise ValueError(
                "Full name too short"
            )

        return cleaned

    @field_validator("timezone")
    @classmethod
    def validate_timezone(
        cls,
        value: str,
    ) -> str:

        return value.strip()


# ════════════════════════════════════════════════════════════════════
# Internal Database User Model
# ════════════════════════════════════════════════════════════════════

class UserInDB(UserBase):

    hashed_password: Optional[str] = None

    auth_provider: AuthProvider = (
        AuthProvider.LOCAL
    )

    google_id: Optional[str] = None

    is_verified: bool = False

    is_active: bool = True

    role: UserRole = UserRole.USER


# ════════════════════════════════════════════════════════════════════
# Registration Schema
# ════════════════════════════════════════════════════════════════════

class UserCreate(UUIDSchema):

    full_name: str = Field(
        min_length=2,
        max_length=120,
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )

    preferred_language: str = "en"

    timezone: str = "UTC"


# ════════════════════════════════════════════════════════════════════
# User Update Schema
# ════════════════════════════════════════════════════════════════════

class UserUpdate(UUIDSchema):

    full_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=120,
    )

    profile_image: Optional[str] = None

    preferred_language: Optional[str] = None

    timezone: Optional[str] = None

    emotional_profile: Optional[
        EmotionalProfile
    ] = None

    notification_preferences: Optional[
        Dict[str, Any]
    ] = None

    wellness_preferences: Optional[
        Dict[str, Any]
    ] = None

    conversational_preferences: Optional[
        Dict[str, Any]
    ] = None


# ════════════════════════════════════════════════════════════════════
# Public Safe User Schema
# ════════════════════════════════════════════════════════════════════

class UserPublic(UserBase):

    auth_provider: AuthProvider

    is_verified: bool

    is_active: bool

    role: UserRole


# ════════════════════════════════════════════════════════════════════
# Auth Response Schema
# ════════════════════════════════════════════════════════════════════

class AuthenticatedUserResponse(BaseModel):

    access_token: str

    refresh_token: str

    token_type: str = "bearer"

    expires_in: int

    user: UserPublic


# ════════════════════════════════════════════════════════════════════
# Lightweight Session Schema
# ════════════════════════════════════════════════════════════════════

class UserSession(BaseModel):

    user_id: UUID

    email: EmailStr

    role: UserRole

    auth_provider: AuthProvider

    issued_at: datetime = Field(
        default_factory=lambda:
        datetime.now(timezone.utc)
    )

    expires_at: Optional[datetime] = None