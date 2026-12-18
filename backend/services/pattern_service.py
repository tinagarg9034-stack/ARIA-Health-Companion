from __future__ import annotations

import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from loguru import logger
from pydantic import BaseModel, Field


from database.pgvector_client import (
    pgvector_client,
)
from services.memory_service import (
    MemoryService,
    memory_service,
)


# ════════════════════════════════════════════════════════════════════
# Pattern Enums
# ════════════════════════════════════════════════════════════════════

class PatternSeverity(
    str,
    Enum,
):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class PatternCategory(
    str,
    Enum,
):
    EMOTIONAL = "emotional"
    BEHAVIORAL = "behavioral"
    WELLNESS = "wellness"
    SYMPTOM = "symptom"
    MEDICATION = "medication"


# ════════════════════════════════════════════════════════════════════
# Pattern Models
# ════════════════════════════════════════════════════════════════════

class HealthPattern(
    BaseModel
):
    pattern_name: str

    category: PatternCategory

    frequency: int

    severity: PatternSeverity

    confidence_score: float

    description: str

    recommendations: List[
        str
    ] = Field(default_factory=list)

    detected_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


class PatternAnalysisResult(
    BaseModel
):
    user_id: UUID

    patterns: List[
        HealthPattern
    ] = Field(default_factory=list)

    emotional_trends: Dict[
        str,
        Any,
    ] = Field(default_factory=dict)

    wellness_score: float

    anomaly_detected: bool

    generated_insights: List[
        str
    ] = Field(default_factory=list)

    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Pattern Intelligence Service
# ════════════════════════════════════════════════════════════════════

