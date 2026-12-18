from __future__ import annotations

import asyncio
import html
import time
from typing import Any, AsyncGenerator, Dict, List, Optional

from groq import AsyncGroq
from groq.types.chat import ChatCompletionMessageParam
from loguru import logger
from pydantic import BaseModel, Field

from config import settings


# ════════════════════════════════════════════════════════════════════
# AI Request Models
# ════════════════════════════════════════════════════════════════════

class AIMessage(BaseModel):
    role: str
    content: str


class AICompletionRequest(BaseModel):
    user_message: str

    system_prompt: Optional[str] = None

    conversation_history: List[
        AIMessage
    ] = Field(default_factory=list)

    memory_context: List[str] = Field(
        default_factory=list
    )

    emotional_context: Optional[str] = None

    language: str = "en"

    model: Optional[str] = None

    temperature: Optional[float] = None

    max_tokens: Optional[int] = None

    stream: bool = False

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class AICompletionResponse(BaseModel):
    success: bool

    response: str

    model_used: str

    latency_ms: float

    prompt_tokens: int = 0

    completion_tokens: int = 0

    total_tokens: int = 0

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


# ════════════════════════════════════════════════════════════════════
# AI Service
# ════════════════════════════════════════════════════════════════════

class AIService:
    """
    Central AI execution engine for ARIA.

    Responsibilities:
    - Groq communication
    - AI completions
    - streaming responses
    - prompt orchestration
    - retry handling
    - token optimization
    - memory-aware prompting
    """

    def __init__(self) -> None:

        self.client = AsyncGroq(
            api_key=settings.GROQ_API_KEY
        )

        self.default_model = (
            settings.GROQ_MODEL
        )

        self.max_retries = 3

        self.request_timeout = 45

        logger.info(
            "AIService initialized"
        )

    # ════════════════════════════════════════════════════════════════
    # Public Completion API
    # ════════════════════════════════════════════════════════════════

    async def generate_completion(
        self,
        request: AICompletionRequest,
    ) -> AICompletionResponse:
        """
        Generate non-streaming AI response.
        """

        start_time = time.perf_counter()

        messages = self._build_messages(
            request
        )

        model = (
            request.model
            or self.default_model
        )

        logger.info(
            f"""
            Generating AI completion
            model={model}
            stream={request.stream}
            """
        )

        response = await self._execute_with_retry(
            messages=messages,
            model=model,
            temperature=(
                request.temperature
                or settings.GROQ_TEMPERATURE
            ),
            max_tokens=(
                request.max_tokens
                or settings.GROQ_MAX_TOKENS
            ),
        )

        latency = (
            time.perf_counter()
            - start_time
        ) * 1000

        sanitized_response = (
            self._sanitize_output(
                response.choices[0]
                .message.content
            )
        )

        usage = (
            response.usage
            if response.usage
            else None
        )

        return AICompletionResponse(
            success=True,
            response=sanitized_response,
            model_used=model,
            latency_ms=latency,
            prompt_tokens=(
                usage.prompt_tokens
                if usage else 0
            ),
            completion_tokens=(
                usage.completion_tokens
                if usage else 0
            ),
            total_tokens=(
                usage.total_tokens
                if usage else 0
            ),
        )

    # ════════════════════════════════════════════════════════════════
    # Streaming API
    # ════════════════════════════════════════════════════════════════

    async def stream_completion(
        self,
        request: AICompletionRequest,
    ) -> AsyncGenerator[str, None]:
        """
        Stream AI responses token-by-token.
        """

        messages = self._build_messages(
            request
        )

        model = (
            request.model
            or self.default_model
        )

        logger.info(
            f"""
            Starting streaming completion
            model={model}
            """
        )

        stream = (
            await self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=(
                    request.temperature
                    or settings.GROQ_TEMPERATURE
                ),
                max_tokens=(
                    request.max_tokens
                    or settings.GROQ_MAX_TOKENS
                ),
                stream=True,
            )
        )

        async for chunk in stream:

            if (
                chunk.choices
                and chunk.choices[0]
                .delta.content
            ):

                token = (
                    chunk.choices[0]
                    .delta.content
                )

                yield self._sanitize_output(
                    token
                )

    # ════════════════════════════════════════════════════════════════
    # Retry Execution
    # ════════════════════════════════════════════════════════════════

    async def _execute_with_retry(
        self,
        messages: List[
            ChatCompletionMessageParam
        ],
        model: str,
        temperature: float,
        max_tokens: int,
    ):

        last_exception = None

        for attempt in range(
            self.max_retries
        ):

            try:

                response = await asyncio.wait_for(
                    self.client.chat.completions.create(
                        model=model,
                        messages=messages,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        stream=False,
                    ),
                    timeout=self.request_timeout,
                )

                return response

            except asyncio.TimeoutError as e:

                last_exception = e

                logger.warning(
                    f"""
                    AI request timeout
                    attempt={attempt + 1}
                    """
                )

            except Exception as e:

                last_exception = e

                logger.error(
                    f"""
                    AI request failed
                    attempt={attempt + 1}
                    error={str(e)}
                    """
                )

            await asyncio.sleep(
                2 ** attempt
            )

        logger.exception(
            "AI request permanently failed"
        )

        raise RuntimeError(
            "AI service temporarily unavailable"
        ) from last_exception

    # ════════════════════════════════════════════════════════════════
    # Prompt Builder
    # ════════════════════════════════════════════════════════════════

    def _build_messages(
        self,
        request: AICompletionRequest,
    ) -> List[
        ChatCompletionMessageParam
    ]:

        messages: List[
            ChatCompletionMessageParam
        ] = []

        system_prompt = (
            self._build_system_prompt(
                request
            )
        )

        messages.append(
            {
                "role": "system",
                "content": system_prompt,
            }
        )

        for memory in request.memory_context:

            messages.append(
                {
                    "role": "system",
                    "content": (
                        f"Relevant memory: "
                        f"{memory}"
                    ),
                }
            )

        for history_message in (
            request.conversation_history
        ):

            messages.append(
                {
                    "role": (
                        history_message.role
                    ),
                    "content": (
                        history_message.content
                    ),
                }
            )

        messages.append(
            {
                "role": "user",
                "content": (
                    request.user_message
                ),
            }
        )

        return messages

    # ════════════════════════════════════════════════════════════════
    # System Prompt Builder
    # ════════════════════════════════════════════════════════════════

    def _build_system_prompt(
        self,
        request: AICompletionRequest,
    ) -> str:
        """
        Build dynamic production system prompt.
        """

        base_prompt = f"""
You are ARIA, an advanced Voice-First AI Health Companion.

Your behavior:
- empathetic
- intelligent
- emotionally aware
- multilingual
- context-aware
- safety-conscious

Current language:
{request.language}

Emotional context:
{request.emotional_context or 'neutral'}

Rules:
- Never provide unsafe medical advice.
- Encourage professional help when needed.
- Be calm and supportive.
- Prioritize emergencies immediately.
- Maintain conversational continuity.
- Respect user emotional state.
"""

        if request.system_prompt:

            base_prompt += (
                f"\n\n"
                f"Additional Instructions:\n"
                f"{request.system_prompt}"
            )

        return base_prompt.strip()

    # ════════════════════════════════════════════════════════════════
    # Output Sanitization
    # ════════════════════════════════════════════════════════════════

    def _sanitize_output(
        self,
        text: Optional[str],
    ) -> str:
        """
        Sanitize model outputs safely.
        """

        if not text:
            return ""

        text = html.unescape(text)

        text = text.strip()

        return text

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(self) -> bool:
        """
        Validate AI service readiness.
        """

        try:

            response = (
                await self.client.chat.completions.create(
                    model=self.default_model,
                    messages=[
                        {
                            "role": "user",
                            "content": "ping",
                        }
                    ],
                    max_tokens=5,
                )
            )

            return (
                response is not None
            )

        except Exception as e:

            logger.error(
                f"""
                AI health check failed
                error={str(e)}
                """
            )

            return False


# ════════════════════════════════════════════════════════════════════
# Global Service Instance
# ════════════════════════════════════════════════════════════════════

ai_service = AIService()