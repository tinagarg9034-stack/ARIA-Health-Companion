from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from loguru import logger
from pydantic import BaseModel, Field

from models.context_data import EmotionalContext
from models.risk import RiskSeverity


# ════════════════════════════════════════════════════════════════════
# Orchestration Types
# ════════════════════════════════════════════════════════════════════

class RequestType(str, Enum):
    CHAT = "chat"
    VOICE = "voice"
    IMAGE = "image"
    EMERGENCY = "emergency"
    MEMORY = "memory"
    HEALTH_ANALYSIS = "health_analysis"


class AgentPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ════════════════════════════════════════════════════════════════════
# Request Models
# ════════════════════════════════════════════════════════════════════

class OrchestratorRequest(BaseModel):
    user_id: UUID

    message: Optional[str] = None

    language: str = "en"

    voice_enabled: bool = False

    image_urls: List[str] = Field(
        default_factory=list
    )

    emotional_context: Optional[
        EmotionalContext
    ] = None

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )

    conversation_id: Optional[str] = None


class AgentExecutionResult(BaseModel):
    agent_name: str

    success: bool

    priority: AgentPriority

    response: Dict[str, Any] = Field(
        default_factory=dict
    )

    execution_time_ms: float = 0

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class OrchestratorResponse(BaseModel):
    success: bool

    response_id: str

    final_response: str

    detected_language: str

    emotional_tone: str

    emergency_detected: bool

    emergency_severity: Optional[str] = None

    memory_used: bool = False

    voice_response_enabled: bool = False

    image_analysis_used: bool = False

    agents_used: List[str] = Field(
        default_factory=list
    )

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )

    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Orchestrator State
# ════════════════════════════════════════════════════════════════════

@dataclass
class ConversationState:
    user_id: UUID

    conversation_id: str

    active_agents: List[str] = field(
        default_factory=list
    )

    emotional_context: Optional[
        EmotionalContext
    ] = None

    last_interaction_at: datetime = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )

    memory_context: Dict[str, Any] = field(
        default_factory=dict
    )


# ════════════════════════════════════════════════════════════════════
# Orchestrator Agent
# ════════════════════════════════════════════════════════════════════

