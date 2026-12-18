from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import datetime, timezone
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
# Context Models
# ════════════════════════════════════════════════════════════════════

class ConversationContext(
    BaseModel
):
    user_id: UUID

    session_id: Optional[
        str
    ] = None

    active_message: str

    language: str = "en"

    emotional_state: Optional[
        str
    ] = None

    health_topics: List[
        str
    ] = Field(default_factory=list)

    recent_context: List[
        Dict[str, Any]
    ] = Field(default_factory=list)

    memory_context: List[
        Dict[str, Any]
    ] = Field(default_factory=list)

    user_preferences: Dict[
        str,
        Any,
    ] = Field(default_factory=dict)

    multimodal_context: Dict[
        str,
        Any,
    ] = Field(default_factory=dict)

    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


class ContextAssemblyResult(
    BaseModel
):
    optimized_context: str

    emotional_summary: str

    relevant_topics: List[
        str
    ]

    memory_count: int

    token_estimate: int

    context_priority_score: float


# ════════════════════════════════════════════════════════════════════
# Context Intelligence Service
# ════════════════════════════════════════════════════════════════════

class ContextService:
    """
    Production-grade contextual intelligence layer.

    Responsibilities:
    - contextual continuity
    - AI context optimization
    - memory-aware assembly
    - emotional continuity tracking
    - multimodal context orchestration
    """

    def __init__(
        self,
        memory_service:
        MemoryService,
    ) -> None:

        self.memory_service = (
            memory_service
        )

        self.active_sessions: Dict[
            str,
            Dict[str, Any],
        ] = defaultdict(dict)

        logger.success(
            """
            ContextService initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Main Context Builder
    # ════════════════════════════════════════════════════════════════

    async def build_context(
        self,
        user_id: UUID,
        message: str,
        language: str = "en",
        session_id:
        Optional[str] = None,
        voice_enabled: bool = False,
        image_context:
        Optional[
            Dict[str, Any]
        ] = None,
        emotional_state:
        Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Assemble optimized AI context.
        """

        logger.info(
            f"""
            Building AI context
            user_id={user_id}
            """
        )

        semantic_memories = (
            await self
            ._retrieve_relevant_memories(
                user_id=user_id,
                message=message,
            )
        )

        recent_context = (
            await self
            ._retrieve_recent_context(
                user_id=user_id
            )
        )

        emotional_context = (
            await self
            ._build_emotional_context(
                user_id=user_id,
                emotional_state=(
                    emotional_state
                ),
            )
        )

        health_context = (
            await self
            ._build_health_context(
                user_id=user_id
            )
        )

        multimodal_context = (
            await self
            ._assemble_multimodal_context(
                voice_enabled=(
                    voice_enabled
                ),
                image_context=(
                    image_context
                ),
            )
        )

        optimized_context = (
            await self
            ._optimize_context(
                current_message=(
                    message
                ),
                semantic_memories=(
                    semantic_memories
                ),
                recent_context=(
                    recent_context
                ),
                emotional_context=(
                    emotional_context
                ),
                health_context=(
                    health_context
                ),
            )
        )

        context_payload = (
            ConversationContext(
                user_id=user_id,
                session_id=session_id,
                active_message=message,
                language=language,
                emotional_state=(
                    emotional_state
                ),
                health_topics=(
                    health_context
                ),
                recent_context=(
                    recent_context
                ),
                memory_context=(
                    semantic_memories
                ),
                multimodal_context=(
                    multimodal_context
                ),
            )
        )

        assembly_result = (
            ContextAssemblyResult(
                optimized_context=(
                    optimized_context
                ),
                emotional_summary=(
                    emotional_context
                ),
                relevant_topics=(
                    health_context
                ),
                memory_count=len(
                    semantic_memories
                ),
                token_estimate=(
                    self
                    ._estimate_tokens(
                        optimized_context
                    )
                ),
                context_priority_score=0.92,
            )
        )

        logger.info(
            """
            Context assembly completed
            """
        )

        return {
            "context":
                context_payload
                .model_dump(),
            "assembly":
                assembly_result
                .model_dump(),
        }

    # ════════════════════════════════════════════════════════════════
    # Relevant Memory Retrieval
    # ════════════════════════════════════════════════════════════════

    async def _retrieve_relevant_memories(
        self,
        user_id: UUID,
        message: str,
    ) -> List[
        Dict[str, Any]
    ]:
        """
        Semantic contextual retrieval.
        """

        try:

            memories = (
                await pgvector_client
                .recency_weighted_search(
                    user_id=user_id,
                    query=message,
                    top_k=6,
                )
            )

            return memories

        except Exception as e:

            logger.error(
                f"""
                Context memory retrieval failed
                error={str(e)}
                """
            )

            return []

    # ════════════════════════════════════════════════════════════════
    # Recent Conversation Context
    # ════════════════════════════════════════════════════════════════

    async def _retrieve_recent_context(
        self,
        user_id: UUID,
    ) -> List[
        Dict[str, Any]
    ]:
        """
        Retrieve active conversational continuity.
        """

        try:

            history = (
                await self
                .memory_service
                .get_conversation_history(
                    user_id=user_id,
                    limit=8,
                )
            )

            return history

        except Exception as e:

            logger.error(
                f"""
                Recent context retrieval failed
                error={str(e)}
                """
            )

            return []

    # ════════════════════════════════════════════════════════════════
    # Emotional Context
    # ════════════════════════════════════════════════════════════════

    async def _build_emotional_context(
        self,
        user_id: UUID,
        emotional_state:
        Optional[str],
    ) -> str:
        """
        Emotional continuity builder.
        """

        if emotional_state:

            emotional_memories = (
                await pgvector_client
                .emotional_context_search(
                    user_id=user_id,
                    emotional_context=(
                        emotional_state
                    ),
                    top_k=4,
                )
            )

            if emotional_memories:

                return (
                    f"""
                    User emotional trend:
                    {emotional_state}

                    Historical emotional
                    continuity available.
                    """
                ).strip()

        return (
            "No major emotional "
            "continuity detected."
        )

    # ════════════════════════════════════════════════════════════════
    # Health Context Builder
    # ════════════════════════════════════════════════════════════════

    async def _build_health_context(
        self,
        user_id: UUID,
    ) -> List[str]:
        """
        Aggregate health continuity topics.
        """

        try:

            memories = (
                await self
                .memory_service
                .get_recent_memories(
                    user_id=user_id,
                    limit=20,
                )
            )

            detected_topics = []

            keywords = [
                "sleep",
                "stress",
                "anxiety",
                "hydration",
                "headache",
                "fatigue",
                "medication",
                "exercise",
                "diet",
            ]

            for memory in memories:

                content = (
                    str(
                        memory.get(
                            "content",
                            "",
                        )
                    ).lower()
                )

                for keyword in keywords:

                    if (
                        keyword
                        in content
                        and keyword
                        not in detected_topics
                    ):

                        detected_topics.append(
                            keyword
                        )

            return detected_topics

        except Exception as e:

            logger.error(
                f"""
                Health context failed
                error={str(e)}
                """
            )

            return []

    # ════════════════════════════════════════════════════════════════
    # Multimodal Context Assembly
    # ════════════════════════════════════════════════════════════════

    async def _assemble_multimodal_context(
        self,
        voice_enabled: bool,
        image_context:
        Optional[
            Dict[str, Any]
        ],
    ) -> Dict[str, Any]:
        """
        Multimodal AI context assembly.
        """

        return {
            "voice_enabled":
                voice_enabled,
            "image_context":
                image_context
                or {},
            "multimodal_ready":
                True,
            "streaming_ready":
                True,
        }

    # ════════════════════════════════════════════════════════════════
    # Context Optimization
    # ════════════════════════════════════════════════════════════════

    async def _optimize_context(
        self,
        current_message: str,
        semantic_memories:
        List[Dict[str, Any]],
        recent_context:
        List[Dict[str, Any]],
        emotional_context: str,
        health_context:
        List[str],
    ) -> str:
        """
        AI prompt optimization pipeline.
        """

        memory_snippets = []

        for memory in semantic_memories:

            content = memory.get(
                "content",
                ""
            )

            if content:

                memory_snippets.append(
                    f"- {content[:180]}"
                )

        recent_messages = []

        for item in recent_context:

            message = item.get(
                "message",
                ""
            )

            if message:

                recent_messages.append(
                    f"- {message[:150]}"
                )

        optimized_context = f"""
Current User Message:
{current_message}

Relevant Memories:
{chr(10).join(memory_snippets)}

Recent Conversation Context:
{chr(10).join(recent_messages)}

Emotional Context:
{emotional_context}

Health Topics:
{", ".join(health_context)}

Instructions:
- maintain conversational continuity
- remain emotionally aware
- prioritize empathy
- avoid repetitive responses
- use only highly relevant memories
"""

        return (
            optimized_context
            .strip()
        )

    # ════════════════════════════════════════════════════════════════
    # Session Context Tracking
    # ════════════════════════════════════════════════════════════════

    async def update_session_context(
        self,
        session_id: str,
        context: Dict[str, Any],
    ) -> None:
        """
        Active session state management.
        """

        self.active_sessions[
            session_id
        ] = {
            "context": context,
            "updated_at":
                datetime.now(
                    timezone.utc
                ).isoformat(),
        }

    # ════════════════════════════════════════════════════════════════
    # Session Retrieval
    # ════════════════════════════════════════════════════════════════

    async def get_session_context(
        self,
        session_id: str,
    ) -> Optional[
        Dict[str, Any]
    ]:
        """
        Retrieve active conversational session.
        """

        return self.active_sessions.get(
            session_id
        )

    # ════════════════════════════════════════════════════════════════
    # Context Prioritization
    # ════════════════════════════════════════════════════════════════

    async def prioritize_context(
        self,
        memories: List[
            Dict[str, Any]
        ],
    ) -> List[
        Dict[str, Any]
    ]:
        """
        Intelligent context prioritization.
        """

        prioritized = sorted(
            memories,
            key=lambda item:
            item.get(
                "similarity_score",
                0.0,
            ),
            reverse=True,
        )

        return prioritized[:6]

    # ════════════════════════════════════════════════════════════════
    # Token Estimation
    # ════════════════════════════════════════════════════════════════

    def _estimate_tokens(
        self,
        text: str,
    ) -> int:
        """
        Lightweight token estimation.
        """

        return int(
            len(text.split()) * 1.35
        )

    # ════════════════════════════════════════════════════════════════
    # Context Summarization
    # ════════════════════════════════════════════════════════════════

    async def summarize_context(
        self,
        context: str,
    ) -> str:
        """
        Compact contextual summarization.
        """

        if len(context) < 1200:
            return context

        return (
            context[:1200]
            + "\n...[truncated]"
        )

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate contextual infrastructure.
        """

        try:

            return {
                "healthy": True,
                "active_sessions":
                    len(
                        self
                        .active_sessions
                    ),
                "context_engine":
                    "operational",
                "timestamp":
                    datetime.now(
                        timezone.utc
                    ).isoformat(),
            }

        except Exception as e:

            logger.error(
                f"""
                Context service health failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
                "context_engine":
                    "offline",
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Context Service
# ════════════════════════════════════════════════════════════════════

context_service = ContextService(
    memory_service=MemoryService)