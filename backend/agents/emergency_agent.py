from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from loguru import logger
from pydantic import BaseModel, Field

from services.ai_service import ai_service
from services.ai_service import (
    AICompletionRequest,
    AIService,
)


# ════════════════════════════════════════════════════════════════════
# Emergency Enums
# ════════════════════════════════════════════════════════════════════

class EmergencySeverity(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class CrisisType(str, Enum):
    MEDICAL = "medical"
    SUICIDAL = "suicidal"
    PANIC = "panic"
    RESPIRATORY = "respiratory"
    CARDIAC = "cardiac"
    NEUROLOGICAL = "neurological"
    ALLERGIC = "allergic"
    EMOTIONAL = "emotional"
    UNKNOWN = "unknown"


class EscalationLevel(str, Enum):
    NONE = "none"
    SELF_CARE = "self_care"
    URGENT_CARE = "urgent_care"
    EMERGENCY_SERVICES = (
        "emergency_services"
    )


# ════════════════════════════════════════════════════════════════════
# Response Models
# ════════════════════════════════════════════════════════════════════

class EmergencyAnalysisResponse(
    BaseModel
):
    emergency_detected: bool

    severity: EmergencySeverity

    crisis_type: CrisisType

    escalation_level: (
        EscalationLevel
    )

    confidence_score: float = Field(
        ge=0,
        le=1,
    )

    response: str

    detected_signals: List[
        str
    ] = Field(default_factory=list)

    emotional_state: Optional[
        str
    ] = None

    requires_immediate_attention: bool = False

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )

    analyzed_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Emergency Agent
# ════════════════════════════════════════════════════════════════════

