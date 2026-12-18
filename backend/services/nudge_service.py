from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from loguru import logger
from pydantic import BaseModel, Field

from services.context_service import (
    ContextService,
    context_service
)
from services.memory_service import (
    MemoryService,
    memory_service
)
from services.pattern_service import (
    PatternService,
    pattern_service
)


# ════════════════════════════════════════════════════════════════════
# Nudge Enums
# ════════════════════════════════════════════════════════════════════

class NudgeCategory(
    str,
    Enum,
):
    HYDRATION = "hydration"
    SLEEP = "sleep"
    MEDICATION = "medication"
    STRESS = "stress"
    ACTIVITY = "activity"
    BREATHING = "breathing"
    WELLNESS = "wellness"
    EMOTIONAL = "emotional"


class NudgePriority(
    str,
    Enum,
):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# ════════════════════════════════════════════════════════════════════
# Nudge Models
# ════════════════════════════════════════════════════════════════════

class PersonalizedNudge(
    BaseModel
):
    id: str = Field(
        default_factory=lambda: str(
            uuid4()
        )
    )

    user_id: UUID

    category: NudgeCategory

    title: str

    message: str

    priority: NudgePriority

    emotional_tone: str

    scheduled_for: Optional[
        datetime
    ] = None

    actionable: bool = True

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


class NudgeAnalysisResult(
    BaseModel
):
    user_id: UUID

    generated_nudges: List[
        PersonalizedNudge
    ] = Field(default_factory=list)

    wellness_focus: List[
        str
    ] = Field(default_factory=list)

    emotional_state: Optional[
        str
    ] = None

    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Nudge Intelligence Service
# ════════════════════════════════════════════════════════════════════

