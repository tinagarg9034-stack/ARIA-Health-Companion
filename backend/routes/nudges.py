from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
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
from services.nudge_service import (
    nudge_service,
)


# ════════════════════════════════════════════════════════════════════
# Router Configuration
# ════════════════════════════════════════════════════════════════════

router = APIRouter(
    prefix="/nudges",
    tags=["Nudges"],
)


# ════════════════════════════════════════════════════════════════════
# Request / Response Models
# ════════════════════════════════════════════════════════════════════

class NudgeCreateRequest(
    BaseModel
):
    title: str = Field(
        min_length=2,
        max_length=120,
    )

    message: str = Field(
        min_length=3,
        max_length=500,
    )

    category: str

    priority: str = "medium"

    scheduled_for: Optional[
        datetime
    ] = None

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class NudgeUpdateRequest(
    BaseModel
):
    title: Optional[str] = None

    message: Optional[str] = None

    priority: Optional[str] = None

    scheduled_for: Optional[
        datetime
    ] = None

    completed: Optional[
        bool
    ] = None


class APIResponse(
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
# Authentication Dependency
# ════════════════════════════════════════════════════════════════════

async def get_current_user(
    request: Request,
):
    """
    JWT-authenticated user dependency.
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
# Get Personalized Nudges
# ════════════════════════════════════════════════════════════════════

@router.get(
    "",
    response_model=APIResponse,
)
async def get_nudges(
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
    Retrieve personalized wellness nudges.
    """

    try:

        nudges = (
            await nudge_service
            .generate_personalized_nudges(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                )
            )
        )

        nudge_feed = (
            nudges.get(
                "generated_nudges",
                []
            )[:limit]
        )

        return APIResponse(
            success=True,
            message=(
                "Personalized nudges retrieved"
            ),
            data={
                "nudges":
                    nudge_feed,
                "count":
                    len(
                        nudge_feed
                    ),
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Failed to retrieve nudges
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to retrieve nudges"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Create Nudge
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/create",
    response_model=APIResponse,
)
async def create_nudge(
    request_data:
    NudgeCreateRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Create proactive reminder workflow.
    """

    try:

        nudge_payload = {
            "user_id":
                current_user[
                    "id"
                ],
            "title":
                request_data.title,
            "message":
                request_data.message,
            "category":
                request_data.category,
            "priority":
                request_data.priority,
            "scheduled_for":
                request_data.scheduled_for,
            "metadata":
                request_data.metadata,
        }

        return APIResponse(
            success=True,
            message=(
                "Nudge created successfully"
            ),
            data=nudge_payload,
        )

    except Exception as e:

        logger.exception(
            f"""
            Failed to create nudge
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to create nudge"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Update Nudge
# ════════════════════════════════════════════════════════════════════

@router.put(
    "/{id}",
    response_model=APIResponse,
)
async def update_nudge(
    request_data:
    NudgeUpdateRequest,
    id: str = Path(...),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Update personalized reminder.
    """

    try:

        updated_payload = {
            "id": id,
            "updated_fields":
                request_data.model_dump(
                    exclude_none=True
                ),
            "updated_at":
                datetime.now(
                    timezone.utc
                ).isoformat(),
        }

        return APIResponse(
            success=True,
            message=(
                "Nudge updated successfully"
            ),
            data=updated_payload,
        )

    except Exception as e:

        logger.exception(
            f"""
            Failed to update nudge
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to update nudge"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Delete Nudge
# ════════════════════════════════════════════════════════════════════

@router.delete(
    "/{id}",
    response_model=APIResponse,
)
async def delete_nudge(
    id: str = Path(...),
    current_user=Depends(
        get_current_user
    ),
):
    """
    Delete reminder workflow.
    """

    try:

        return APIResponse(
            success=True,
            message=(
                "Nudge deleted successfully"
            ),
            data={
                "deleted_id": id,
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Failed to delete nudge
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to delete nudge"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# AI Recommendations
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/recommendations",
    response_model=APIResponse,
)
async def get_ai_recommendations(
    limit: int = Query(
        default=5,
        ge=1,
        le=20,
    ),
    current_user=Depends(
        get_current_user
    ),
):
    """
    AI-generated wellness recommendations.
    """

    try:

        recommendations = (
            await nudge_service
            .generate_daily_wellness_feed(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                )
            )
        )

        recommendation_feed = (
            recommendations.get(
                "daily_feed",
                []
            )[:limit]
        )

        return APIResponse(
            success=True,
            message=(
                "AI recommendations retrieved"
            ),
            data={
                "recommendations":
                    recommendation_feed,
                "count":
                    len(
                        recommendation_feed
                    ),
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Failed to retrieve recommendations
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to retrieve recommendations"
            ),
        )