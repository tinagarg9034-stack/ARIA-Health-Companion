from __future__ import annotations

from typing import (
    Annotated,
    AsyncGenerator,
    Dict,
    Optional,
)

from fastapi import (
    Depends,
    Header,
    HTTPException,
    Request,
    status,
)
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from loguru import logger

from agents.orchestrator_agent import (
    orchestrator_agent,
)
from auth.auth_service import (
    auth_service,
)
from auth.jwt_handler import (
    jwt_handler,
)
from core.logger import (
    logger_manager,
)
from core.security import (
    security_manager,
)
from database.pgvector_client import (
    pgvector_client,
)
from database.supabase_client import (
    supabase_client,
)
from services.ai_service import (
    ai_service,
)
from services.context_service import (
    context_service,
)
from services.emergency_service import (
    emergency_service,
)
from services.memory_service import (
    memory_service,
)
from services.nudge_service import (
    nudge_service,
)
from services.pattern_service import (
    pattern_service,
)
from services.voice_service import (
    voice_service,
)


# ════════════════════════════════════════════════════════════════════
# Security Scheme
# ════════════════════════════════════════════════════════════════════

bearer_scheme = HTTPBearer(
    auto_error=False
)


# ════════════════════════════════════════════════════════════════════
# Authentication Dependencies
# ════════════════════════════════════════════════════════════════════

async def get_bearer_token(
    credentials:
    HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
) -> str:
    """
    Extract secure bearer token.
    """

    if not credentials:

        raise HTTPException(
            status_code=(
                status
                .HTTP_401_UNAUTHORIZED
            ),
            detail=(
                "Authentication required"
            ),
        )

    token = credentials.credentials

    if not token:

        raise HTTPException(
            status_code=(
                status
                .HTTP_401_UNAUTHORIZED
            ),
            detail="Invalid token",
        )

    return token


