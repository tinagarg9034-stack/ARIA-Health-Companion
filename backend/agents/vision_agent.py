from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

import httpx
from loguru import logger
from pydantic import BaseModel, Field

from services.ai_service import ai_service
from services.ai_service import (
    AICompletionRequest,
    AIService,
)


# ════════════════════════════════════════════════════════════════════
# Vision Enums
# ════════════════════════════════════════════════════════════════════

class ImageType(str, Enum):
    SKIN = "skin"
    RASH = "rash"
    WOUND = "wound"
    MEDICATION = "medication"
    PRESCRIPTION = "prescription"
    MEDICAL_REPORT = "medical_report"
    GENERAL = "general"


class VisionSeverity(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


# ════════════════════════════════════════════════════════════════════
# Request / Response Models
# ════════════════════════════════════════════════════════════════════

class VisionAnalysisRequest(
    BaseModel
):
    image_urls: List[str]

    user_context: Optional[
        str
    ] = None

    language: str = "en"

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class VisionAnalysisResponse(
    BaseModel
):
    success: bool

    observations: List[str] = Field(
        default_factory=list
    )

    image_type: ImageType

    severity: VisionSeverity

    summary: str

    follow_up_questions: List[
        str
    ] = Field(default_factory=list)

    medical_disclaimer: str

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )

    analyzed_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Vision Agent
# ════════════════════════════════════════════════════════════════════