class OrchestratorAgent:
    """
    Master orchestration agent for ARIA.

    Coordinates:
    - reasoning pipelines
    - memory retrieval
    - emergency escalation
    - multimodal AI workflows
    - contextual intelligence
    """

    def __init__(
        self,
        reasoning_agent,
        memory_agent,
        emergency_agent,
        voice_agent,
        vision_agent,
        
        ai_service,
        memory_service,
    ) -> None:

        self.reasoning_agent = reasoning_agent
        self.memory_agent = memory_agent
        self.emergency_agent = emergency_agent
        self.vision_agent = vision_agent
        self.voice_agent = voice_agent

        self.ai_service = ai_service
        self.memory_service = memory_service

        self.active_conversations: Dict[
            str,
            ConversationState,
        ] = {}

        logger.info(
            "OrchestratorAgent initialized"
        )

    # ════════════════════════════════════════════════════════════════
    # Main Entry Point
    # ════════════════════════════════════════════════════════════════

    async def process_request(
        self,
        request: OrchestratorRequest,
    ) -> OrchestratorResponse:
        """
        Main orchestration entry point.
        """

        start_time = datetime.now(
            timezone.utc
        )

        logger.info(
            f"""
            Starting orchestration pipeline
            user_id={request.user_id}
            language={request.language}
            """
        )

        conversation_state = (
            await self._get_or_create_state(
                request
            )
        )

        # Emergency detection first
        emergency_result = (
            await self._run_emergency_check(
                request
            )
        )

        if emergency_result:
            return emergency_result

        # Parallel orchestration
        orchestration_tasks = []

        

        orchestration_tasks.append(
            self._retrieve_memory(request)
        )

        if request.image_urls:
            orchestration_tasks.append(
                self._process_vision(request)
            )

        

        orchestration_tasks.append(
            self._process_reasoning(request)
        )

        results = await asyncio.gather(
            *orchestration_tasks,
            return_exceptions=False,
        )

        merged_response = (
            await self._merge_agent_responses(
                request=request,
                results=results,
            )
        )

        # Update memory
        await self._store_interaction_memory(
            request=request,
            response=merged_response,
        )

        execution_time = (
            datetime.now(timezone.utc)
            - start_time
        ).total_seconds()

        logger.info(
            f"""
            Orchestration completed
            execution_time={execution_time}s
            """
        )

        return merged_response

    # ════════════════════════════════════════════════════════════════
    # Context Processing
    # ════════════════════════════════════════════════════════════════

    

    # ════════════════════════════════════════════════════════════════
    # Memory Retrieval
    # ════════════════════════════════════════════════════════════════

    async def _retrieve_memory(
        self,
        request: OrchestratorRequest,
    ) -> AgentExecutionResult:

        memory_result = (
            await self.memory_agent
            .retrieve_relevant_memory(
                user_id=request.user_id,
                query=request.message,
            )
        )

        return AgentExecutionResult(
            agent_name="memory_agent",
            success=True,
            priority=AgentPriority.HIGH,
            response=memory_result,
        )

    # ════════════════════════════════════════════════════════════════
    # Vision Processing
    # ════════════════════════════════════════════════════════════════

    async def _process_vision(
        self,
        request: OrchestratorRequest,
    ) -> AgentExecutionResult:

        vision_result = (
            await self.vision_agent
            .analyze_images(
                image_urls=request.image_urls,
                user_context=request.message,
            )
        )

        return AgentExecutionResult(
            agent_name="vision_agent",
            success=True,
            priority=AgentPriority.MEDIUM,
            response=vision_result,
        )

    # ════════════════════════════════════════════════════════════════
    # Voice Processing
    # ════════════════════════════════════════════════════════════════


    # ════════════════════════════════════════════════════════════════
    # AI Reasoning
    # ════════════════════════════════════════════════════════════════

    async def _process_reasoning(
        self,
        request: OrchestratorRequest,
    ) -> AgentExecutionResult:

        reasoning_result = (
            await self.reasoning_agent
            .generate_response(
                user_id=request.user_id,
                message=request.message,
                language=request.language,
            )
        )

        return AgentExecutionResult(
            agent_name="reasoning_agent",
            success=True,
            priority=AgentPriority.CRITICAL,
            response=reasoning_result,
        )

    # ════════════════════════════════════════════════════════════════
    # Emergency Pipeline
    # ════════════════════════════════════════════════════════════════

    async def _run_emergency_check(
        self,
        request: OrchestratorRequest,
    ) -> Optional[OrchestratorResponse]:

        emergency_analysis = (
            await self.emergency_agent
            .analyze_risk(
                user_id=request.user_id,
                message=request.message,
            )
        )

        if (
            emergency_analysis.get(
                "emergency_detected"
            )
            is True
        ):

            logger.warning(
                "Emergency detected"
            )

            return OrchestratorResponse(
                success=True,
                response_id=(
                    f"emergency_"
                    f"{request.user_id}"
                ),
                final_response=(
                    emergency_analysis.get(
                        "response"
                    )
                ),
                detected_language=request.language,
                emotional_tone="urgent",
                emergency_detected=True,
                emergency_severity=(
                    RiskSeverity.CRITICAL.value
                ),
                agents_used=[
                    "emergency_agent"
                ],
                metadata=emergency_analysis,
            )

        return None

    # ════════════════════════════════════════════════════════════════
    # Response Merging
    # ════════════════════════════════════════════════════════════════

    async def _merge_agent_responses(
        self,
        request: OrchestratorRequest,
        results: List[
            AgentExecutionResult
        ],
    ) -> OrchestratorResponse:

        agents_used = []

        reasoning_response = ""

        memory_used = False

        image_analysis_used = False

        for result in results:

            agents_used.append(
                result.agent_name
            )

            if (
                result.agent_name
                == "reasoning_agent"
            ):
                reasoning_response = (
                    result.response.get(
                        "response",
                        "",
                    )
                )

            if (
                result.agent_name
                == "memory_agent"
            ):
                memory_used = True

            if (
                result.agent_name
                == "vision_agent"
            ):
                image_analysis_used = True

        return OrchestratorResponse(
            success=True,
            response_id=(
                f"resp_{request.user_id}"
            ),
            final_response=reasoning_response,
            detected_language=request.language,
            emotional_tone="empathetic",
            emergency_detected=False,
            memory_used=memory_used,
            voice_response_enabled=(
                request.voice_enabled
            ),
            image_analysis_used=(
                image_analysis_used
            ),
            agents_used=agents_used,
        )

    # ════════════════════════════════════════════════════════════════
    # Memory Persistence
    # ════════════════════════════════════════════════════════════════

    async def _store_interaction_memory(
        self,
        request: OrchestratorRequest,
        response: OrchestratorResponse,
    ) -> None:

        await self.memory_service.store_memory(
            user_id=request.user_id,
            content=request.message,
            memory_type="long_term",
            metadata={
                "response": (
                    response.final_response
                ),
                "language": request.language,
                "agents_used": (
                    response.agents_used
                ),
            },
        )

    # ════════════════════════════════════════════════════════════════
    # Conversation State
    # ════════════════════════════════════════════════════════════════

    async def _get_or_create_state(
        self,
        request: OrchestratorRequest,
    ) -> ConversationState:

        conversation_id = (
            request.conversation_id
            or f"conv_{request.user_id}"
        )

        if (
            conversation_id
            not in self.active_conversations
        ):

            self.active_conversations[
                conversation_id
            ] = ConversationState(
                user_id=request.user_id,
                conversation_id=(
                    conversation_id
                ),
            )

        return self.active_conversations[
            conversation_id
        ]