async def get_current_user(
    token: str = Depends(
        get_bearer_token
    ),
) -> Dict:
    """
    JWT-authenticated current user.
    """

    try:

        payload = (
            await jwt_handler
            .verify_token(
                token=token,
                expected_type=(
                    "access"
                ),
            )
        )

        user = (
            await auth_service
            .get_current_user(
                token
            )
        )

        if not user:

            raise HTTPException(
                status_code=404,
                detail=(
                    "User not found"
                ),
            )

        return user

    except HTTPException:

        raise

    except Exception as e:

        logger.warning(
            f"""
            Authentication failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=(
                status
                .HTTP_401_UNAUTHORIZED
            ),
            detail=(
                "Authentication failed"
            ),
        )


async def get_verified_user(
    current_user: Dict = Depends(
        get_current_user
    ),
) -> Dict:
    """
    Require verified user accounts.
    """

    if not current_user.get(
        "is_verified",
        False,
    ):

        raise HTTPException(
            status_code=403,
            detail=(
                "Account verification required"
            ),
        )

    return current_user


async def get_active_user(
    current_user: Dict = Depends(
        get_current_user
    ),
) -> Dict:
    """
    Require active user accounts.
    """

    if not current_user.get(
        "is_active",
        False,
    ):

        raise HTTPException(
            status_code=403,
            detail=(
                "Inactive account"
            ),
        )

    return current_user


# ════════════════════════════════════════════════════════════════════
# Request Context Dependencies
# ════════════════════════════════════════════════════════════════════

async def get_request_id(
    request: Request,
) -> Optional[str]:
    """
    Extract request correlation ID.
    """

    request_id = request.headers.get(
        "X-Request-ID"
    )

    if request_id:

        await logger_manager \
            .set_request_id(
                request_id
            )

    return request_id


async def get_request_metadata(
    request: Request,
) -> Dict:
    """
    Request metadata extraction.
    """

    return {
        "method":
            request.method,
        "path":
            request.url.path,
        "client":
            (
                request.client.host
                if request.client
                else None
            ),
        "user_agent":
            request.headers.get(
                "User-Agent"
            ),
    }


# ════════════════════════════════════════════════════════════════════
# Security Dependencies
# ════════════════════════════════════════════════════════════════════

async def validate_request_security(
    request: Request,
) -> bool:
    """
    Validate incoming request security.
    """

    content_length = (
        request.headers.get(
            "content-length"
        )
    )

    if (
        content_length
        and int(content_length)
        > 10_000_000
    ):

        raise HTTPException(
            status_code=413,
            detail=(
                "Payload too large"
            ),
        )

    return True


async def validate_ai_safe_input(
    payload: Dict,
) -> Dict:
    """
    AI-safe request sanitization.
    """

    sanitized_payload = (
        await security_manager
        .validate_request_payload(
            payload
        )
    )

    return sanitized_payload


# ════════════════════════════════════════════════════════════════════
# Database Dependencies
# ════════════════════════════════════════════════════════════════════

async def get_supabase_client():
    """
    Inject singleton Supabase client.
    """

    return supabase_client


async def get_pgvector_client():
    """
    Inject singleton pgvector client.
    """

    return pgvector_client


# ════════════════════════════════════════════════════════════════════
# AI Service Dependencies
# ════════════════════════════════════════════════════════════════════

async def get_ai_service():
    """
    Inject central AI service.
    """

    return ai_service


async def get_memory_service():
    """
    Inject memory engine.
    """

    return memory_service


async def get_context_service():
    """
    Inject context intelligence service.
    """

    return context_service


async def get_pattern_service():
    """
    Inject behavioral analytics service.
    """

    return pattern_service


async def get_nudge_service():
    """
    Inject proactive wellness service.
    """

    return nudge_service


async def get_voice_service():
    """
    Inject realtime voice service.
    """

    return voice_service


async def get_emergency_service():
    """
    Inject emergency response service.
    """

    return emergency_service


async def get_orchestrator():
    """
    Inject master AI orchestrator.
    """

    return orchestrator_agent


# ════════════════════════════════════════════════════════════════════
# WebSocket Authentication
# ════════════════════════════════════════════════════════════════════

async def authenticate_websocket(
    authorization:
    Annotated[
        Optional[str],
        Header(),
    ] = None,
) -> Dict:
    """
    WebSocket JWT authentication.
    """

    if not authorization:

        raise HTTPException(
            status_code=401,
            detail=(
                "Missing websocket authorization"
            ),
        )

    token = authorization.replace(
        "Bearer ",
        ""
    )

    try:

        payload = (
            await jwt_handler
            .verify_websocket_token(
                token
            )
        )

        return payload

    except Exception:

        raise HTTPException(
            status_code=401,
            detail=(
                "Invalid websocket token"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Dependency Health Check
# ════════════════════════════════════════════════════════════════════

async def dependency_health_check(
) -> Dict:
    """
    Validate dependency infrastructure.
    """

    try:

        jwt_health = (
            await jwt_handler
            .health_check()
        )

        logger_health = (
            await logger_manager
            .health_check()
        )

        security_health = (
            await security_manager
            .health_check()
        )

        return {
            "healthy": all(
                [
                    jwt_health.get(
                        "healthy"
                    ),
                    logger_health.get(
                        "healthy"
                    ),
                    security_health.get(
                        "healthy"
                    ),
                ]
            ),
            "services": {
                "jwt":
                    jwt_health,
                "logger":
                    logger_health,
                "security":
                    security_health,
            },
        }

    except Exception as e:

        logger.exception(
            f"""
            Dependency health check failed
            error={str(e)}
            """
        )

        return {
            "healthy": False,
        }


# ════════════════════════════════════════════════════════════════════
# Reusable Dependency Aliases
# ════════════════════════════════════════════════════════════════════

CurrentUser = Annotated[
    Dict,
    Depends(
        get_current_user
    ),
]

VerifiedUser = Annotated[
    Dict,
    Depends(
        get_verified_user
    ),
]

ActiveUser = Annotated[
    Dict,
    Depends(
        get_active_user
    ),
]