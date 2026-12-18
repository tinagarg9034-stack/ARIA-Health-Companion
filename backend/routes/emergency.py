from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)
from loguru import logger
from pydantic import (
    BaseModel,
    Field,
)

from auth.auth_service import (
    auth_service,
)
from services.emergency_service import (
    emergency_service,
)


# ════════════════════════════════════════════════════════════════════
# Router Configuration
# ════════════════════════════════════════════════════════════════════

router = APIRouter(
    prefix="/emergency",
    tags=["Emergency"],
)


# ════════════════════════════════════════════════════════════════════
# Request / Response Models
# ════════════════════════════════════════════════════════════════════

class EmergencyAnalyzeRequest(
    BaseModel
):
    message: str = Field(
        min_length=2,
        max_length=5000,
    )

    language: str = "en"

    session_id: Optional[
        str
    ] = None

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class EmergencyEscalationRequest(
    BaseModel
):
    severity: str

    category: str

    notes: Optional[
        str
    ] = None


class EmergencyResolveRequest(
    BaseModel
):
    session_id: str

    resolution_notes: Optional[
        str
    ] = None


class EmergencyAPIResponse(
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
# JWT Authentication Dependency
# ════════════════════════════════════════════════════════════════════

async def get_current_user(
    request: Request,
):
    """
    Secure JWT authentication dependency.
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
# Emergency Analysis Endpoint
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/analyze",
    response_model=EmergencyAPIResponse,
)
async def analyze_emergency(
    request_data:
    EmergencyAnalyzeRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Realtime emergency risk analysis.
    """

    try:

        analysis = (
            await emergency_service
            .assess_emergency(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                ),
                message=(
                    request_data
                    .message
                ),
            )
        )

        return EmergencyAPIResponse(
            success=True,
            message=(
                "Emergency analysis completed"
            ),
            data=analysis,
        )

    except Exception as e:

        logger.exception(
            f"""
            Emergency analysis failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Emergency analysis failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Emergency Escalation Endpoint
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/escalate",
    response_model=EmergencyAPIResponse,
)
async def escalate_emergency(
    request_data:
    EmergencyEscalationRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Trigger crisis escalation workflows.
    """

    try:

        escalation_actions = (
            await emergency_service
            .generate_escalation_actions(
                severity=(
                    request_data
                    .severity
                )
            )
        )

        escalation_payload = {
            "severity":
                request_data
                .severity,
            "category":
                request_data
                .category,
            "actions":
                escalation_actions,
            "escalated":
                True,
            "generated_at":
                datetime.now(
                    timezone.utc
                ).isoformat(),
        }

        logger.warning(
            f"""
            Emergency escalation triggered
            severity={request_data.severity}
            """
        )

        return EmergencyAPIResponse(
            success=True,
            message=(
                "Emergency escalation activated"
            ),
            data=escalation_payload,
        )

    except Exception as e:

        logger.exception(
            f"""
            Emergency escalation failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Emergency escalation failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Emergency Status Endpoint
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/status",
    response_model=EmergencyAPIResponse,
)
async def get_emergency_status(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Retrieve realtime emergency system status.
    """

    try:

        monitoring_status = (
            await emergency_service
            .monitor_active_sessions()
        )

        health_status = (
            await emergency_service
            .health_check()
        )

        return EmergencyAPIResponse(
            success=True,
            message=(
                "Emergency status retrieved"
            ),
            data={
                "monitoring":
                    monitoring_status,
                "health":
                    health_status,
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Emergency status failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Emergency status unavailable"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Emergency History Endpoint
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/history",
    response_model=EmergencyAPIResponse,
)
async def get_emergency_history(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Retrieve user emergency event history.
    """

    try:

        history_payload = {
            "user_id":
                current_user[
                    "id"
                ],
            "events": [],
            "history_ready":
                True,
            "generated_at":
                datetime.now(
                    timezone.utc
                ).isoformat(),
        }

        return EmergencyAPIResponse(
            success=True,
            message=(
                "Emergency history retrieved"
            ),
            data=history_payload,
        )

    except Exception as e:

        logger.exception(
            f"""
            Emergency history retrieval failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Emergency history retrieval failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Resolve Emergency Endpoint
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/resolve",
    response_model=EmergencyAPIResponse,
)
async def resolve_emergency(
    request_data:
    EmergencyResolveRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Resolve active emergency workflow.
    """

    try:

        session_removed = False

        if (
            request_data
            .session_id
            in emergency_service
            .active_crisis_sessions
        ):

            del emergency_service \
                .active_crisis_sessions[
                    request_data
                    .session_id
                ]

            session_removed = True

        resolution_payload = {
            "session_id":
                request_data
                .session_id,
            "resolved":
                session_removed,
            "resolved_at":
                datetime.now(
                    timezone.utc
                ).isoformat(),
            "notes":
                request_data
                .resolution_notes,
        }

        logger.warning(
            f"""
            Emergency resolved
            session_id={request_data.session_id}
            """
        )

        return EmergencyAPIResponse(
            success=True,
            message=(
                "Emergency session resolved"
            ),
            data=resolution_payload,
        )

    except Exception as e:

        logger.exception(
            f"""
            Emergency resolution failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Emergency resolution failed"
            ),
        )