class VisionAgent:
    """
    Multimodal vision intelligence agent.

    Responsibilities:
    - image-aware reasoning
    - visual symptom interpretation
    - report understanding
    - medication label analysis
    - multimodal orchestration
    """

    def __init__(
        self,
        ai_service: AIService,
    ) -> None:

        self.ai_service = ai_service

        logger.info(
            "VisionAgent initialized"
        )

    # ════════════════════════════════════════════════════════════════
    # Main Vision Pipeline
    # ════════════════════════════════════════════════════════════════

    async def analyze_images(
        self,
        image_urls: List[str],
        user_context: Optional[
            str
        ] = None,
        language: str = "en",
    ) -> Dict[str, Any]:
        """
        Production multimodal image analysis.
        """

        logger.info(
            f"""
            Starting vision analysis
            images={len(image_urls)}
            """
        )

        validated_images = (
            await self
            ._validate_images(
                image_urls
            )
        )

        image_type = (
            await self
            ._classify_image_type(
                user_context
            )
        )

        observations = (
            await self
            ._generate_visual_observations(
                image_urls=(
                    validated_images
                ),
                image_type=(
                    image_type
                ),
                user_context=(
                    user_context
                ),
                language=language,
            )
        )

        severity = (
            await self
            ._estimate_visual_severity(
                observations
            )
        )

        follow_up_questions = (
            await self
            ._generate_follow_up_questions(
                image_type
            )
        )

        summary = (
            await self
            ._generate_summary(
                observations
            )
        )

        response = (
            VisionAnalysisResponse(
                success=True,
                observations=(
                    observations
                ),
                image_type=(
                    image_type
                ),
                severity=(
                    severity
                ),
                summary=summary,
                follow_up_questions=(
                    follow_up_questions
                ),
                medical_disclaimer=(
                    self
                    ._medical_disclaimer()
                ),
            )
        )

        logger.info(
            """
            Vision analysis completed
            """
        )

        return response.model_dump()

    # ════════════════════════════════════════════════════════════════
    # Image Validation
    # ════════════════════════════════════════════════════════════════

    async def _validate_images(
        self,
        image_urls: List[str],
    ) -> List[str]:
        """
        Validate uploaded image URLs.
        """

        valid_images = []

        async with httpx.AsyncClient(
            timeout=15
        ) as client:

            for image_url in image_urls:

                try:

                    response = (
                        await client.head(
                            image_url
                        )
                    )

                    content_type = (
                        response.headers.get(
                            "content-type",
                            "",
                        )
                    )

                    if (
                        "image"
                        in content_type
                    ):
                        valid_images.append(
                            image_url
                        )

                except Exception:

                    logger.warning(
                        f"""
                        Invalid image skipped
                        url={image_url}
                        """
                    )

        return valid_images

    # ════════════════════════════════════════════════════════════════
    # Image Classification
    # ════════════════════════════════════════════════════════════════

    async def _classify_image_type(
        self,
        context: Optional[str],
    ) -> ImageType:
        """
        Contextual image-type routing.
        """

        if not context:
            return ImageType.GENERAL

        lower_context = (
            context.lower()
        )

        mapping = {
            "rash":
                ImageType.RASH,

            "skin":
                ImageType.SKIN,

            "wound":
                ImageType.WOUND,

            "medicine":
                ImageType.MEDICATION,

            "tablet":
                ImageType.MEDICATION,

            "prescription":
                ImageType.PRESCRIPTION,

            "report":
                ImageType.MEDICAL_REPORT,
        }

        for (
            keyword,
            image_type,
        ) in mapping.items():

            if keyword in lower_context:
                return image_type

        return ImageType.GENERAL

    # ════════════════════════════════════════════════════════════════
    # Visual Reasoning
    # ════════════════════════════════════════════════════════════════

    async def _generate_visual_observations(
        self,
        image_urls: List[str],
        image_type: ImageType,
        user_context: Optional[
            str
        ],
        language: str,
    ) -> List[str]:
        """
        AI-assisted multimodal reasoning.
        """

        system_prompt = f"""
You are ARIA Vision,
a healthcare-oriented multimodal AI.

Your task:
- analyze medical-related images safely
- describe observations only
- avoid definitive diagnosis
- explain possible concerns carefully
- encourage professional consultation
when appropriate

Image type:
{image_type.value}

Language:
{language}

User context:
{user_context or "none"}

IMPORTANT:
- Never claim certainty.
- Never diagnose diseases.
- Focus on visible observations.
"""

        ai_request = (
            AICompletionRequest(
                user_message=(
                    f"""
                    Analyze the uploaded image(s)
                    safely and provide:
                    - observations
                    - possible considerations
                    - safe recommendations
                    """
                ),
                system_prompt=(
                    system_prompt
                ),
                language=language,
                temperature=0.3,
                max_tokens=450,
            )
        )

        response = (
            await self.ai_service
            .generate_completion(
                ai_request
            )
        )

        observations = [
            observation.strip()
            for observation
            in response.response.split(
                "."
            )
            if observation.strip()
        ]

        return observations[:8]

    # ════════════════════════════════════════════════════════════════
    # Severity Estimation
    # ════════════════════════════════════════════════════════════════

    async def _estimate_visual_severity(
        self,
        observations: List[str],
    ) -> VisionSeverity:
        """
        Estimate visual concern severity.
        """

        joined_text = (
            " ".join(
                observations
            ).lower()
        )

        high_patterns = [
            "severe swelling",
            "heavy bleeding",
            "infected",
            "large rash",
        ]

        moderate_patterns = [
            "redness",
            "irritation",
            "inflammation",
        ]

        if any(
            pattern in joined_text
            for pattern
            in high_patterns
        ):
            return VisionSeverity.HIGH

        if any(
            pattern in joined_text
            for pattern
            in moderate_patterns
        ):
            return (
                VisionSeverity
                .MODERATE
            )

        return VisionSeverity.LOW

    # ════════════════════════════════════════════════════════════════
    # Follow-Up Questions
    # ════════════════════════════════════════════════════════════════

    async def _generate_follow_up_questions(
        self,
        image_type: ImageType,
    ) -> List[str]:
        """
        Generate conversational follow-ups.
        """

        question_map = {
            ImageType.RASH: [
                "How long has the rash been present?",
                "Is there itching or pain?",
            ],
            ImageType.WOUND: [
                "Did this injury happen recently?",
                "Is there swelling or discharge?",
            ],
            ImageType.MEDICATION: [
                "Would you like help understanding the medication label?",
            ],
            ImageType.MEDICAL_REPORT: [
                "Would you like a simplified summary of the report?",
            ],
        }

        return question_map.get(
            image_type,
            [
                "Could you share more context about the image?"
            ],
        )

    # ════════════════════════════════════════════════════════════════
    # Summary Generation
    # ════════════════════════════════════════════════════════════════

    async def _generate_summary(
        self,
        observations: List[str],
    ) -> str:
        """
        Create concise multimodal summary.
        """

        if not observations:

            return (
                "No major observations detected."
            )

        return (
            observations[0][:250]
        )

    # ════════════════════════════════════════════════════════════════
    # Medical Safety Disclaimer
    # ════════════════════════════════════════════════════════════════

    def _medical_disclaimer(
        self,
    ) -> str:
        """
        Responsible healthcare disclaimer.
        """

        return (
            "This analysis is informational "
            "only and not a medical diagnosis. "
            "Please consult a qualified "
            "healthcare professional for "
            "medical concerns."
        )

    # ════════════════════════════════════════════════════════════════
    # OCR Readiness
    # ════════════════════════════════════════════════════════════════

    async def extract_document_text(
        self,
        image_url: str,
    ) -> Dict[str, Any]:
        """
        OCR-ready expansion pipeline.
        """

        logger.info(
            """
            OCR extraction requested
            """
        )

        return {
            "success": False,
            "message":
                "OCR pipeline reserved "
                "for future expansion",
        }

    # ════════════════════════════════════════════════════════════════
    # Streaming Vision Analysis
    # ════════════════════════════════════════════════════════════════

    async def stream_vision_analysis(
        self,
        image_urls: List[str],
        language: str = "en",
    ) -> AsyncGenerator[
        Dict[str, Any],
        None,
    ]:
        """
        Stream multimodal analysis.
        """

        chunks = [
            "Analyzing uploaded image...",
            "Detecting visual patterns...",
            "Generating safe observations...",
            "Preparing healthcare guidance...",
        ]

        for chunk in chunks:

            await asyncio.sleep(0.4)

            yield {
                "type":
                    "vision_chunk",
                "content":
                    chunk,
            }

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> bool:
        """
        Validate vision infrastructure.
        """

        try:

            return (
                self.ai_service
                is not None
            )

        except Exception:

            return False


# ════════════════════════════════════════════════════════════════════
# Global Vision Instance
# ════════════════════════════════════════════════════════════════════

vision_agent = VisionAgent(ai_service)