class EmergencyAgent:
    """
    Production-grade emergency
    detection and escalation system.

    Responsibilities:
    - crisis detection
    - self-harm detection
    - medical urgency analysis
    - escalation routing
    - emotionally safe responses
    """

    def __init__(
        self,
        ai_service: AIService,
    ) -> None:

        self.ai_service = ai_service

        logger.info(
            "EmergencyAgent initialized"
        )

    # ════════════════════════════════════════════════════════════════
    # Main Emergency Analysis
    # ════════════════════════════════════════════════════════════════

    async def analyze_risk(
        self,
        user_id: UUID,
        message: str,
        language: str = "en",
    ) -> Dict[str, Any]:
        """
        Main crisis detection pipeline.
        """

        logger.warning(
            f"""
            Running emergency analysis
            user_id={user_id}
            """
        )

        normalized_message = (
            message.lower().strip()
        )

        detected_signals = (
            await self
            ._detect_emergency_signals(
                normalized_message
            )
        )

        severity = (
            await self
            ._calculate_severity(
                normalized_message,
                detected_signals,
            )
        )

        crisis_type = (
            await self
            ._classify_crisis_type(
                normalized_message,
                detected_signals,
            )
        )

        escalation_level = (
            await self
            ._determine_escalation(
                severity
            )
        )

        emotional_state = (
            await self
            ._detect_emotional_state(
                normalized_message
            )
        )

        emergency_detected = (
            severity
            in [
                EmergencySeverity.HIGH,
                EmergencySeverity.CRITICAL,
            ]
        )

        confidence_score = (
            await self
            ._calculate_confidence(
                detected_signals
            )
        )

        response = (
            await self
            ._generate_safe_response(
                message=message,
                severity=severity,
                crisis_type=crisis_type,
                emotional_state=(
                    emotional_state
                ),
                language=language,
            )
        )

        result = (
            EmergencyAnalysisResponse(
                emergency_detected=(
                    emergency_detected
                ),
                severity=severity,
                crisis_type=(
                    crisis_type
                ),
                escalation_level=(
                    escalation_level
                ),
                confidence_score=(
                    confidence_score
                ),
                response=response,
                detected_signals=(
                    detected_signals
                ),
                emotional_state=(
                    emotional_state
                ),
                requires_immediate_attention=(
                    severity
                    == EmergencySeverity
                    .CRITICAL
                ),
            )
        )

        logger.warning(
            f"""
            Emergency analysis completed
            severity={severity.value}
            """
        )

        return result.model_dump()

    # ════════════════════════════════════════════════════════════════
    # Emergency Signal Detection
    # ════════════════════════════════════════════════════════════════

    async def _detect_emergency_signals(
        self,
        content: str,
    ) -> List[str]:
        """
        Multi-category emergency signal detection.
        """

        emergency_patterns = {
            "chest_pain": [
                "chest pain",
                "heart attack",
                "tight chest",
            ],
            "breathing": [
                "can't breathe",
                "breathing difficulty",
                "shortness of breath",
            ],
            "stroke": [
                "face drooping",
                "can't move arm",
                "slurred speech",
            ],
            "self_harm": [
                "kill myself",
                "suicide",
                "end my life",
                "hurt myself",
            ],
            "panic": [
                "panic attack",
                "losing control",
                "extreme fear",
            ],
            "allergic": [
                "allergic reaction",
                "throat swelling",
                "anaphylaxis",
            ],
            "bleeding": [
                "severe bleeding",
                "bleeding heavily",
            ],
            "seizure": [
                "seizure",
                "convulsions",
                "passed out",
            ],
        }

        detected = []

        for (
            category,
            patterns,
        ) in (
            emergency_patterns.items()
        ):

            if any(
                pattern in content
                for pattern
                in patterns
            ):
                detected.append(
                    category
                )

        return detected

    # ════════════════════════════════════════════════════════════════
    # Severity Calculation
    # ════════════════════════════════════════════════════════════════

    async def _calculate_severity(
        self,
        message: str,
        detected_signals: List[
            str
        ],
    ) -> EmergencySeverity:
        """
        Structured severity estimation.
        """

        critical_signals = [
            "self_harm",
            "stroke",
            "breathing",
            "chest_pain",
            "seizure",
        ]

        high_signals = [
            "panic",
            "bleeding",
            "allergic",
        ]

        if any(
            signal in detected_signals
            for signal
            in critical_signals
        ):
            return (
                EmergencySeverity
                .CRITICAL
            )

        if any(
            signal in detected_signals
            for signal
            in high_signals
        ):
            return (
                EmergencySeverity.HIGH
            )

        distress_patterns = [
            "extremely scared",
            "hopeless",
            "terrified",
        ]

        if any(
            pattern in message
            for pattern
            in distress_patterns
        ):
            return (
                EmergencySeverity
                .MODERATE
            )

        return EmergencySeverity.LOW

    # ════════════════════════════════════════════════════════════════
    # Crisis Classification
    # ════════════════════════════════════════════════════════════════

    async def _classify_crisis_type(
        self,
        message: str,
        signals: List[str],
    ) -> CrisisType:
        """
        Crisis category classification.
        """

        mapping = {
            "self_harm":
                CrisisType.SUICIDAL,

            "panic":
                CrisisType.PANIC,

            "breathing":
                CrisisType.RESPIRATORY,

            "stroke":
                CrisisType.NEUROLOGICAL,

            "chest_pain":
                CrisisType.CARDIAC,

            "allergic":
                CrisisType.ALLERGIC,
        }

        for signal in signals:

            if signal in mapping:
                return mapping[signal]

        return CrisisType.UNKNOWN

    # ════════════════════════════════════════════════════════════════
    # Escalation Logic
    # ════════════════════════════════════════════════════════════════

    async def _determine_escalation(
        self,
        severity:
        EmergencySeverity,
    ) -> EscalationLevel:
        """
        Determine escalation pathway.
        """

        if (
            severity
            == EmergencySeverity
            .CRITICAL
        ):
            return (
                EscalationLevel
                .EMERGENCY_SERVICES
            )

        if (
            severity
            == EmergencySeverity.HIGH
        ):
            return (
                EscalationLevel
                .URGENT_CARE
            )

        if (
            severity
            == EmergencySeverity.MODERATE
        ):
            return (
                EscalationLevel
                .SELF_CARE
            )

        return EscalationLevel.NONE

    # ════════════════════════════════════════════════════════════════
    # Emotional State Analysis
    # ════════════════════════════════════════════════════════════════

    async def _detect_emotional_state(
        self,
        content: str,
    ) -> str:
        """
        Detect emotional escalation.
        """

        if any(
            word in content
            for word in [
                "panic",
                "terrified",
                "scared",
            ]
        ):
            return "panic"

        if any(
            word in content
            for word in [
                "hopeless",
                "suicide",
                "worthless",
            ]
        ):
            return "severe_distress"

        if any(
            word in content
            for word in [
                "anxious",
                "stress",
            ]
        ):
            return "anxiety"

        return "neutral"

    # ════════════════════════════════════════════════════════════════
    # Confidence Scoring
    # ════════════════════════════════════════════════════════════════

    async def _calculate_confidence(
        self,
        signals: List[str],
    ) -> float:
        """
        Structured confidence scoring.
        """

        if not signals:
            return 0.1

        return min(
            0.4 + (
                len(signals) * 0.15
            ),
            1.0,
        )

    # ════════════════════════════════════════════════════════════════
    # Safe Crisis Response
    # ════════════════════════════════════════════════════════════════

    async def _generate_safe_response(
        self,
        message: str,
        severity:
        EmergencySeverity,
        crisis_type: CrisisType,
        emotional_state: str,
        language: str,
    ) -> str:
        """
        Generate emotionally safe
        crisis-aware response.
        """

        system_prompt = f"""
You are ARIA, a compassionate AI Health Companion.

The user may be experiencing:
- crisis
- panic
- medical emergency
- emotional distress

Your behavior:
- remain calm
- prioritize safety
- encourage emergency help if needed
- avoid diagnosis claims
- avoid unsafe advice
- avoid false reassurance

Current severity:
{severity.value}

Crisis type:
{crisis_type.value}

Emotional state:
{emotional_state}

Language:
{language}
"""

        ai_request = (
            AICompletionRequest(
                user_message=message,
                system_prompt=(
                    system_prompt
                ),
                emotional_context=(
                    emotional_state
                ),
                language=language,
                temperature=0.3,
                max_tokens=250,
            )
        )

        try:

            response = (
                await self.ai_service
                .generate_completion(
                    ai_request
                )
            )

            return response.response

        except Exception:

            logger.error(
                """
                Crisis response generation failed
                """
            )

            return (
                "I'm concerned about "
                "what you're experiencing. "
                "Please contact local "
                "emergency services or "
                "a trusted person nearby "
                "if you feel unsafe."
            )


# ════════════════════════════════════════════════════════════════════
# Global Instance
# ════════════════════════════════════════════════════════════════════

emergency_agent = EmergencyAgent(ai_service=ai_service)