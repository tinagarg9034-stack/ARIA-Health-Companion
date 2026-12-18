from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Dict, List, Optional
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    status,
)
from fastapi.responses import StreamingResponse
from loguru import logger
from pydantic import BaseModel, Field

from agents.orchestrator_agent import (
    OrchestratorAgent,
    OrchestratorRequest,
)
from auth.auth_service import (
    AuthService,
    auth_service,
)

from services.ai_service import (
    AICompletionRequest,
    ai_service,
)


# ════════════════════════════════════════════════════════════════════
# Router
# ════════════════════════════════════════════════════════════════════

router = APIRouter(
    prefix="/chat",
    tags=["AI Chat"],
)


# ════════════════════════════════════════════════════════════════════
# Request / Response Models
# ════════════════════════════════════════════════════════════════════

class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000,
    )

    language: str = "en"

    conversation_id: Optional[
        str
    ] = None

    session_id: Optional[str] = None

    image_urls: List[str] = Field(
        default_factory=list
    )

    voice_enabled: bool = False

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class ChatResponse(BaseModel):
    success: bool

    response: str

    conversation_id: Optional[
        str
    ]

    agents_used: List[str]

    emergency_detected: bool

    timestamp: datetime


# ════════════════════════════════════════════════════════════════════
# Dependency Injection
# ════════════════════════════════════════════════════════════════════

async def get_authenticated_user(
    request: Request,
) -> Dict[str, Any]:
    """
    JWT authentication dependency.
    """

    auth_header = request.headers.get(
        "Authorization"
    )

    if not auth_header:

        raise HTTPException(
            status_code=401,
            detail=(
                "Authorization header missing"
            ),
        )

    try:

        token = auth_header.replace(
            "Bearer ",
            ""
        )

        user = (
            await auth_service
            .get_current_user(
                token
            )
        )

        return user

    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )


# ════════════════════════════════════════════════════════════════════
# Temporary Service Factory
# Replace with DI container later
# ════════════════════════════════════════════════════════════════════

async def get_orchestrator():
    """
    Orchestrator dependency.
    """

    
    from agents.emergency_agent import (
        emergency_agent,
    )
    from agents.memory_agent import (
        memory_agent,
    )
    from agents.reasoning_agent import (
        reasoning_agent,
    )
    from agents.vision_agent import (
        vision_agent,
    )
    from services.memory_service import (
        memory_service,
    )
    from services.voice_service import (
        voice_service,
    )

    return OrchestratorAgent(
    reasoning_agent=reasoning_agent,
    memory_agent=memory_agent,
    emergency_agent=emergency_agent,
    vision_agent=vision_agent,
    voice_agent=voice_service,

    ai_service=ai_service,
    memory_service=memory_service,
)


# ════════════════════════════════════════════════════════════════════
# Standard Chat Endpoint
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/message",
    response_model=ChatResponse,
)
async def create_chat_message(
    payload: ChatRequest,
    user: Dict[str, Any] = Depends(
        get_authenticated_user
    ),
    orchestrator:
    OrchestratorAgent = Depends(
        get_orchestrator
    ),
):
    """
    Main AI conversation endpoint.
    """

    try:

        logger.info(
            f"""
            Chat request received
            user_id={user['id']}
            """
        )

        orchestrator_request = (
            OrchestratorRequest(
                user_id=UUID(
                    user["id"]
                ),
                message=(
                    payload.message
                ),
                language=(
                    payload.language
                ),
                voice_enabled=(
                    payload
                    .voice_enabled
                ),
                image_urls=(
                    payload.image_urls
                ),
                metadata=(
                    payload.metadata
                ),
                conversation_id=(
                    payload
                    .conversation_id
                ),
            )
        )

        result = (
            await orchestrator
            .process_request(
                orchestrator_request
            )
        )

        return ChatResponse(
            success=True,
            response=(
                result.final_response
            ),
            conversation_id=(
                payload
                .conversation_id
            ),
            agents_used=(
                result.agents_used
            ),
            emergency_detected=(
                result
                .emergency_detected
            ),
            timestamp=(
                datetime.now(
                    timezone.utc
                )
            ),
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Chat route failure
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "AI conversation failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Streaming Chat Endpoint
# ════════════════════════════════════════════════════════════════════

@router.post("/stream")
async def stream_chat_response(
    payload: ChatRequest,
    user: Dict[str, Any] = Depends(
        get_authenticated_user
    ),
):
    """
    Real-time token streaming endpoint.
    """

    async def event_stream(
    ) -> AsyncGenerator[str, None]:

        try:

            ai_request = (
                AICompletionRequest(
                    user_message=(
                        payload.message
                    ),
                    language=(
                        payload.language
                    ),
                    stream=True,
                )
            )

            async for token in (
                ai_service
                .stream_completion(
                    ai_request
                )
            ):

                chunk = {
                    "type": "token",
                    "content": token,
                }

                yield (
                    f"data: "
                    f"{json.dumps(chunk)}\n\n"
                )

            yield (
                "data: "
                "{\"type\":\"done\"}\n\n"
            )

        except Exception as e:

            logger.exception(
                f"""
                Streaming failure
                error={str(e)}
                """
            )

            error_chunk = {
                "type": "error",
                "message":
                    "Streaming failed",
            }

            yield (
                f"data: "
                f"{json.dumps(error_chunk)}"
                "\n\n"
            )

    return StreamingResponse(
        event_stream(),
        media_type=(
            "text/event-stream"
        ),
        headers={
            "Cache-Control":
                "no-cache",
            "Connection":
                "keep-alive",
            "X-Accel-Buffering":
                "no",
        },
    )


# ════════════════════════════════════════════════════════════════════
# Conversation Health Endpoint
# ════════════════════════════════════════════════════════════════════

@router.get("/health")
async def chat_health():
    """
    Chat infrastructure health check.
    """

    return {
        "success": True,
        "service": "chat",
        "status": "healthy",
        "timestamp": (
            datetime.now(
                timezone.utc
            ).isoformat()
        ),
    }