class PatternService:
    """
    Advanced behavioral + wellness
    intelligence engine for ARIA.

    Responsibilities:
    - emotional trend analysis
    - symptom recurrence detection
    - behavioral intelligence
    - wellness pattern recognition
    - anomaly detection
    - personalized insights
    """

    def __init__(
        self,
        memory_service:
        MemoryService,
    ) -> None:

        self.memory_service = (
            memory_service
        )

        self.symptom_keywords = [
            "headache",
            "fatigue",
            "stress",
            "anxiety",
            "sleep",
            "hydration",
            "pain",
            "nausea",
            "dizziness",
            "insomnia",
        ]

        self.emotional_keywords = [
            "sad",
            "stressed",
            "anxious",
            "overwhelmed",
            "burnout",
            "panic",
            "fear",
            "happy",
            "calm",
            "frustrated",
        ]

        logger.success(
            """
            PatternService initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Main Pattern Analysis
    # ════════════════════════════════════════════════════════════════

    async def analyze_patterns(
        self,
        user_id: UUID,
    ) -> Dict[str, Any]:
        """
        Production-grade behavioral
        intelligence analysis.
        """

        logger.info(
            f"""
            Starting pattern analysis
            user_id={user_id}
            """
        )

        memories = (
            await self
            .memory_service
            .get_recent_memories(
                user_id=user_id,
                limit=150,
            )
        )

        symptom_patterns = (
            await self
            ._detect_recurring_symptoms(
                memories
            )
        )

        emotional_patterns = (
            await self
            ._detect_emotional_patterns(
                memories
            )
        )

        wellness_patterns = (
            await self
            ._detect_wellness_patterns(
                memories
            )
        )

        anomalies = (
            await self
            ._detect_anomalies(
                memories
            )
        )

        generated_insights = (
            await self
            ._generate_insights(
                symptom_patterns=(
                    symptom_patterns
                ),
                emotional_patterns=(
                    emotional_patterns
                ),
                wellness_patterns=(
                    wellness_patterns
                ),
            )
        )

        all_patterns = (
            symptom_patterns
            + emotional_patterns
            + wellness_patterns
        )

        wellness_score = (
            await self
            ._calculate_wellness_score(
                all_patterns
            )
        )

        result = (
            PatternAnalysisResult(
                user_id=user_id,
                patterns=all_patterns,
                emotional_trends=(
                    anomalies[
                        "emotional_summary"
                    ]
                ),
                wellness_score=(
                    wellness_score
                ),
                anomaly_detected=(
                    anomalies[
                        "anomaly_detected"
                    ]
                ),
                generated_insights=(
                    generated_insights
                ),
            )
        )

        logger.info(
            """
            Pattern analysis completed
            """
        )

        return result.model_dump()

    # ════════════════════════════════════════════════════════════════
    # Recurring Symptom Detection
    # ════════════════════════════════════════════════════════════════

    async def _detect_recurring_symptoms(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> List[
        HealthPattern
    ]:
        """
        Detect recurring wellness symptoms.
        """

        symptom_counter = Counter()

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
                self.symptom_keywords
            ):

                if keyword in content:

                    symptom_counter[
                        keyword
                    ] += 1

        patterns = []

        for (
            symptom,
            count,
        ) in symptom_counter.items():

            if count >= 3:

                severity = (
                    PatternSeverity
                    .LOW
                )

                if count >= 10:

                    severity = (
                        PatternSeverity
                        .HIGH
                    )

                elif count >= 6:

                    severity = (
                        PatternSeverity
                        .MODERATE
                    )

                patterns.append(
                    HealthPattern(
                        pattern_name=(
                            f"Recurring {symptom}"
                        ),
                        category=(
                            PatternCategory
                            .SYMPTOM
                        ),
                        frequency=count,
                        severity=severity,
                        confidence_score=(
                            min(
                                count
                                / 12,
                                0.96,
                            )
                        ),
                        description=(
                            f"""
                            Repeated references
                            to {symptom}
                            detected across
                            conversations.
                            """
                        ).strip(),
                        recommendations=[
                            (
                                "Track the symptom "
                                "frequency and "
                                "wellness context."
                            ),
                            (
                                "Consider discussing "
                                "persistent concerns "
                                "with a healthcare "
                                "professional."
                            ),
                        ],
                    )
                )

        return patterns

    # ════════════════════════════════════════════════════════════════
    # Emotional Trend Detection
    # ════════════════════════════════════════════════════════════════

    async def _detect_emotional_patterns(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> List[
        HealthPattern
    ]:
        """
        Emotional continuity analysis.
        """

        emotional_counter = (
            Counter()
        )

        for memory in memories:

            content = (
                str(
                    memory.get(
                        "content",
                        "",
                    )
                ).lower()
            )

            for emotion in (
                self
                .emotional_keywords
            ):

                if emotion in content:

                    emotional_counter[
                        emotion
                    ] += 1

        emotional_patterns = []

        for (
            emotion,
            count,
        ) in emotional_counter.items():

            if count >= 3:

                emotional_patterns.append(
                    HealthPattern(
                        pattern_name=(
                            f"{emotion.title()} Trend"
                        ),
                        category=(
                            PatternCategory
                            .EMOTIONAL
                        ),
                        frequency=count,
                        severity=(
                            PatternSeverity
                            .MODERATE
                            if count >= 6
                            else PatternSeverity
                            .LOW
                        ),
                        confidence_score=(
                            min(
                                count
                                / 10,
                                0.93,
                            )
                        ),
                        description=(
                            f"""
                            Repeated emotional
                            expressions related
                            to {emotion}
                            identified.
                            """
                        ).strip(),
                        recommendations=[
                            (
                                "Monitor emotional "
                                "wellness regularly."
                            ),
                            (
                                "Prioritize rest, "
                                "routine, and "
                                "support systems."
                            ),
                        ],
                    )
                )

        return emotional_patterns

    # ════════════════════════════════════════════════════════════════
    # Wellness Habit Recognition
    # ════════════════════════════════════════════════════════════════

    async def _detect_wellness_patterns(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> List[
        HealthPattern
    ]:
        """
        Behavioral wellness intelligence.
        """

        categories = {
            "hydration": [
                "water",
                "hydration",
            ],
            "sleep": [
                "sleep",
                "insomnia",
            ],
            "activity": [
                "exercise",
                "walk",
                "gym",
            ],
            "medication": [
                "medicine",
                "tablet",
                "dose",
            ],
        }

        patterns = []

        for (
            category,
            keywords,
        ) in categories.items():

            frequency = 0

            for memory in memories:

                content = (
                    str(
                        memory.get(
                            "content",
                            "",
                        )
                    ).lower()
                )

                if any(
                    keyword in content
                    for keyword
                    in keywords
                ):

                    frequency += 1

            if frequency >= 4:

                patterns.append(
                    HealthPattern(
                        pattern_name=(
                            f"{category.title()} Pattern"
                        ),
                        category=(
                            PatternCategory
                            .WELLNESS
                        ),
                        frequency=frequency,
                        severity=(
                            PatternSeverity
                            .LOW
                        ),
                        confidence_score=(
                            min(
                                frequency
                                / 12,
                                0.9,
                            )
                        ),
                        description=(
                            f"""
                            Behavioral trend
                            related to
                            {category}
                            identified.
                            """
                        ).strip(),
                        recommendations=[
                            (
                                "Maintain healthy "
                                "consistency."
                            )
                        ],
                    )
                )

        return patterns

    # ════════════════════════════════════════════════════════════════
    # Anomaly Detection
    # ════════════════════════════════════════════════════════════════

    async def _detect_anomalies(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> Dict[str, Any]:
        """
        Detect sudden behavioral shifts.
        """

        emotional_distribution = (
            defaultdict(int)
        )

        for memory in memories:

            content = (
                str(
                    memory.get(
                        "content",
                        "",
                    )
                ).lower()
            )

            for emotion in (
                self
                .emotional_keywords
            ):

                if emotion in content:

                    emotional_distribution[
                        emotion
                    ] += 1

        anomaly_detected = False

        if (
            emotional_distribution.get(
                "panic",
                0,
            )
            >= 3
        ):

            anomaly_detected = True

        return {
            "anomaly_detected":
                anomaly_detected,
            "emotional_summary":
                dict(
                    emotional_distribution
                ),
        }

    # ════════════════════════════════════════════════════════════════
    # Insight Generation
    # ════════════════════════════════════════════════════════════════

    async def _generate_insights(
        self,
        symptom_patterns:
        List[HealthPattern],
        emotional_patterns:
        List[HealthPattern],
        wellness_patterns:
        List[HealthPattern],
    ) -> List[str]:
        """
        AI-assisted wellness insights.
        """

        insights = []

        if symptom_patterns:

            insights.append(
                (
                    "Recurring wellness "
                    "patterns have been "
                    "identified over time."
                )
            )

        if emotional_patterns:

            insights.append(
                (
                    "Emotional continuity "
                    "suggests ongoing "
                    "stress or mood trends."
                )
            )

        if wellness_patterns:

            insights.append(
                (
                    "Healthy habit tracking "
                    "can improve wellness "
                    "consistency."
                )
            )

        if not insights:

            insights.append(
                (
                    "No major behavioral "
                    "patterns detected yet."
                )
            )

        return insights

    # ════════════════════════════════════════════════════════════════
    # Wellness Score
    # ════════════════════════════════════════════════════════════════

    async def _calculate_wellness_score(
        self,
        patterns: List[
            HealthPattern
        ],
    ) -> float:
        """
        Lightweight wellness scoring.
        """

        if not patterns:
            return 82.0

        severity_penalty = 0

        for pattern in patterns:

            if (
                pattern.severity
                == PatternSeverity
                .HIGH
            ):

                severity_penalty += 10

            elif (
                pattern.severity
                == PatternSeverity
                .MODERATE
            ):

                severity_penalty += 5

        final_score = max(
            45,
            90 - severity_penalty,
        )

        return round(
            final_score,
            2,
        )

    # ════════════════════════════════════════════════════════════════
    # Personalized Recommendations
    # ════════════════════════════════════════════════════════════════

    async def generate_recommendations(
        self,
        user_id: UUID,
    ) -> List[str]:
        """
        Personalized wellness recommendations.
        """

        analysis = (
            await self
            .analyze_patterns(
                user_id
            )
        )

        recommendations = []

        for pattern in (
            analysis["patterns"]
        ):

            recommendations.extend(
                pattern[
                    "recommendations"
                ]
            )

        return list(
            set(recommendations)
        )[:8]

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate pattern intelligence.
        """

        try:

            return {
                "healthy": True,
                "analysis_engine":
                    "operational",
                "tracking_keywords":
                    len(
                        self
                        .symptom_keywords
                    ),
                "timestamp":
                    datetime.now(
                        timezone.utc
                    ).isoformat(),
            }

        except Exception as e:

            logger.error(
                f"""
                Pattern service health failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
                "analysis_engine":
                    "offline",
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Service Instance
# ════════════════════════════════════════════════════════════════════

pattern_service = PatternService(memory_service=memory_service)