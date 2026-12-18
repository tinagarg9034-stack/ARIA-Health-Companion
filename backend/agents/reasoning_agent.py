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
    AIMessage,
    AIService,
)


# ════════════════════════════════════════════════════════════════════
# Reasoning Enums
# ════════════════════════════════════════════════════════════════════

class EmotionalTone(str, Enum):
    CALM = "calm"
    EMPATHETIC = "empathetic"
    SUPPORTIVE = "supportive"
    REASSURING = "reassuring"
    URGENT = "urgent"


class UrgencyLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class IntentType(str, Enum):
    GENERAL = "general"
    SYMPTOM_DISCUSSION = "symptom_discussion"
    EMOTIONAL_SUPPORT = "emotional_support"
    HEALTH_GUIDANCE = "health_guidance"
    EMERGENCY = "emergency"
    WELLNESS = "wellness"


# ════════════════════════════════════════════════════════════════════
# Request / Response Models
# ════════════════════════════════════════════════════════════════════

class ReasoningRequest(BaseModel):
    user_id: UUID

    message: str

    language: str = "en"

    emotional_context: Optional[str] = None

    conversation_history: List[
        AIMessage
    ] = Field(default_factory=list)

    memory_context: List[str] = Field(
        default_factory=list
    )

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class ReasoningResponse(BaseModel):
    response: str

    emotional_tone: EmotionalTone

    urgency_level: UrgencyLevel

    intent: IntentType

    requires_emergency_review: bool

    contextual_insights: List[str] = Field(
        default_factory=list
    )

    memory_used: bool = False

    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Reasoning Agent
# ════════════════════════════════════════════════════════════════════