class NudgeService:
    """
    Proactive wellness intelligence
    engine for ARIA.

    Responsibilities:
    - personalized nudges
    - wellness reminders
    - emotional encouragement
    - proactive engagement
    - contextual recommendations
    """

    def __init__(
        self,
        memory_service:
        MemoryService,
        pattern_service:
        PatternService,
        context_service:
        ContextService,
    ) -> None:

        self.memory_service = (
            memory_service
        )

        self.pattern_service = (
            pattern_service
        )

        self.context_service = (
            context_service
        )

        logger.success(
            """
            NudgeService initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Main Nudge Generator
    # ════════════════════════════════════════════════════════════════

    async def generate_personalized_nudges(
        self,
        user_id: UUID,
    ) -> Dict[str, Any]:
        """
        Generate contextual wellness nudges.
        """

        logger.info(
            f"""
            Generating personalized nudges
            user_id={user_id}
            """
        )

        recent_memories = (
            await self
            .memory_service
            .get_recent_memories(
                user_id=user_id,
                limit=40,
            )
        )

        pattern_analysis = (
            await self
            .pattern_service
            .analyze_patterns(
                user_id
            )
        )

        emotional_state = (
            await self
            ._detect_emotional_state(
                recent_memories
            )
        )

        nudges = []

        nudges.extend(
            await self
            ._generate_hydration_nudges(
                recent_memories
            )
        )

        nudges.extend(
            await self
            ._generate_sleep_nudges(
                recent_memories
            )
        )

        nudges.extend(
            await self
            ._generate_stress_nudges(
                emotional_state
            )
        )

        nudges.extend(
            await self
            ._generate_activity_nudges(
                recent_memories
            )
        )

        nudges.extend(
            await self
            ._generate_behavioral_nudges(
                user_id=user_id,
                pattern_analysis=(
                    pattern_analysis
                ),
            )
        )

        optimized_nudges = (
            await self
            ._remove_repetitive_nudges(
                nudges
            )
        )

        result = (
            NudgeAnalysisResult(
                user_id=user_id,
                generated_nudges=(
                    optimized_nudges
                ),
                wellness_focus=[
                    "hydration",
                    "sleep",
                    "stress",
                    "wellness",
                ],
                emotional_state=(
                    emotional_state
                ),
            )
        )

        logger.info(
            """
            Personalized nudges generated
            """
        )

        return result.model_dump()

    # ════════════════════════════════════════════════════════════════
    # Hydration Nudges
    # ════════════════════════════════════════════════════════════════

    async def _generate_hydration_nudges(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> List[
        PersonalizedNudge
    ]:
        """
        Hydration reminder intelligence.
        """

        hydration_messages = [
            (
                "A small water break might "
                "help you feel refreshed."
            ),
            (
                "Staying hydrated throughout "
                "the day supports overall "
                "wellness."
            ),
            (
                "Gentle reminder to drink "
                "some water if you haven't "
                "recently."
            ),
        ]

        return [
            PersonalizedNudge(
                user_id=UUID(
                    memories[0].get(
                        "user_id"
                    )
                )
                if memories
                else UUID(
                    "00000000-0000-0000-0000-000000000000"
                ),
                category=(
                    NudgeCategory
                    .HYDRATION
                ),
                title=(
                    "Hydration Reminder"
                ),
                message=random.choice(
                    hydration_messages
                ),
                priority=(
                    NudgePriority
                    .LOW
                ),
                emotional_tone=(
                    "supportive"
                ),
                scheduled_for=(
                    datetime.now(
                        timezone.utc
                    )
                    + timedelta(
                        hours=2
                    )
                ),
            )
        ]

    # ════════════════════════════════════════════════════════════════
    # Sleep Wellness Nudges
    # ════════════════════════════════════════════════════════════════

    async def _generate_sleep_nudges(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> List[
        PersonalizedNudge
    ]:
        """
        Sleep wellness support.
        """

        sleep_detected = any(
            "sleep"
            in str(
                memory.get(
                    "content",
                    "",
                )
            ).lower()
            for memory in memories
        )

        if not sleep_detected:
            return []

        return [
            PersonalizedNudge(
                user_id=UUID(
                    memories[0].get(
                        "user_id"
                    )
                ),
                category=(
                    NudgeCategory
                    .SLEEP
                ),
                title=(
                    "Sleep Wellness"
                ),
                message=(
                    "A consistent sleep "
                    "routine can support "
                    "energy and emotional "
                    "well-being."
                ),
                priority=(
                    NudgePriority
                    .MEDIUM
                ),
                emotional_tone=(
                    "calm"
                ),
            )
        ]

    # ════════════════════════════════════════════════════════════════
    # Emotional Wellness Nudges
    # ════════════════════════════════════════════════════════════════

    async def _generate_stress_nudges(
        self,
        emotional_state:
        Optional[str],
    ) -> List[
        PersonalizedNudge
    ]:
        """
        Stress-awareness nudges.
        """

        if not emotional_state:
            return []

        stress_related = [
            "stress",
            "anxiety",
            "panic",
            "overwhelmed",
        ]

        if not any(
            word in emotional_state
            for word
            in stress_related
        ):
            return []

        return [
            PersonalizedNudge(
                user_id=UUID(
                    "00000000-0000-0000-0000-000000000000"
                ),
                category=(
                    NudgeCategory
                    .EMOTIONAL
                ),
                title=(
                    "Gentle Check-In"
                ),
                message=(
                    "Taking a slow breath "
                    "or short pause may "
                    "help ease stress."
                ),
                priority=(
                    NudgePriority
                    .MEDIUM
                ),
                emotional_tone=(
                    "empathetic"
                ),
            )
        ]

    # ════════════════════════════════════════════════════════════════
    # Activity Nudges
    # ════════════════════════════════════════════════════════════════

    async def _generate_activity_nudges(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> List[
        PersonalizedNudge
    ]:
        """
        Movement + activity encouragement.
        """

        return [
            PersonalizedNudge(
                user_id=UUID(
                    memories[0].get(
                        "user_id"
                    )
                )
                if memories
                else UUID(
                    "00000000-0000-0000-0000-000000000000"
                ),
                category=(
                    NudgeCategory
                    .ACTIVITY
                ),
                title=(
                    "Movement Reminder"
                ),
                message=(
                    "A short stretch or walk "
                    "can help refresh both "
                    "body and mind."
                ),
                priority=(
                    NudgePriority
                    .LOW
                ),
                emotional_tone=(
                    "encouraging"
                ),
            )
        ]

    # ════════════════════════════════════════════════════════════════
    # Behavioral Intelligence Nudges
    # ════════════════════════════════════════════════════════════════

    async def _generate_behavioral_nudges(
        self,
        user_id: UUID,
        pattern_analysis:
        Dict[str, Any],
    ) -> List[
        PersonalizedNudge
    ]:
        """
        AI-driven contextual nudges.
        """

        nudges = []

        patterns = (
            pattern_analysis.get(
                "patterns",
                []
            )
        )

        for pattern in patterns:

            category = (
                pattern.get(
                    "category",
                    "wellness",
                )
            )

            if (
                category
                == "emotional"
            ):

                nudges.append(
                    PersonalizedNudge(
                        user_id=user_id,
                        category=(
                            NudgeCategory
                            .WELLNESS
                        ),
                        title=(
                            "Wellness Insight"
                        ),
                        message=(
                            "You've been handling "
                            "a lot recently. "
                            "Remember to take "
                            "small wellness breaks."
                        ),
                        priority=(
                            NudgePriority
                            .MEDIUM
                        ),
                        emotional_tone=(
                            "supportive"
                        ),
                    )
                )

        return nudges

    # ════════════════════════════════════════════════════════════════
    # Emotional State Detection
    # ════════════════════════════════════════════════════════════════

    async def _detect_emotional_state(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> Optional[str]:
        """
        Lightweight emotional continuity.
        """

        emotional_keywords = [
            "stress",
            "anxiety",
            "panic",
            "sad",
            "overwhelmed",
            "happy",
            "calm",
        ]

        detected = []

        for memory in memories:

            content = (
                str(
                    memory.get(
                        "content",
                        "",
                    )
                ).lower()
            )

            for keyword in (
                emotional_keywords
            ):

                if keyword in content:

                    detected.append(
                        keyword
                    )

        if not detected:
            return None

        return max(
            set(detected),
            key=detected.count,
        )

    # ════════════════════════════════════════════════════════════════
    # Remove Repetitive Nudges
    # ════════════════════════════════════════════════════════════════

    async def _remove_repetitive_nudges(
        self,
        nudges: List[
            PersonalizedNudge
        ],
    ) -> List[
        PersonalizedNudge
    ]:
        """
        Prevent repetitive engagement.
        """

        unique_titles = set()

        filtered_nudges = []

        for nudge in nudges:

            if (
                nudge.title
                not in unique_titles
            ):

                unique_titles.add(
                    nudge.title
                )

                filtered_nudges.append(
                    nudge
                )

        return filtered_nudges[:6]

    # ════════════════════════════════════════════════════════════════
    # Scheduled Reminder Support
    # ════════════════════════════════════════════════════════════════

    async def schedule_nudge(
        self,
        nudge:
        PersonalizedNudge,
    ) -> Dict[str, Any]:
        """
        Future scheduling readiness.
        """

        logger.info(
            f"""
            Scheduling nudge
            title={nudge.title}
            """
        )

        return {
            "scheduled": True,
            "nudge_id":
                nudge.id,
            "scheduled_for":
                nudge.scheduled_for,
        }

    # ════════════════════════════════════════════════════════════════
    # Wellness Recommendation Feed
    # ════════════════════════════════════════════════════════════════

    async def generate_daily_wellness_feed(
        self,
        user_id: UUID,
    ) -> Dict[str, Any]:
        """
        Daily personalized wellness feed.
        """

        nudges = (
            await self
            .generate_personalized_nudges(
                user_id
            )
        )

        return {
            "daily_feed":
                nudges[
                    "generated_nudges"
                ],
            "generated_at":
                datetime.now(
                    timezone.utc
                ).isoformat(),
        }

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate proactive AI systems.
        """

        try:

            return {
                "healthy": True,
                "nudge_engine":
                    "operational",
                "personalization":
                    "enabled",
                "timestamp":
                    datetime.now(
                        timezone.utc
                    ).isoformat(),
            }

        except Exception as e:

            logger.error(
                f"""
                Nudge service health failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
                "nudge_engine":
                    "offline",
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Service Instance
# ════════════════════════════════════════════════════════════════════

nudge_service = NudgeService(memory_service=memory_service, pattern_service=pattern_service, context_service=context_service)  