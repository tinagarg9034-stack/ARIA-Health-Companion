from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import UUID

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
from services.context_service import (
    context_service,
)
from services.memory_service import (
    memory_service,
)


# ════════════════════════════════════════════════════════════════════
# Router
# ════════════════════════════════════════════════════════════════════

router = APIRouter(
    prefix="/context",
    tags=["Context"],
)


# ════════════════════════════════════════════════════════════════════
# Response Models
# ════════════════════════════════════════════════════════════════════

class ContextAPIResponse(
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


class ContextRefreshRequest(
    BaseModel
):
    current_message: str

    session_id: Optional[
        str
    ] = None

    language: str = "en"

    emotional_state: Optional[
        str
    ] = None


# ════════════════════════════════════════════════════════════════════
# Authentication Dependency
# ════════════════════════════════════════════════════════════════════

async def get_current_user(
    request: Request,
):
    """
    Secure JWT-authenticated
    user retrieval.
    """

    auth_header = request.headers.get(
        "Authorization"
    )

    if not auth_header:

        raise HTTPException(
            status_code=401,
            detail=(
                "Authorization required"
            ),
        )

    try:

        token = auth_header.replace(
            "Bearer ",
            ""
        )

        return (
            await auth_service
            .get_current_user(
                token
            )
        )

    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )


# ════════════════════════════════════════════════════════════════════
# Current Context
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/current",
    response_model=ContextAPIResponse,
)
async def get_current_context(
    session_id: Optional[
        str
    ] = Query(default=None),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Retrieve active contextual state.
    """

    try:

        context = None

        if session_id:

            context = (
                await context_service
                .get_session_context(
                    session_id
                )
            )

        if not context:

            recent_memories = (
                await memory_service
                .get_recent_memories(
                    user_id=UUID(
                        current_user[
                            "id"
                        ]
                    ),
                    limit=10,
                )
            )

            context = {
                "recent_memories":
                    recent_memories,
                "context_ready":
                    True,
            }

        return ContextAPIResponse(
            success=True,
            message=(
                "Current context retrieved"
            ),
            data=context,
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
# Session Context
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/session/{session_id}",
    response_model=ContextAPIResponse,
)
async def get_session_context(
    session_id: str,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Retrieve contextual session state.
    """

    try:

        session_context = (
            await context_service
            .get_session_context(
                session_id
            )
        )

        if not session_context:

            raise HTTPException(
                status_code=404,
                detail=(
                    "Session context not found"
                ),
            )

        return ContextAPIResponse(
            success=True,
            message=(
                "Session context retrieved"
            ),
            data=session_context,
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Session retrieval failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Session retrieval failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Emotional State
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/emotional-state",
    response_model=ContextAPIResponse,
)
async def get_emotional_state(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Retrieve emotional continuity context.
    """

    try:

        recent_memories = (
            await memory_service
            .get_recent_memories(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                ),
                limit=25,
            )
        )

        emotional_keywords = [
            "stress",
            "anxiety",
            "panic",
            "overwhelmed",
            "happy",
            "calm",
            "sad",
        ]

        emotional_counts = {}

        for memory in (
            recent_memories
        ):

            content = str(
                memory.get(
                    "content",
                    "",
                )
            ).lower()

            for keyword in (
                emotional_keywords
            ):

                if keyword in content:

                    emotional_counts[
                        keyword
                    ] = (
                        emotional_counts.get(
                            keyword,
                            0,
                        )
                        + 1
                    )

        dominant_state = None

        if emotional_counts:

            dominant_state = max(
                emotional_counts,
                key=(
                    emotional_counts
                    .get
                ),
            )

        return ContextAPIResponse(
            success=True,
            message=(
                "Emotional context retrieved"
            ),
            data={
                "dominant_emotional_state":
                    dominant_state,
                "emotional_signals":
                    emotional_counts,
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Emotional context retrieval failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Emotional context failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Refresh Context
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/refresh",
    response_model=ContextAPIResponse,
)
async def refresh_context(
    request_data:
    ContextRefreshRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Rebuild optimized AI context.
    """

    try:

        refreshed_context = (
            await context_service
            .build_context(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                ),
                message=(
                    request_data
                    .current_message
                ),
                session_id=(
                    request_data
                    .session_id
                ),
                language=(
                    request_data
                    .language
                ),
                emotional_state=(
                    request_data
                    .emotional_state
                ),
            )
        )

        if (
            request_data
            .session_id
        ):

            await context_service \
                .update_session_context(
                    session_id=(
                        request_data
                        .session_id
                    ),
                    context=(
                        refreshed_context
                    ),
                )

        return ContextAPIResponse(
            success=True,
            message=(
                "Context refreshed successfully"
            ),
            data=refreshed_context,
        )

    except Exception as e:

        logger.exception(
            f"""
            Context refresh failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Context refresh failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Clear Context
# ════════════════════════════════════════════════════════════════════

@router.delete(
    "/clear",
    response_model=ContextAPIResponse,
)
async def clear_context(
    session_id: Optional[
        str
    ] = Query(default=None),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Clear active contextual session.
    """

    try:

        if (
            session_id
            and session_id
            in context_service
            .active_sessions
        ):

            del context_service \
                .active_sessions[
                    session_id
                ]

        return ContextAPIResponse(
            success=True,
            message=(
                "Context cleared successfully"
            ),
            data={
                "session_id":
                    session_id,
                "cleared":
                    True,
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Context clear failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Context clear failed"
            ),
        )