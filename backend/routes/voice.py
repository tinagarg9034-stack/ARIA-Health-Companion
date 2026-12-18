from __future__ import annotations

from email.mime import audio
import json
from datetime import datetime, timezone
import tempfile
from typing import Any, AsyncGenerator, Dict, Optional
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
)
from fastapi.responses import StreamingResponse
from loguru import logger
from pydantic import BaseModel, Field

from agents.orchestrator_agent import (
    OrchestratorAgent,
    OrchestratorRequest,
)
from auth.auth_service import (
    auth_service,
)
from services.ai_service import (
    AICompletionRequest,
    ai_service,
)
from services.memory_service import (
    memory_service,
)
from services.voice_service import (
    voice_service,
)

import re

def clean_for_tts(text: str) -> str:
    text = re.sub(r'#{1,6}\s*', '', text)        # remove # ## ### etc
    text = re.sub(r'[*_`~]', '', text)            # remove * _ ` ~
    text = re.sub(r'^\s*[-•]\s+', '', text, flags=re.MULTILINE)  # bullets
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE) # 1. 2. 3.
    text = re.sub(r'<[^>]+>', '', text)           # html tags
    text = re.sub(r'https?://\S+', '', text)      # urls
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# ════════════════════════════════════════════════════════════════════
# Router
# ════════════════════════════════════════════════════════════════════

router = APIRouter(
    prefix="/voice",
    tags=["Voice"],
)


# ════════════════════════════════════════════════════════════════════
# Request / Response Models
# ════════════════════════════════════════════════════════════════════

class VoiceResponseRequest(
    BaseModel
):
    text: str = Field(
        min_length=1,
        max_length=4000,
    )

    language: str = "en"

    session_id: Optional[
        str
    ] = None

    conversation_id: Optional[
        str
    ] = None

    stream: bool = False

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class SpeakRequest(BaseModel):
    text: str = Field(
        min_length=1,
        max_length=5000,
    )

    language: str = "en"


class VoiceSessionRequest(
    BaseModel
):
    language: str = "en"


class VoiceAPIResponse(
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
    request: Request,
):
    """
    Authenticated user dependency.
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
# Orchestrator Dependency
# ════════════════════════════════════════════════════════════════════

async def get_orchestrator():
    """
    Dependency injection layer.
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
    from services.voice_service import (
        voice_service,
    )
    from services.memory_service import (
        memory_service,
    )

    return OrchestratorAgent(
        reasoning_agent=reasoning_agent,
        memory_agent=memory_agent,
        emergency_agent=emergency_agent,
        vision_agent=vision_agent,
        voice_agent=voice_service,
        
        ai_service=ai_service,
        memory_service= memory_service,
    )


