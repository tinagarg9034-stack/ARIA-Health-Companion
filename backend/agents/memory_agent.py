from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from loguru import logger
from pydantic import BaseModel, Field

from services.memory_service import memory_service
from services.memory_service import (
    MemoryService,
    MemoryType,
)


# ════════════════════════════════════════════════════════════════════
# Memory Intelligence Enums
# ════════════════════════════════════════════════════════════════════

class MemoryPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EmotionalSignal(str, Enum):
    STRESS = "stress"
    ANXIETY = "anxiety"
    SADNESS = "sadness"
    PANIC = "panic"
    WELLNESS = "wellness"
    POSITIVE = "positive"
    NEUTRAL = "neutral"


class MemoryCategory(str, Enum):
    HEALTH = "health"
    EMOTIONAL = "emotional"
    PREFERENCE = "preference"
    CONVERSATION = "conversation"
    BEHAVIORAL = "behavioral"


# ════════════════════════════════════════════════════════════════════
# Request / Response Models
# ════════════════════════════════════════════════════════════════════

class MemoryDecision(BaseModel):
    should_store: bool

    memory_type: MemoryType

    importance_score: float

    emotional_signal: EmotionalSignal

    category: MemoryCategory

    reasoning: str


class MemoryRetrievalResult(BaseModel):
    memories: List[str] = Field(
        default_factory=list
    )

    metadata: List[
        Dict[str, Any]
    ] = Field(default_factory=list)

    memory_count: int = 0

    contextual_summary: Optional[
        str
    ] = None


# ════════════════════════════════════════════════════════════════════
# Memory Agent
# ════════════════════════════════════════════════════════════════════

