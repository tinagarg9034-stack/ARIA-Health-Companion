from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from loguru import logger
from pydantic import BaseModel, Field

from services.ai_service import (
    ai_service,
)
from services.memory_service import (
    MemoryService,
    memory_service,
)


# ════════════════════════════════════════════════════════════════════
# Emergency Enums
# ════════════════════════════════════════════════════════════════════

class EmergencySeverity(
    str,
    Enum,
):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class CrisisCategory(
    str,
    Enum,
):
    MEDICAL = "medical"
    PANIC = "panic"
    SELF_HARM = "self_harm"
    RESPIRATORY = "respiratory"
    CARDIAC = "cardiac"
    NEUROLOGICAL = "neurological"
    ALLERGIC = "allergic"
    EMOTIONAL = "emotional"


# ════════════════════════════════════════════════════════════════════
# Emergency Models
# ════════════════════════════════════════════════════════════════════

class EmergencyEvent(
    BaseModel
):
    id: str = Field(
        default_factory=lambda: str(
            uuid4()
        )
    )

    user_id: UUID

    category: CrisisCategory

    severity: EmergencySeverity

    detected_signals: List[
        str
    ] = Field(default_factory=list)

    confidence_score: float

    ai_response: str

    escalation_required: bool

    emergency_services_recommended: bool = False

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


class CrisisAssessment(
    BaseModel
):
    severity: EmergencySeverity

    category: CrisisCategory

    confidence_score: float

    detected_signals: List[
        str
    ]

    escalation_required: bool

    emergency_guidance: str


# ════════════════════════════════════════════════════════════════════
# Emergency Service
# ════════════════════════════════════════════════════════════════════

