from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Request,
)
from loguru import logger
from pydantic import BaseModel, Field

from auth.auth_service import (
    auth_service,
)
from database.pgvector_client import (
    pgvector_client,
)
from services.memory_service import (
    memory_service,
)


# ════════════════════════════════════════════════════════════════════
# Router
# ════════════════════════════════════════════════════════════════════

router = APIRouter(
    prefix="/memory",
    tags=["Memory"],
)
security = HTTPBearer(auto_error=False)

# ════════════════════════════════════════════════════════════════════
# Response Models
# ════════════════════════════════════════════════════════════════════

class MemoryAPIResponse(
    BaseModel
):
    success: bool

    message: str

    data: Optional[
        Dict[str, Any]
    ] = None

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Auth Dependency
# ════════════════════════════════════════════════════════════════════

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):

    
    """
    Secure authenticated user retrieval.
    """
    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Authorization header missing",
        )

    try:

        token = credentials.credentials

        return await auth_service.get_current_user(
            token
        )

    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )


# ════════════════════════════════════════════════════════════════════
# Recent Memories
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/recent",
    response_model=MemoryAPIResponse,
)
async def get_recent_memories(
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
    ),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Retrieve recent user memories.
    """

    try:

        memories = (
            await memory_service
            .get_recent_memories(
                user_id=UUID(
                    current_user["id"]
                ),
                limit=limit,
            )
        )

        return MemoryAPIResponse(
            success=True,
            message=(
                "Recent memories retrieved"
            ),
            data={
                "memories":
                    memories,
                "count":
                    len(memories),
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Recent memory retrieval failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Memory retrieval failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Semantic Search
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/search",
    response_model=MemoryAPIResponse,
)
async def search_memories(
    query: str = Query(
        ...,
        min_length=2,
        max_length=500,
    ),
    top_k: int = Query(
        default=5,
        ge=1,
        le=20,
    ),
    memory_type:
    Optional[str] = Query(
        default=None
    ),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Semantic memory retrieval.
    """

    try:

        memory_types = (
            [memory_type]
            if memory_type
            else None
        )

        results = (
            await pgvector_client
            .semantic_search(
                user_id=UUID(
                    current_user["id"]
                ),
                query=query,
                top_k=top_k,
                memory_types=(
                    memory_types
                ),
            )
        )

        return MemoryAPIResponse(
            success=True,
            message=(
                "Semantic search completed"
            ),
            data={
                "query": query,
                "results":
                    results,
                "count":
                    len(results),
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Semantic search failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Semantic retrieval failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Contextual Recall
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/context",
    response_model=MemoryAPIResponse,
)
async def get_contextual_memory(
    query: str = Query(
        ...,
        min_length=2,
        max_length=500,
    ),
    top_k: int = Query(
        default=5,
        ge=1,
        le=15,
    ),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Context-aware memory retrieval.
    """

    try:

        context = (
            await memory_service
            .retrieve_contextual_memory(
                user_id=UUID(
                    current_user["id"]
                ),
                query=query,
                limit=top_k,
            )
        )

        return MemoryAPIResponse(
            success=True,
            message=(
                "Contextual memories retrieved"
            ),
            data={
                "context":
                    context,
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Context retrieval failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Context retrieval failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Conversation History
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/history",
    response_model=MemoryAPIResponse,
)
async def get_conversation_history(
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
    ),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Retrieve conversation history.
    """

    try:

        history = (
            await memory_service
            .get_conversation_history(
                user_id=UUID(
                    current_user["id"]
                ),
                limit=limit,
            )
        )

        return MemoryAPIResponse(
            success=True,
            message=(
                "Conversation history retrieved"
            ),
            data={
                "history":
                    history,
                "count":
                    len(history),
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            History retrieval failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Conversation history retrieval failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Memory Summary
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/summary",
    response_model=MemoryAPIResponse,
)
async def get_memory_summary(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Generate user memory summary.
    """

    try:

        summary = (
            await memory_service
            .generate_memory_summary(
                user_id=UUID(
                    current_user["id"]
                )
            )
        )

        return MemoryAPIResponse(
            success=True,
            message=(
                "Memory summary generated"
            ),
            data={
                "summary":
                    summary,
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Memory summary failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Memory summary failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Clear User Memories
# ════════════════════════════════════════════════════════════════════

@router.delete(
    "/clear",
    response_model=MemoryAPIResponse,
)
async def clear_memories(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Securely clear user memories.
    """

    try:

        deleted = (
            await memory_service
            .clear_user_memories(
                user_id=UUID(
                    current_user["id"]
                )
            )
        )

        if not deleted:

            raise HTTPException(
                status_code=500,
                detail=(
                    "Memory cleanup failed"
                ),
            )

        return MemoryAPIResponse(
            success=True,
            message=(
                "User memories cleared"
            ),
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Memory cleanup failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Memory cleanup failed"
            ),
        )