class MemoryAgent:
    """
    Memory intelligence layer for ARIA.

    Responsibilities:
    - memory importance reasoning
    - contextual recall
    - emotional memory detection
    - conversational continuity
    - personalized memory logic
    """

    def __init__(
        self,
        memory_service: MemoryService,
    ) -> None:

        self.memory_service = (
            memory_service
        )

        logger.info(
            "MemoryAgent initialized"
        )

    # ════════════════════════════════════════════════════════════════
    # Main Memory Decision Pipeline
    # ════════════════════════════════════════════════════════════════

    async def process_memory(
        self,
        user_id: UUID,
        content: str,
        metadata: Optional[
            Dict[str, Any]
        ] = None,
    ) -> Dict[str, Any]:
        """
        Main memory intelligence pipeline.
        """

        logger.info(
            f"""
            Processing memory intelligence
            user_id={user_id}
            """
        )

        memory_decision = (
            await self
            ._analyze_memory_importance(
                content
            )
        )

        if not (
            memory_decision.should_store
        ):

            logger.info(
                """
                Memory rejected as low-value
                """
            )

            return {
                "stored": False,
                "reason": (
                    memory_decision
                    .reasoning
                ),
            }

        await self.memory_service.store_memory(
            user_id=user_id,
            content=content,
            memory_type=(
                memory_decision
                .memory_type
            ),
            metadata=(
                metadata or {}
            ),
            emotional_context=(
                memory_decision
                .emotional_signal.value
            ),
            importance_score=(
                memory_decision
                .importance_score
            ),
        )

        logger.info(
            """
            Important memory stored
            """
        )

        return {
            "stored": True,
            "importance_score": (
                memory_decision
                .importance_score
            ),
            "memory_type": (
                memory_decision
                .memory_type.value
            ),
        }

    # ════════════════════════════════════════════════════════════════
    # Memory Retrieval Intelligence
    # ════════════════════════════════════════════════════════════════

    async def retrieve_relevant_memory(
        self,
        user_id: UUID,
        query: str,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """
        Intelligent contextual recall.
        """

        logger.info(
            f"""
            Retrieving intelligent memory
            user_id={user_id}
            """
        )

        retrieval_types = (
            await self
            ._determine_memory_scope(
                query
            )
        )

        memory_results = (
            await self.memory_service
            .retrieve_memory(
                user_id=user_id,
                query=query,
                top_k=top_k,
                memory_types=(
                    retrieval_types
                ),
            )
        )

        filtered_memories = (
            await self
            ._filter_contextual_noise(
                memory_results
            )
        )

        contextual_summary = (
            await self
            ._generate_memory_summary(
                filtered_memories
            )
        )

        return (
            MemoryRetrievalResult(
                memories=[
                    memory.content
                    for memory
                    in filtered_memories
                ],
                metadata=[
                    memory.metadata
                    for memory
                    in filtered_memories
                ],
                memory_count=len(
                    filtered_memories
                ),
                contextual_summary=(
                    contextual_summary
                ),
            ).model_dump()
        )

    # ════════════════════════════════════════════════════════════════
    # Memory Importance Analysis
    # ════════════════════════════════════════════════════════════════

    async def _analyze_memory_importance(
        self,
        content: str,
    ) -> MemoryDecision:
        """
        Decide whether content deserves
        long-term memory persistence.
        """

        lower_content = (
            content.lower()
        )

        emotional_signal = (
            await self
            ._detect_emotional_signal(
                lower_content
            )
        )

        memory_type = (
            await self
            ._determine_memory_type(
                lower_content
            )
        )

        importance_score = (
            await self
            ._calculate_importance(
                lower_content,
                emotional_signal,
            )
        )

        should_store = (
            importance_score >= 0.45
        )

        category = (
            await self
            ._determine_category(
                memory_type
            )
        )

        reasoning = (
            "Emotionally or contextually "
            "important memory detected"
            if should_store
            else
            "Low contextual importance"
        )

        return MemoryDecision(
            should_store=should_store,
            memory_type=memory_type,
            importance_score=(
                importance_score
            ),
            emotional_signal=(
                emotional_signal
            ),
            category=category,
            reasoning=reasoning,
        )

    # ════════════════════════════════════════════════════════════════
    # Emotional Signal Detection
    # ════════════════════════════════════════════════════════════════

    async def _detect_emotional_signal(
        self,
        content: str,
    ) -> EmotionalSignal:
        """
        Detect emotional relevance.
        """

        anxiety_patterns = [
            "anxious",
            "panic",
            "scared",
            "worried",
        ]

        stress_patterns = [
            "stressed",
            "burnout",
            "pressure",
        ]

        sadness_patterns = [
            "sad",
            "depressed",
            "lonely",
        ]

        positive_patterns = [
            "happy",
            "better",
            "improved",
        ]

        if any(
            pattern in content
            for pattern
            in anxiety_patterns
        ):
            return EmotionalSignal.ANXIETY

        if any(
            pattern in content
            for pattern
            in stress_patterns
        ):
            return EmotionalSignal.STRESS

        if any(
            pattern in content
            for pattern
            in sadness_patterns
        ):
            return EmotionalSignal.SADNESS

        if any(
            pattern in content
            for pattern
            in positive_patterns
        ):
            return EmotionalSignal.POSITIVE

        return EmotionalSignal.NEUTRAL

    # ════════════════════════════════════════════════════════════════
    # Memory Type Decision
    # ════════════════════════════════════════════════════════════════

    async def _determine_memory_type(
        self,
        content: str,
    ) -> MemoryType:
        """
        Determine semantic memory type.
        """

        health_patterns = [
            "pain",
            "medicine",
            "symptom",
            "doctor",
            "fever",
        ]

        preference_patterns = [
            "i prefer",
            "my favorite",
            "i like",
        ]

        emotional_patterns = [
            "anxious",
            "sad",
            "panic",
            "stress",
        ]

        if any(
            pattern in content
            for pattern
            in health_patterns
        ):
            return MemoryType.HEALTH

        if any(
            pattern in content
            for pattern
            in emotional_patterns
        ):
            return (
                MemoryType
                .EMOTIONAL
            )

        if any(
            pattern in content
            for pattern
            in preference_patterns
        ):
            return (
                MemoryType
                .PREFERENCE
            )

        return MemoryType.LONG_TERM

    # ════════════════════════════════════════════════════════════════
    # Importance Scoring
    # ════════════════════════════════════════════════════════════════

    async def _calculate_importance(
        self,
        content: str,
        emotional_signal:
        EmotionalSignal,
    ) -> float:
        """
        Intelligent importance scoring.
        """

        score = 0.2

        if len(content) > 80:
            score += 0.1

        if emotional_signal in [
            EmotionalSignal.ANXIETY,
            EmotionalSignal.STRESS,
            EmotionalSignal.SADNESS,
            EmotionalSignal.PANIC,
        ]:
            score += 0.35

        health_keywords = [
            "pain",
            "hospital",
            "doctor",
            "diagnosis",
        ]

        if any(
            keyword in content
            for keyword
            in health_keywords
        ):
            score += 0.25

        recurring_patterns = [
            "again",
            "still",
            "recurring",
            "every day",
        ]

        if any(
            keyword in content
            for keyword
            in recurring_patterns
        ):
            score += 0.2

        return min(score, 1.0)

    # ════════════════════════════════════════════════════════════════
    # Memory Scope Routing
    # ════════════════════════════════════════════════════════════════

    async def _determine_memory_scope(
        self,
        query: str,
    ) -> List[MemoryType]:
        """
        Determine which memory types
        should be searched.
        """

        lower_query = query.lower()

        if any(
            word in lower_query
            for word in [
                "stress",
                "anxiety",
                "emotion",
            ]
        ):
            return [
                MemoryType.EMOTIONAL,
                MemoryType.LONG_TERM,
            ]

        if any(
            word in lower_query
            for word in [
                "pain",
                "health",
                "symptom",
            ]
        ):
            return [
                MemoryType.HEALTH,
                MemoryType.LONG_TERM,
            ]

        return [
            MemoryType.LONG_TERM,
            MemoryType.PREFERENCE,
            MemoryType.EMOTIONAL,
        ]

    # ════════════════════════════════════════════════════════════════
    # Noise Filtering
    # ════════════════════════════════════════════════════════════════

    async def _filter_contextual_noise(
        self,
        memories,
    ):
        """
        Remove weak contextual memories.
        """

        filtered = []

        for memory in memories:

            if (
                memory.similarity_score
                >= 0.45
            ):
                filtered.append(
                    memory
                )

        return filtered

    # ════════════════════════════════════════════════════════════════
    # Memory Summary Generation
    # ════════════════════════════════════════════════════════════════

    async def _generate_memory_summary(
        self,
        memories,
    ) -> Optional[str]:
        """
        Generate contextual memory summary.
        """

        if not memories:
            return None

        important_topics = []

        for memory in memories[:3]:

            important_topics.append(
                memory.content[:120]
            )

        return (
            "Relevant context: "
            + " | ".join(
                important_topics
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Memory Category
    # ════════════════════════════════════════════════════════════════

    async def _determine_category(
        self,
        memory_type: MemoryType,
    ) -> MemoryCategory:
        """
        Map memory type to category.
        """

        mapping = {
            MemoryType.HEALTH:
                MemoryCategory.HEALTH,

            MemoryType.EMOTIONAL:
                MemoryCategory.EMOTIONAL,

            MemoryType.PREFERENCE:
                MemoryCategory.PREFERENCE,

            MemoryType.BEHAVIORAL:
                MemoryCategory.BEHAVIORAL,

            MemoryType.LONG_TERM:
                MemoryCategory.CONVERSATION,
        }

        return mapping.get(
            memory_type,
            MemoryCategory.CONVERSATION,
        )

    # ════════════════════════════════════════════════════════════════
    # Behavioral Pattern Detection
    # ════════════════════════════════════════════════════════════════

    async def detect_behavioral_patterns(
        self,
        user_id: UUID,
        query: str,
    ) -> Dict[str, Any]:
        """
        Detect recurring wellness patterns.
        """

        memories = (
            await self
            .retrieve_relevant_memory(
                user_id=user_id,
                query=query,
                top_k=10,
            )
        )

        detected_patterns = []

        emotional_frequency = {}

        for metadata in (
            memories.get(
                "metadata",
                [],
            )
        ):

            emotional_context = (
                metadata.get(
                    "emotional_context"
                )
            )

            if emotional_context:

                emotional_frequency[
                    emotional_context
                ] = (
                    emotional_frequency
                    .get(
                        emotional_context,
                        0,
                    )
                    + 1
                )

        for (
            emotion,
            count,
        ) in (
            emotional_frequency.items()
        ):

            if count >= 3:

                detected_patterns.append(
                    f"Recurring {emotion} pattern detected"
                )

        return {
            "patterns":
                detected_patterns,
            "pattern_count":
                len(
                    detected_patterns
                ),
        }


# ════════════════════════════════════════════════════════════════════
# Global Instance
# ════════════════════════════════════════════════════════════════════

memory_agent = MemoryAgent(memory_service=memory_service)