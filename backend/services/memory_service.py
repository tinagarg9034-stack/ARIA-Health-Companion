from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from loguru import logger
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer
from supabase import Client, create_client

from config import settings


# ════════════════════════════════════════════════════════════════════
# Memory Types
# ════════════════════════════════════════════════════════════════════

class MemoryType(str, Enum):
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"
    EMOTIONAL = "emotional"
    HEALTH = "health"
    PREFERENCE = "preference"
    BEHAVIORAL = "behavioral"


# ════════════════════════════════════════════════════════════════════
# Memory Models
# ════════════════════════════════════════════════════════════════════

class MemoryRecord(BaseModel):
    id: UUID = Field(default_factory=uuid4)

    user_id: UUID

    content: str

    memory_type: MemoryType

    embedding: Optional[List[float]] = None

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )

    emotional_context: Optional[str] = None

    importance_score: float = Field(
        default=0.5,
        ge=0,
        le=1,
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


class MemorySearchResult(BaseModel):
    memory_id: UUID

    content: str

    similarity_score: float

    metadata: Dict[str, Any]

    emotional_context: Optional[str]

    created_at: datetime


# ════════════════════════════════════════════════════════════════════
# Memory Service
# ════════════════════════════════════════════════════════════════════

class MemoryService:
    """
    Long-term memory engine for ARIA.

    Responsibilities:
    - semantic memory retrieval
    - vector embeddings
    - pgvector storage
    - contextual recall
    - emotional memory
    - personalized memory ranking
    """

    def __init__(self) -> None:

        self.supabase: Client = (
            create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_SERVICE_KEY,
            )
        )

        self.embedding_model = (
            SentenceTransformer(
                settings.EMBEDDING_MODEL
            )
        )

        logger.info(
            """
            MemoryService initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Store Memory
    # ════════════════════════════════════════════════════════════════

    async def store_memory(
        self,
        user_id: UUID,
        content: str,
        memory_type: MemoryType = (
            MemoryType.LONG_TERM
        ),
        metadata: Optional[
            Dict[str, Any]
        ] = None,
        emotional_context: Optional[
            str
        ] = None,
        importance_score: float = 0.5,
    ) -> Dict[str, Any]:
        """
        Store memory with embeddings.
        """

        logger.info(
            f"""
            Storing memory
            user_id={user_id}
            memory_type={memory_type.value if hasattr(memory_type, "value") else str(memory_type)}
            """
        )

        chunks = (
            await self._chunk_content(
                content
            )
        )

        stored_chunks = []

        for chunk in chunks:

            embedding = (
                await self._generate_embedding(
                    chunk
                )
            )

            payload = {
                "id": str(uuid4()),
                "user_id": str(user_id),
                "content": chunk,
                "memory_type": (
                    memory_type.value
                    if hasattr(memory_type, "value") 
                    else str(memory_type)
                ),
                "embedding": embedding,
                "metadata": (
                    metadata or {}
                ),
                "emotional_context": (
                    emotional_context
                ),
                "importance_score": (
                    importance_score
                ),
                "created_at": (
                    datetime.now(
                        timezone.utc
                    ).isoformat()
                ),
            }

            result = (
                self.supabase.table(
                    settings.PGVECTOR_TABLE
                )
                .insert(payload)
                .execute()
            )

            stored_chunks.append(
                result.data
            )

        return {
            "success": True,
            "stored_chunks": len(
                stored_chunks
            ),
        }

    # ════════════════════════════════════════════════════════════════
    # Semantic Retrieval
    # ════════════════════════════════════════════════════════════════

    async def retrieve_memory(
        self,
        user_id: UUID,
        query: str,
        top_k: int = 5,
        memory_types: Optional[
            List[MemoryType]
        ] = None,
    ) -> List[
        MemorySearchResult
    ]:
        """
        Retrieve semantically relevant memories.
        """

        logger.info(
            f"""
            Retrieving memory
            user_id={user_id}
            top_k={top_k}
            """
        )

        query_embedding = (
            await self._generate_embedding(
                query
            )
        )

        memory_type_filter = (
            [
                memory_type.value
                for memory_type
                in (
                    memory_types
                    or []
                )
            ]
        )

        result = (
            self.supabase.rpc(
                settings.PGVECTOR_RPC_FUNCTION,
                {
                    "query_embedding": (
                        query_embedding
                    ),
                    "match_count": top_k,
                    "user_filter": str(
                        user_id
                    ),
                    "memory_types": (
                        memory_type_filter
                    ),
                },
            ).execute()
        )

        memories = []

        for item in result.data:

            memories.append(
                MemorySearchResult(
                    memory_id=item["id"],
                    content=item[
                        "content"
                    ],
                    similarity_score=item[
                        "similarity"
                    ],
                    metadata=item.get(
                        "metadata",
                        {},
                    ),
                    emotional_context=(
                        item.get(
                            "emotional_context"
                        )
                    ),
                    created_at=(
                        item.get(
                            "created_at",
                            datetime.now(
                                timezone.utc
                            ),
                        )
                    ),
                )
            )

        ranked_memories = (
            await self._rank_memories(
                memories
            )
        )

        return ranked_memories

    # ════════════════════════════════════════════════════════════════
    # Memory Ranking
    # ════════════════════════════════════════════════════════════════

    async def _rank_memories(
        self,
        memories: List[
            MemorySearchResult
        ],
    ) -> List[
        MemorySearchResult
    ]:
        """
        Rank memories using:
        - semantic similarity
        - emotional relevance
        - recency
        """

        current_time = datetime.now(
            timezone.utc
        )

        scored_memories = []

        for memory in memories:

            age_hours = (
                current_time
                - memory.created_at
            ).total_seconds() / 3600

            recency_score = max(
                0,
                1 - (
                    age_hours / 720
                ),
            )

            final_score = (
                memory.similarity_score
                * 0.7
                + recency_score * 0.3
            )

            scored_memories.append(
                (
                    final_score,
                    memory,
                )
            )

        scored_memories.sort(
            key=lambda x: x[0],
            reverse=True,
        )

        return [
            memory
            for _, memory
            in scored_memories
        ]

    # ════════════════════════════════════════════════════════════════
    # Embedding Generation
    # ════════════════════════════════════════════════════════════════

    async def _generate_embedding(
        self,
        text: str,
    ) -> List[float]:
        """
        Generate vector embeddings.
        """

        embedding = (
            self.embedding_model.encode(
                text,
                normalize_embeddings=True,
            )
        )

        return embedding.tolist()

    # ════════════════════════════════════════════════════════════════
    # Memory Chunking
    # ════════════════════════════════════════════════════════════════

    async def _chunk_content(
        self,
        content: str,
        chunk_size: int = 500,
    ) -> List[str]:
        """
        Intelligent memory chunking.
        """

        if len(content) <= chunk_size:
            return [content]

        words = content.split()

        chunks = []

        current_chunk = []

        current_length = 0

        for word in words:

            word_length = len(word)

            if (
                current_length
                + word_length
                > chunk_size
            ):

                chunks.append(
                    " ".join(
                        current_chunk
                    )
                )

                current_chunk = []

                current_length = 0

            current_chunk.append(
                word
            )

            current_length += (
                word_length + 1
            )

        if current_chunk:

            chunks.append(
                " ".join(
                    current_chunk
                )
            )

        return chunks

    # ════════════════════════════════════════════════════════════════
    # Memory Summarization
    # ════════════════════════════════════════════════════════════════

    async def summarize_memories(
        self,
        user_id: UUID,
    ) -> Dict[str, Any]:
        """
        Generate compressed memory summaries.
        """

        recent_memories = (
            self.supabase.table(
                settings.PGVECTOR_TABLE
            )
            .select("*")
            .eq(
                "user_id",
                str(user_id),
            )
            .order(
                "created_at",
                desc=True,
            )
            .limit(20)
            .execute()
        )

        summary = []

        for memory in (
            recent_memories.data
        ):

            summary.append(
                {
                    "content": (
                        memory[
                            "content"
                        ][:150]
                    ),
                    "type": (
                        memory[
                            "memory_type"
                        ]
                    ),
                }
            )

        return {
            "user_id": str(user_id),
            "summary": summary,
            "generated_at": (
                datetime.now(
                    timezone.utc
                ).isoformat()
            ),
        }

    # ════════════════════════════════════════════════════════════════
    # Health Memory Storage
    # ════════════════════════════════════════════════════════════════

    async def store_health_event(
        self,
        user_id: UUID,
        event_content: str,
        emotional_context: Optional[
            str
        ] = None,
    ) -> Dict[str, Any]:
        """
        Store health-related memory.
        """

        return (
            await self.store_memory(
                user_id=user_id,
                content=event_content,
                memory_type=(
                    MemoryType.HEALTH
                ),
                emotional_context=(
                    emotional_context
                ),
                importance_score=0.9,
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Preference Memory
    # ════════════════════════════════════════════════════════════════

    async def store_preference_memory(
        self,
        user_id: UUID,
        preference: str,
    ) -> Dict[str, Any]:
        """
        Store user preference memory.
        """

        return (
            await self.store_memory(
                user_id=user_id,
                content=preference,
                memory_type=(
                    MemoryType
                    .PREFERENCE
                ),
                importance_score=0.8,
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Memory Cleanup
    # ════════════════════════════════════════════════════════════════

    async def cleanup_old_memories(
        self,
        days: int = 90,
    ) -> None:
        """
        Cleanup low-importance stale memories.
        """

        cutoff_date = (
            datetime.now(
                timezone.utc
            )
            - timedelta(days=days)
        )

        self.supabase.table(
            settings.PGVECTOR_TABLE
        ).delete().lt(
            "created_at",
            cutoff_date.isoformat(),
        ).lt(
            "importance_score",
            0.3,
        ).execute()

        logger.info(
            """
            Old memories cleaned successfully
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Memory Fingerprinting
    # ════════════════════════════════════════════════════════════════

    async def generate_memory_hash(
        self,
        content: str,
    ) -> str:
        """
        Generate memory fingerprint.
        """

        return hashlib.sha256(
            content.encode()
        ).hexdigest()

    # ════════════════════════════════════════════════════════════════
    # Service Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> bool:
        """
        Validate memory system readiness.
        """

        try:

            test_embedding = (
                await self
                ._generate_embedding(
                    "memory health check"
                )
            )

            return (
                len(test_embedding)
                > 0
            )

        except Exception as e:

            logger.error(
                f"""
                Memory service health check failed
                error={str(e)}
                """
            )

            return False
        
        # ════════════════════════════════════════════════════════════════
    # Recent Memories
    # ════════════════════════════════════════════════════════════════

    async def get_recent_memories(
        self,
        user_id: UUID,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve recent memories.
        """

        result = (
            self.supabase.table(
                settings.PGVECTOR_TABLE
            )
            .select("*")
            .eq(
                "user_id",
                str(user_id),
            )
            .order(
                "created_at",
                desc=True,
            )
            .limit(limit)
            .execute()
        )

        return result.data or []

    # ════════════════════════════════════════════════════════════════
    # Contextual Memory Retrieval
    # ════════════════════════════════════════════════════════════════

    async def retrieve_contextual_memory(
        self,
        user_id: UUID,
        query: str,
        limit: int = 5,
    ):
        """
        Retrieve contextual memory.
        """

        return await self.retrieve_memory(
            user_id=user_id,
            query=query,
            top_k=limit,
        )

    # ════════════════════════════════════════════════════════════════
    # Conversation History
    # ════════════════════════════════════════════════════════════════

    async def get_conversation_history(
        self,
        user_id: UUID,
        limit: int = 20,
    ):
        """
        Retrieve user conversation history.
        """

        result = (
            self.supabase.table(
                settings.PGVECTOR_TABLE
            )
            .select("*")
            .eq(
                "user_id",
                str(user_id),
            )
            .order(
                "created_at",
                desc=True,
            )
            .limit(limit)
            .execute()
        )

        return result.data or []

    # ════════════════════════════════════════════════════════════════
    # Memory Summary
    # ════════════════════════════════════════════════════════════════

    async def generate_memory_summary(
        self,
        user_id: UUID,
    ):
        """
        Generate memory summary.
        """

        return await self.summarize_memories(
            user_id
        )

    # ════════════════════════════════════════════════════════════════
    # Clear User Memories
    # ════════════════════════════════════════════════════════════════

    async def clear_user_memories(
        self,
        user_id: UUID,
    ) -> bool:
        """
        Delete all user memories.
        """

        self.supabase.table(
            settings.PGVECTOR_TABLE
        ).delete().eq(
            "user_id",
            str(user_id),
        ).execute()

        return True


# ════════════════════════════════════════════════════════════════════
# Global Memory Service
# ════════════════════════════════════════════════════════════════════

memory_service = MemoryService()