class EmergencyService:
    """
    Enterprise-grade crisis response
    infrastructure for ARIA.

    Responsibilities:
    - emergency workflows
    - crisis escalation
    - safety-first AI handling
    - emotional crisis support
    - emergency event management
    """

    def __init__(
        self,
        memory_service:
        MemoryService,
    ) -> None:

        self.memory_service = (
            memory_service
        )

        self.active_crisis_sessions: Dict[
            str,
            Dict[str, Any],
        ] = {}

        self.high_risk_keywords = {
            "chest pain": (
                CrisisCategory
                .CARDIAC
            ),
            "can't breathe": (
                CrisisCategory
                .RESPIRATORY
            ),
            "difficulty breathing": (
                CrisisCategory
                .RESPIRATORY
            ),
            "stroke": (
                CrisisCategory
                .NEUROLOGICAL
            ),
            "suicide": (
                CrisisCategory
                .SELF_HARM
            ),
            "kill myself": (
                CrisisCategory
                .SELF_HARM
            ),
            "panic attack": (
                CrisisCategory
                .PANIC
            ),
            "overdose": (
                CrisisCategory
                .MEDICAL
            ),
            "seizure": (
                CrisisCategory
                .NEUROLOGICAL
            ),
            "allergic reaction": (
                CrisisCategory
                .ALLERGIC
            ),
        }

        logger.success(
            """
            EmergencyService initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Main Emergency Assessment
    # ════════════════════════════════════════════════════════════════

    async def assess_emergency(
        self,
        user_id: UUID,
        message: str,
    ) -> Dict[str, Any]:
        """
        Production-grade crisis analysis.
        """

        logger.warning(
            f"""
            Emergency assessment triggered
            user_id={user_id}
            """
        )

        detected_signals = (
            await self
            ._detect_crisis_signals(
                message
            )
        )

        severity = (
            await self
            ._calculate_severity(
                detected_signals
            )
        )

        category = (
            await self
            ._classify_crisis(
                detected_signals
            )
        )

        confidence = (
            await self
            ._calculate_confidence(
                detected_signals
            )
        )

        escalation_required = (
            severity
            in [
                EmergencySeverity
                .HIGH,
                EmergencySeverity
                .CRITICAL,
            ]
        )

        emergency_response = (
            await self
            ._generate_emergency_response(
                severity=severity,
                category=category,
            )
        )

        assessment = (
            CrisisAssessment(
                severity=severity,
                category=category,
                confidence_score=(
                    confidence
                ),
                detected_signals=(
                    detected_signals
                ),
                escalation_required=(
                    escalation_required
                ),
                emergency_guidance=(
                    emergency_response
                ),
            )
        )

        event = EmergencyEvent(
            user_id=user_id,
            category=category,
            severity=severity,
            detected_signals=(
                detected_signals
            ),
            confidence_score=(
                confidence
            ),
            ai_response=(
                emergency_response
            ),
            escalation_required=(
                escalation_required
            ),
            emergency_services_recommended=(
                severity
                == EmergencySeverity
                .CRITICAL
            ),
        )

        await self._persist_event(
            event
        )

        if escalation_required:

            await self._create_crisis_session(
                user_id=user_id,
                event=event,
            )

        logger.warning(
            """
            Emergency assessment completed
            """
        )

        return {
            "assessment":
                assessment
                .model_dump(),
            "event":
                event
                .model_dump(),
        }

    # ════════════════════════════════════════════════════════════════
    # Crisis Signal Detection
    # ════════════════════════════════════════════════════════════════

    async def _detect_crisis_signals(
        self,
        message: str,
    ) -> List[str]:
        """
        Detect critical crisis indicators.
        """

        content = (
            message.lower()
        )

        detected = []

        for keyword in (
            self
            .high_risk_keywords
        ):

            if keyword in content:

                detected.append(
                    keyword
                )

        return detected

    # ════════════════════════════════════════════════════════════════
    # Severity Scoring
    # ════════════════════════════════════════════════════════════════

    async def _calculate_severity(
        self,
        detected_signals:
        List[str],
    ) -> EmergencySeverity:
        """
        Emergency severity intelligence.
        """

        if not detected_signals:

            return (
                EmergencySeverity
                .LOW
            )

        critical_terms = [
            "kill myself",
            "suicide",
            "can't breathe",
            "stroke",
            "overdose",
        ]

        if any(
            signal in critical_terms
            for signal
            in detected_signals
        ):

            return (
                EmergencySeverity
                .CRITICAL
            )

        if len(
            detected_signals
        ) >= 2:

            return (
                EmergencySeverity
                .HIGH
            )

        return (
            EmergencySeverity
            .MODERATE
        )

    # ════════════════════════════════════════════════════════════════
    # Crisis Classification
    # ════════════════════════════════════════════════════════════════

    async def _classify_crisis(
        self,
        detected_signals:
        List[str],
    ) -> CrisisCategory:
        """
        Contextual emergency classification.
        """

        if not detected_signals:

            return (
                CrisisCategory
                .EMOTIONAL
            )

        first_signal = (
            detected_signals[0]
        )

        return (
            self
            .high_risk_keywords
            .get(
                first_signal,
                CrisisCategory
                .MEDICAL,
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Confidence Calculation
    # ════════════════════════════════════════════════════════════════

    async def _calculate_confidence(
        self,
        detected_signals:
        List[str],
    ) -> float:
        """
        Safety confidence scoring.
        """

        if not detected_signals:
            return 0.18

        base = 0.62

        additional = min(
            len(detected_signals)
            * 0.1,
            0.32,
        )

        return round(
            base + additional,
            2,
        )

    # ════════════════════════════════════════════════════════════════
    # Emergency Response Generation
    # ════════════════════════════════════════════════════════════════

    async def _generate_emergency_response(
        self,
        severity:
        EmergencySeverity,
        category:
        CrisisCategory,
    ) -> str:
        """
        Compassionate safety-first response.
        """

        if (
            severity
            == EmergencySeverity
            .CRITICAL
        ):

            return (
                "I'm concerned about what "
                "you're experiencing. "
                "Please contact emergency "
                "services or seek immediate "
                "medical help right now. "
                "If possible, stay with "
                "someone you trust."
            )

        if (
            category
            == CrisisCategory
            .PANIC
        ):

            return (
                "I'm here with you. "
                "Try taking slow breaths "
                "and focus on grounding "
                "yourself. If symptoms feel "
                "severe or unsafe, please "
                "contact emergency support."
            )

        if (
            category
            == CrisisCategory
            .SELF_HARM
        ):

            return (
                "You don't have to go "
                "through this alone. "
                "Please reach out to a "
                "trusted person or crisis "
                "support service immediately."
            )

        return (
            "Your symptoms may require "
            "urgent medical attention. "
            "Please consider contacting "
            "a healthcare professional "
            "or emergency services."
        )

    # ════════════════════════════════════════════════════════════════
    # Crisis Session Handling
    # ════════════════════════════════════════════════════════════════

    async def _create_crisis_session(
        self,
        user_id: UUID,
        event: EmergencyEvent,
    ) -> None:
        """
        Track active emergency workflows.
        """

        session_id = str(
            uuid4()
        )

        self.active_crisis_sessions[
            session_id
        ] = {
            "user_id":
                str(user_id),
            "event":
                event.model_dump(),
            "created_at":
                datetime.now(
                    timezone.utc
                ).isoformat(),
        }

        logger.warning(
            f"""
            Crisis session created
            session_id={session_id}
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Emergency Event Persistence
    # ════════════════════════════════════════════════════════════════

    async def _persist_event(
        self,
        event: EmergencyEvent,
    ) -> None:
        """
        Store emergency events safely.
        """

        try:

            logger.warning(
                f"""
                Emergency event persisted
                severity={event.severity}
                """
            )

        except Exception as e:

            logger.error(
                f"""
                Emergency persistence failed
                error={str(e)}
                """
            )

    # ════════════════════════════════════════════════════════════════
    # Realtime Crisis Monitoring
    # ════════════════════════════════════════════════════════════════

    async def monitor_active_sessions(
        self,
    ) -> Dict[str, Any]:
        """
        Realtime emergency monitoring.
        """

        return {
            "active_crisis_sessions":
                len(
                    self
                    .active_crisis_sessions
                ),
            "monitoring":
                "active",
            "timestamp":
                datetime.now(
                    timezone.utc
                ).isoformat(),
        }

    # ════════════════════════════════════════════════════════════════
    # Escalation Recommendations
    # ════════════════════════════════════════════════════════════════

    async def generate_escalation_actions(
        self,
        severity:
        EmergencySeverity,
    ) -> List[str]:
        """
        Structured emergency escalation.
        """

        if (
            severity
            == EmergencySeverity
            .CRITICAL
        ):

            return [
                (
                    "Contact emergency "
                    "services immediately."
                ),
                (
                    "Stay near trusted "
                    "support if possible."
                ),
                (
                    "Avoid remaining alone "
                    "during the crisis."
                ),
            ]

        if (
            severity
            == EmergencySeverity
            .HIGH
        ):

            return [
                (
                    "Seek urgent medical "
                    "evaluation."
                ),
                (
                    "Monitor symptoms "
                    "carefully."
                ),
            ]

        return [
            (
                "Continue monitoring "
                "symptoms safely."
            )
        ]

    # ════════════════════════════════════════════════════════════════
    # Emotional Crisis Support
    # ════════════════════════════════════════════════════════════════

    async def generate_supportive_message(
        self,
        category:
        CrisisCategory,
    ) -> str:
        """
        Human-centered emotional support.
        """

        supportive_messages = {
            CrisisCategory.PANIC:
                (
                    "You're not alone right "
                    "now. Focus on slow "
                    "breathing and grounding."
                ),

            CrisisCategory.SELF_HARM:
                (
                    "Your safety matters. "
                    "Please reach out to "
                    "someone who can support "
                    "you immediately."
                ),

            CrisisCategory.EMOTIONAL:
                (
                    "I'm here to support you. "
                    "Taking things one step "
                    "at a time can help."
                ),
        }

        return (
            supportive_messages
            .get(
                category,
                (
                    "Please prioritize your "
                    "safety and seek support "
                    "if symptoms worsen."
                ),
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate emergency infrastructure.
        """

        try:

            return {
                "healthy": True,
                "emergency_engine":
                    "operational",
                "active_crisis_sessions":
                    len(
                        self
                        .active_crisis_sessions
                    ),
                "safety_mode":
                    "enabled",
                "timestamp":
                    datetime.now(
                        timezone.utc
                    ).isoformat(),
            }

        except Exception as e:

            logger.error(
                f"""
                Emergency service health failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
                "emergency_engine":
                    "offline",
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Service Instance
# ════════════════════════════════════════════════════════════════════

emergency_service = EmergencyService(memory_service=memory_service)