class ReasoningAgent:
    """
    Core contextual reasoning engine for ARIA.

    Responsibilities:
    - contextual interpretation
    - emotional understanding
    - conversational continuity
    - symptom understanding
    - safe AI guidance
    - personalized reasoning
    """

    def __init__(
        self,
        ai_service: AIService,
        memory_agent=None,
    ) -> None:

        self.ai_service = ai_service

        self.memory_agent = memory_agent

        logger.info(
            "ReasoningAgent initialized"
        )

    # ════════════════════════════════════════════════════════════════
    # Main Reasoning Pipeline
    # ════════════════════════════════════════════════════════════════

    async def generate_response(
        self,
        user_id: UUID,
        message: str,
        language: str = "en",
        conversation_history: Optional[
            List[AIMessage]
        ] = None,
        emotional_context: Optional[
            str
        ] = None,
    ) -> Dict[str, Any]:
        """
        Main contextual reasoning pipeline.
        """

        logger.info(
            f"""
            Starting reasoning pipeline
            user_id={user_id}
            language={language}
            """
        )

        # Memory retrieval
        memory_context = (
            await self._retrieve_memory_context(
                user_id=user_id,
                query=message,
            )
        )

        # Intent analysis
        detected_intent = (
            await self._analyze_intent(
                message
            )
        )

        # Emotional analysis
        emotional_tone = (
            await self._analyze_emotion(
                message
            )
        )

        # Urgency estimation
        urgency_level = (
            await self._estimate_urgency(
                message
            )
        )

        # Contextual reasoning
        reasoning_strategy = (
            await self._build_reasoning_strategy(
                intent=detected_intent,
                emotional_tone=(
                    emotional_tone
                ),
                urgency_level=(
                    urgency_level
                ),
            )
        )

        ai_request = AICompletionRequest(
            user_message=message,
            language=language,
            emotional_context=(
                emotional_tone.value
            ),
            conversation_history=(
                conversation_history
                or []
            ),
            memory_context=(
                memory_context
            ),
            system_prompt=(
                reasoning_strategy
            ),
            metadata={
                "intent": (
                    detected_intent.value
                ),
                "urgency": (
                    urgency_level.value
                ),
            },
        )

        ai_response = (
            await self.ai_service
            .generate_completion(
                ai_request
            )
        )

        insights = (
            await self
            ._generate_contextual_insights(
                message=message,
                intent=detected_intent,
                urgency=urgency_level,
            )
        )

        reasoning_response = (
            ReasoningResponse(
                response=(
                    ai_response.response
                ),
                emotional_tone=(
                    emotional_tone
                ),
                urgency_level=(
                    urgency_level
                ),
                intent=(
                    detected_intent
                ),
                requires_emergency_review=(
                    urgency_level
                    == UrgencyLevel.CRITICAL
                ),
                contextual_insights=(
                    insights
                ),
                memory_used=(
                    len(memory_context)
                    > 0
                ),
            )
        )

        logger.info(
            """
            Reasoning completed successfully
            """
        )

        return (
            reasoning_response
            .model_dump()
        )

    # ════════════════════════════════════════════════════════════════
    # Intent Analysis
    # ════════════════════════════════════════════════════════════════

    async def _analyze_intent(
        self,
        message: str,
    ) -> IntentType:
        """
        Detect conversational intent.
        """

        lower_message = (
            message.lower()
        )

        emergency_keywords = [
            "can't breathe",
            "suicide",
            "heart attack",
            "emergency",
            "panic attack",
        ]

        emotional_keywords = [
            "sad",
            "depressed",
            "anxious",
            "stressed",
            "lonely",
        ]

        symptom_keywords = [
            "pain",
            "fever",
            "cough",
            "headache",
            "vomiting",
        ]

        if any(
            keyword in lower_message
            for keyword in emergency_keywords
        ):
            return IntentType.EMERGENCY

        if any(
            keyword in lower_message
            for keyword in emotional_keywords
        ):
            return (
                IntentType
                .EMOTIONAL_SUPPORT
            )

        if any(
            keyword in lower_message
            for keyword in symptom_keywords
        ):
            return (
                IntentType
                .SYMPTOM_DISCUSSION
            )

        return IntentType.GENERAL

    # ════════════════════════════════════════════════════════════════
    # Emotion Analysis
    # ════════════════════════════════════════════════════════════════

    async def _analyze_emotion(
        self,
        message: str,
    ) -> EmotionalTone:
        """
        Analyze emotional context.
        """

        lower_message = (
            message.lower()
        )

        if any(
            word in lower_message
            for word in [
                "anxious",
                "panic",
                "afraid",
            ]
        ):
            return (
                EmotionalTone
                .REASSURING
            )

        if any(
            word in lower_message
            for word in [
                "sad",
                "depressed",
                "lonely",
            ]
        ):
            return (
                EmotionalTone
                .EMPATHETIC
            )

        return EmotionalTone.CALM

    # ════════════════════════════════════════════════════════════════
    # Urgency Estimation
    # ════════════════════════════════════════════════════════════════

    async def _estimate_urgency(
        self,
        message: str,
    ) -> UrgencyLevel:
        """
        Estimate conversation urgency.
        """

        lower_message = (
            message.lower()
        )

        critical_patterns = [
            "suicide",
            "can't breathe",
            "chest pain",
            "dying",
        ]

        high_patterns = [
            "severe pain",
            "panic attack",
            "blood",
        ]

        if any(
            pattern in lower_message
            for pattern in critical_patterns
        ):
            return UrgencyLevel.CRITICAL

        if any(
            pattern in lower_message
            for pattern in high_patterns
        ):
            return UrgencyLevel.HIGH

        return UrgencyLevel.LOW

    # ════════════════════════════════════════════════════════════════
    # Memory Retrieval
    # ════════════════════════════════════════════════════════════════

    async def _retrieve_memory_context(
        self,
        user_id: UUID,
        query: str,
    ) -> List[str]:
        """
        Retrieve long-term memory context.
        """

        if not self.memory_agent:
            return []

        try:

            memory_results = (
                await self.memory_agent
                .retrieve_relevant_memory(
                    user_id=user_id,
                    query=query,
                )
            )

            return (
                memory_results.get(
                    "memories",
                    [],
                )
            )

        except Exception as e:

            logger.error(
                f"""
                Memory retrieval failed
                error={str(e)}
                """
            )

            return []

    # ════════════════════════════════════════════════════════════════
    # Reasoning Strategy Builder
    # ════════════════════════════════════════════════════════════════

    async def _build_reasoning_strategy(
        self,
        intent: IntentType,
        emotional_tone: EmotionalTone,
        urgency_level: UrgencyLevel,
    ) -> str:
        """
        Build dynamic reasoning strategy.
        """

        strategy = f"""
You are ARIA, an emotionally intelligent AI Health Companion.

Current reasoning context:
- Intent: {intent.value}
- Emotional tone: {emotional_tone.value}
- Urgency level: {urgency_level.value}

Behavior requirements:
- Be empathetic and human-like.
- Avoid robotic responses.
- Preserve emotional safety.
- Never provide definitive diagnoses.
- Encourage professional care when needed.
- Maintain conversational continuity.
- Personalize the interaction naturally.
"""

        if (
            urgency_level
            == UrgencyLevel.CRITICAL
        ):

            strategy += """
Critical behavior:
- Prioritize immediate safety.
- Encourage emergency support.
- Stay calm and reassuring.
"""

        return strategy.strip()

    # ════════════════════════════════════════════════════════════════
    # Contextual Insights
    # ════════════════════════════════════════════════════════════════

    async def _generate_contextual_insights(
        self,
        message: str,
        intent: IntentType,
        urgency: UrgencyLevel,
    ) -> List[str]:
        """
        Generate contextual reasoning insights.
        """

        insights = []

        if (
            intent
            == IntentType
            .EMOTIONAL_SUPPORT
        ):
            insights.append(
                "User may require emotional reassurance"
            )

        if (
            urgency
            == UrgencyLevel.HIGH
        ):
            insights.append(
                "Potential elevated health concern detected"
            )

        if (
            urgency
            == UrgencyLevel.CRITICAL
        ):
            insights.append(
                "Emergency escalation may be required"
            )

        return insights


# ════════════════════════════════════════════════════════════════════
# Global Instance
# ════════════════════════════════════════════════════════════════════

reasoning_agent = ReasoningAgent(ai_service=ai_service)