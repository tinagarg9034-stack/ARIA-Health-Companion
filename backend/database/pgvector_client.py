from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

import numpy as np
from loguru import logger
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer

from config import settings
from database.supabase_client import (
    supabase_db,
)


# ════════════════════════════════════════════════════════════════════
# Vector Models
# ════════════════════════════════════════════════════════════════════

class VectorMemoryRecord(
    BaseModel
):
    user_id: UUID

    content: str

    embedding: List[float]

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )

    memory_type: str

    emotional_context: Optional[
        str
    ] = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


class VectorSearchResult(
    BaseModel
):
    id: str

    content: str

    similarity_score: float

    metadata: Dict[str, Any]

    memory_type: str

    emotional_context: Optional[
        str
    ]

    created_at: Optional[
        datetime
    ] = None


# ════════════════════════════════════════════════════════════════════
# PGVector Client
# ════════════════════════════════════════════════════════════════════

class PGVectorClient:
    """
    Enterprise-grade vector database layer
    for ARIA Health Companion.

    Responsibilities:
    - embedding storage
    - semantic retrieval
    - contextual memory search
    - pgvector orchestration
    - scalable AI memory infrastructure
    """

    _instance: Optional[
        "PGVectorClient"
    ] = None

    _lock = asyncio.Lock()

    # ════════════════════════════════════════════════════════════════
    # Singleton Pattern
    # ════════════════════════════════════════════════════════════════

    def __new__(
        cls,
    ) -> "PGVectorClient":

        if cls._instance is None:

            cls._instance = super(
                PGVectorClient,
                cls,
            ).__new__(cls)

        return cls._instance

    # ════════════════════════════════════════════════════════════════
    # Initialization
    # ════════════════════════════════════════════════════════════════

    def __init__(
        self,
    ) -> None:

        if not hasattr(
            self,
            "embedding_model",
        ):

            self.embedding_model = (
                SentenceTransformer(
                    settings
                    .EMBEDDING_MODEL
                )
            )

            logger.success(
                """
                PGVector client initialized
                """
            )

    # ════════════════════════════════════════════════════════════════
    # Embedding Generation
    # ════════════════════════════════════════════════════════════════

    async def generate_embedding(
        self,
        text: str,
    ) -> List[float]:
        """
        Generate semantic embeddings.
        """

        try:

            embedding = (
                await asyncio.to_thread(
                    self.embedding_model
                    .encode,
                    text,
                    normalize_embeddings=True,
                )
            )

            return embedding.tolist()

        except Exception as e:

            logger.error(
                f"""
                Embedding generation failed
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Embedding generation failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Store Vector Memory
    # ════════════════════════════════════════════════════════════════

    async def store_embedding(
        self,
        user_id: UUID,
        content: str,
        memory_type: str,
        metadata: Optional[
            Dict[str, Any]
        ] = None,
        emotional_context:
        Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Persist vector memory into pgvector.
        """

        try:

            embedding = (
                await self
                .generate_embedding(
                    content
                )
            )

            vector_payload = (
                VectorMemoryRecord(
                    user_id=user_id,
                    content=content,
                    embedding=embedding,
                    metadata=(
                        metadata
                        or {}
                    ),
                    memory_type=(
                        memory_type
                    ),
                    emotional_context=(
                        emotional_context
                    ),
                )
            )

            result = (
                await supabase_db
                .insert(
                    table=(
                        settings
                        .PGVECTOR_TABLE
                    ),
                    payload=(
                        vector_payload
                        .model_dump(
                            mode="json"
                        )
                    ),
                )
            )

            logger.info(
                """
                Vector memory stored
                """
            )

            return result

        except Exception as e:

            logger.exception(
                f"""
                Vector storage failed
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Vector memory storage failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Semantic Search
    # ════════════════════════════════════════════════════════════════

    async def semantic_search(
        self,
        user_id: UUID,
        query: str,
        top_k: int = 5,
        memory_types:
        Optional[List[str]] = None,
        metadata_filters:
        Optional[
            Dict[str, Any]
        ] = None,
    ) -> List[
        Dict[str, Any]
    ]:
        """
        pgvector semantic similarity search.
        """

        try:

            query_embedding = (
                await self
                .generate_embedding(
                    query
                )
            )

            rpc_payload = {
                "query_embedding":
                    query_embedding,
                "match_count":
                    top_k,
                "filter_user_id":
                    str(user_id),
            }

            if memory_types:

                rpc_payload[
                    "memory_types"
                ] = memory_types

            if metadata_filters:

                rpc_payload[
                    "metadata_filters"
                ] = (
                    metadata_filters
                )

            results = (
                await supabase_db
                .execute_rpc(
                    function_name=(
                        settings
                        .PGVECTOR_RPC_FUNCTION
                    ),
                    params=rpc_payload,
                )
            )

            formatted_results = []

            for item in (
                results or []
            ):

                formatted_results.append(
                    VectorSearchResult(
                        id=item["id"],
                        content=item[
                            "content"
                        ],
                        similarity_score=(
                            item.get(
                                "similarity",
                                0.0,
                            )
                        ),
                        metadata=item.get(
                            "metadata",
                            {},
                        ),
                        memory_type=item.get(
                            "memory_type",
                            "general",
                        ),
                        emotional_context=item.get(
                            "emotional_context"
                        ),
                        created_at=item.get(
                            "created_at"
                        ),
                    ).model_dump()
                )

            logger.info(
                f"""
                Semantic retrieval completed
                results={len(formatted_results)}
                """
            )

            return formatted_results

        except Exception as e:

            logger.exception(
                f"""
                Semantic search failed
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Semantic retrieval failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Recency-Aware Retrieval
    # ════════════════════════════════════════════════════════════════

    async def recency_weighted_search(
        self,
        user_id: UUID,
        query: str,
        top_k: int = 5,
    ) -> List[
        Dict[str, Any]
    ]:
        """
        Recency-aware memory retrieval.
        """

        results = (
            await self.semantic_search(
                user_id=user_id,
                query=query,
                top_k=top_k * 2,
            )
        )

        scored_results = []

        for item in results:

            similarity = item[
                "similarity_score"
            ]

            created_at = (
                item.get(
                    "created_at"
                )
            )

            recency_bonus = 0.0

            if created_at:

                if isinstance(
                    created_at,
                    str,
                ):

                    created_at = (
                        datetime
                        .fromisoformat(
                            created_at.replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    )

                age_days = (
                    datetime.now(
                        timezone.utc
                    )
                    - created_at
                ).days

                recency_bonus = max(
                    0,
                    0.15
                    - (
                        age_days
                        * 0.002
                    ),
                )

            final_score = (
                similarity
                + recency_bonus
            )

            item[
                "final_score"
            ] = final_score

            scored_results.append(
                item
            )

        scored_results.sort(
            key=lambda x:
            x["final_score"],
            reverse=True,
        )

        return scored_results[
            :top_k
        ]

    # ════════════════════════════════════════════════════════════════
    # Emotional Context Search
    # ════════════════════════════════════════════════════════════════

    async def emotional_context_search(
        self,
        user_id: UUID,
        emotional_context: str,
        top_k: int = 5,
    ) -> List[
        Dict[str, Any]
    ]:
        """
        Retrieve emotionally aligned memories.
        """

        try:

            records = (
                await supabase_db
                .fetch_many(
                    table=(
                        settings
                        .PGVECTOR_TABLE
                    ),
                    filters={
                        "user_id":
                            str(
                                user_id
                            ),
                        "emotional_context":
                            emotional_context,
                    },
                    limit=top_k,
                )
            )

            return records

        except Exception as e:

            logger.error(
                f"""
                Emotional search failed
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Emotional retrieval failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Hybrid Retrieval Readiness
    # ════════════════════════════════════════════════════════════════

    async def hybrid_search(
        self,
        user_id: UUID,
        query: str,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """
        Future-ready hybrid retrieval pipeline.
        """

        semantic_results = (
            await self
            .semantic_search(
                user_id=user_id,
                query=query,
                top_k=top_k,
            )
        )

        return {
            "semantic_results":
                semantic_results,
            "hybrid_enabled":
                False,
            "reranking_ready":
                True,
        }

    # ════════════════════════════════════════════════════════════════
    # Delete Memory
    # ════════════════════════════════════════════════════════════════

    async def delete_memory(
        self,
        memory_id: str,
    ) -> bool:
        """
        Remove vector memory safely.
        """

        try:

            await supabase_db.delete(
                table=(
                    settings
                    .PGVECTOR_TABLE
                ),
                filters={
                    "id":
                        memory_id
                },
            )

            logger.warning(
                f"""
                Vector memory deleted
                memory_id={memory_id}
                """
            )

            return True

        except Exception as e:

            logger.error(
                f"""
                Memory deletion failed
                error={str(e)}
                """
            )

            return False

    # ════════════════════════════════════════════════════════════════
    # Vector Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate vector infrastructure.
        """

        try:

            embedding = (
                await self
                .generate_embedding(
                    "health-check"
                )
            )

            return {
                "healthy": True,
                "embedding_dimensions":
                    len(embedding),
                "vector_ready": True,
                "timestamp":
                    datetime.now(
                        timezone.utc
                    ).isoformat(),
            }

        except Exception as e:

            logger.error(
                f"""
                PGVector health failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
                "vector_ready": False,
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Instance
# ════════════════════════════════════════════════════════════════════

pgvector_client = PGVectorClient()