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
from services.memory_service import (
    memory_service,
)
from services.pattern_service import (
    pattern_service,
)
from services.nudge_service import (
    nudge_service,
)


# ════════════════════════════════════════════════════════════════════
# Router Configuration
# ════════════════════════════════════════════════════════════════════

router = APIRouter(
    prefix="/insights",
    tags=["Insights"],
)


# ════════════════════════════════════════════════════════════════════
# Response Models
# ════════════════════════════════════════════════════════════════════

class InsightsResponse(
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
    Secure JWT-authenticated
    user retrieval dependency.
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
# Health Insights Endpoint
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/health",
    response_model=InsightsResponse,
)
async def get_health_insights(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Personalized health intelligence.
    """

    try:

        insights = (
            await pattern_service
            .analyze_patterns(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                )
            )
        )

        return InsightsResponse(
            success=True,
            message=(
                "Health insights retrieved"
            ),
            data=insights,
        )

    except Exception as e:

        logger.exception(
            f"""
            Health insights failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to retrieve health insights"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Emotional Trends Endpoint
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/emotional",
    response_model=InsightsResponse,
)
async def get_emotional_insights(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Emotional wellness analytics.
    """

    try:

        memories = (
            await memory_service
            .get_recent_memories(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                ),
                limit=50,
            )
        )

        emotional_keywords = {
            "stress": 0,
            "anxiety": 0,
            "panic": 0,
            "calm": 0,
            "happy": 0,
            "sad": 0,
        }

        for memory in memories:

            content = str(
                memory.get(
                    "content",
                    "",
                )
            ).lower()

            for emotion in (
                emotional_keywords
            ):

                if emotion in content:

                    emotional_keywords[
                        emotion
                    ] += 1

        dominant_emotion = max(
            emotional_keywords,
            key=(
                emotional_keywords
                .get
            ),
        )

        return InsightsResponse(
            success=True,
            message=(
                "Emotional insights retrieved"
            ),
            data={
                "dominant_emotion":
                    dominant_emotion,
                "emotional_trends":
                    emotional_keywords,
                "memory_points":
                    len(memories),
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            Emotional insights failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to retrieve emotional insights"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Pattern Insights Endpoint
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/patterns",
    response_model=InsightsResponse,
)
async def get_behavioral_patterns(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Behavioral trend intelligence.
    """

    try:

        pattern_data = (
            await pattern_service
            .analyze_patterns(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                )
            )
        )

        return InsightsResponse(
            success=True,
            message=(
                "Behavioral patterns retrieved"
            ),
            data=pattern_data,
        )

    except Exception as e:

        logger.exception(
            f"""
            Pattern insights failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to retrieve behavioral patterns"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Wellness Summary Endpoint
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/wellness-summary",
    response_model=InsightsResponse,
)
async def get_wellness_summary(
    current_user=Depends(
        get_current_user
    ),
):
    """
    AI-generated wellness overview.
    """

    try:

        patterns = (
            await pattern_service
            .analyze_patterns(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                )
            )
        )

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

        summary = {
            "overall_status":
                "stable",
            "wellness_patterns":
                patterns.get(
                    "patterns",
                    []
                ),
            "recommendations":
                recommendations.get(
                    "daily_feed",
                    []
                ),
            "generated_at":
                datetime.now(
                    timezone.utc
                ).isoformat(),
        }

        return InsightsResponse(
            success=True,
            message=(
                "Wellness summary retrieved"
            ),
            data=summary,
        )

    except Exception as e:

        logger.exception(
            f"""
            Wellness summary failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to generate wellness summary"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# AI Recommendations Endpoint
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/recommendations",
    response_model=InsightsResponse,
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
    Personalized AI wellness recommendations.
    """

    try:

        recommendation_feed = (
            await nudge_service
            .generate_daily_wellness_feed(
                user_id=UUID(
                    current_user[
                        "id"
                    ]
                )
            )
        )

        recommendations = (
            recommendation_feed.get(
                "daily_feed",
                []
            )[:limit]
        )

        return InsightsResponse(
            success=True,
            message=(
                "AI recommendations retrieved"
            ),
            data={
                "recommendations":
                    recommendations,
                "count":
                    len(
                        recommendations
                    ),
            },
        )

    except Exception as e:

        logger.exception(
            f"""
            AI recommendations failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to retrieve AI recommendations"
            ),
        )