# ════════════════════════════════════════════════════════════════════
# Speech-To-Text Endpoint
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/transcribe",
    response_model=VoiceAPIResponse,
)
async def transcribe_audio(
    request: Request,
    audio: UploadFile = File(...),
    language: Optional[str] = Form(
        default="en"
    ),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Production speech-to-text endpoint.
    """

    try:

        if not (
            audio.content_type
            and audio.content_type
            .startswith("audio/")
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    "Invalid audio file"
                ),
            )

        audio_bytes = await audio.read()

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".wav"
        ) as temp_audio:

            temp_audio.write(audio_bytes)

            temp_audio_path = temp_audio.name

        result = (
            await voice_service
            .transcribe_audio(
                audio_path=temp_audio_path,
                language=language,
            )
        )

        return VoiceAPIResponse(
            success=True,
            message=(
                "Audio transcribed successfully"
            ),
            data=result,
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Voice transcription failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Voice transcription failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Conversational Voice AI
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/respond",
    response_model=VoiceAPIResponse,
)
async def generate_voice_response(
    payload:
    VoiceResponseRequest,
    current_user=Depends(
        get_current_user
    ),
    orchestrator:
    OrchestratorAgent = Depends(
        get_orchestrator
    ),
):
    """
    Voice-aware conversational AI.
    """

    try:

        orchestrator_request = (
            OrchestratorRequest(
                user_id=UUID(
                    current_user["id"]
                ),
                message=payload.text,
                language=(
                    payload.language
                ),
                voice_enabled=True,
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

        voice_output = (
            await voice_service
            .synthesize_speech(
                text=clean_for_tts(
                    result
                    .final_response
                ),
                language=(
                    payload.language
                ),
            )
        )

        return VoiceAPIResponse(
            success=True,
            message=(
                "Voice response generated"
            ),
            data={
                "text_response":
                    result
                    .final_response,
                "audio_response":
                    voice_output,
                "agents_used":
                    result
                    .agents_used,
            },
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Voice response generation failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Voice response failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Text-To-Speech Endpoint
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/speak",
    response_model=VoiceAPIResponse,
)
async def text_to_speech(
    payload: SpeakRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Production TTS endpoint.
    """

    try:

        result = (
            await voice_service
            .synthesize_speech(
                text=payload.text,
                language=(
                    payload.language
                ),
            )
        )

        return VoiceAPIResponse(
            success=True,
            message=(
                "Speech generated successfully"
            ),
            data=result,
        )

    except Exception as e:

        logger.exception(
            f"""
            TTS generation failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Speech generation failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Start Voice Session
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/session/start",
    response_model=VoiceAPIResponse,
)
async def start_voice_session(
    payload:
    VoiceSessionRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Create realtime voice session.
    """

    try:

        session = (
            await voice_service
            .start_voice_session(
                user_id=UUID(
                    current_user["id"]
                ),
                language=(
                    payload.language
                ),
            )
        )

        return VoiceAPIResponse(
            success=True,
            message=(
                "Voice session started"
            ),
            data=session,
        )

    except Exception as e:

        logger.exception(
            f"""
            Voice session creation failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to start voice session"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# End Voice Session
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/session/end",
    response_model=VoiceAPIResponse,
)
async def end_voice_session(
    session_id: str,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Safely terminate voice session.
    """

    try:

        closed = (
            await voice_service
            .end_voice_session(
                session_id
            )
        )

        if not closed:

            raise HTTPException(
                status_code=404,
                detail=(
                    "Session not found"
                ),
            )

        return VoiceAPIResponse(
            success=True,
            message=(
                "Voice session ended"
            ),
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Session termination failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Voice session termination failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Streaming Voice Responses
# ════════════════════════════════════════════════════════════════════

@router.post("/stream")
async def stream_voice_response(
    payload:
    VoiceResponseRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Realtime conversational voice streaming.
    """

    async def event_stream(
    ) -> AsyncGenerator[str, None]:

        try:

            ai_request = (
                AICompletionRequest(
                    user_message=(
                        payload.text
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
                if not token or not token.strip():
                    continue

                audio_chunk = (
                    await voice_service
                    .synthesize_speech(
                        text=token,
                        language=(
                            payload
                            .language
                        ),
                    )
                )

                chunk = {
                    "type":
                        "voice_chunk",
                    "text":
                        token,
                    "audio":
                        audio_chunk[
                            "audio_base64"
                        ],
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
                Voice streaming failure
                error={str(e)}
                """
            )

            yield (
                "data: "
                "{\"type\":\"error\"}\n\n"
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
# Voice Health Check
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/health",
    response_model=VoiceAPIResponse,
)
async def voice_health():
    """
    Voice infrastructure health endpoint.
    """

    try:

        healthy_data = (
            await voice_service
            .health_check()
        )

        return VoiceAPIResponse(
            success=healthy_data["healthy"],
            message=(
                "Voice service healthy"
                if healthy_data["healthy"]
                else
                "Voice service unhealthy"
            ),
            data={
                "service":
                    "voice",
                "status":
                    "healthy"
                    if healthy_data["healthy"]
                    else "unhealthy",
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Voice health check failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Voice health check failed"
            ),
        )