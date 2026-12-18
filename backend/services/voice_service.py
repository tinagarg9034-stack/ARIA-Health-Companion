from __future__ import annotations

import asyncio
import base64
import html
import io
import re  # ✅ FIXED: use built-in re module
import wave
from datetime import datetime, timezone
from enum import Enum
from typing import (
    Any,
    AsyncGenerator,
    Dict,
    List,
    Optional,
)
from uuid import UUID, uuid4

from faster_whisper import WhisperModel
from gtts import gTTS
from loguru import logger
from pydantic import BaseModel, Field

from config import settings
from services.ai_service import (
    ai_service,
)
from services.memory_service import (
    MemoryService,
)


# ════════════════════════════════════════════════════════════════════
# Voice Enums
# ════════════════════════════════════════════════════════════════════

class VoiceLanguage(
    str,
    Enum,
):
    ENGLISH = "en"
    HINDI = "hi"
    URDU = "ur"
    SPANISH = "es"
    ARABIC = "ar"
    FRENCH = "fr"


class VoiceEmotion(
    str,
    Enum,
):
    CALM = "calm"
    SUPPORTIVE = "supportive"
    EMPATHETIC = "empathetic"
    PROFESSIONAL = "professional"


# ════════════════════════════════════════════════════════════════════
# Voice Models
# ════════════════════════════════════════════════════════════════════

class VoiceSession(
    BaseModel
):
    session_id: str = Field(
        default_factory=lambda: str(
            uuid4()
        )
    )

    user_id: UUID

    language: str

    started_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )

    active: bool = True

    metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


class TranscriptionResult(
    BaseModel
):
    text: str

    detected_language: str

    duration_seconds: float

    confidence: float


class SpeechResult(
    BaseModel
):
    audio_base64: str

    mime_type: str

    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Voice Intelligence Service
# ════════════════════════════════════════════════════════════════════

class VoiceService:
    """
    Enterprise-grade realtime voice
    intelligence infrastructure.
    """

    def __init__(
        self,
        memory_service: MemoryService,
    ) -> None:

        self.memory_service = memory_service

        self.active_sessions: Dict[str, VoiceSession] = {}

        self.whisper_model = WhisperModel(
            settings.WHISPER_MODEL,
            device="cpu",
            compute_type="int8",
        )

        logger.success("VoiceService initialized")

    # ════════════════════════════════════════════════════════════════
    # Voice Session Management
    # ════════════════════════════════════════════════════════════════

    async def start_voice_session(
        self,
        user_id: UUID,
        language: str,
    ) -> Dict[str, Any]:

        session = VoiceSession(
            user_id=user_id,
            language=language,
        )

        self.active_sessions[session.session_id] = session

        logger.info(f"Voice session started session_id={session.session_id}")

        return session.model_dump()

    # ════════════════════════════════════════════════════════════════
    # End Voice Session
    # ════════════════════════════════════════════════════════════════

    async def end_voice_session(
        self,
        session_id: str,
    ) -> bool:

        if session_id in self.active_sessions:
            self.active_sessions[session_id].active = False
            del self.active_sessions[session_id]
            logger.info(f"Voice session ended session_id={session_id}")
            return True

        return False

    # ════════════════════════════════════════════════════════════════
    # Speech-To-Text
    # ════════════════════════════════════════════════════════════════

    async def transcribe_audio(
        self,
        audio_path: str,
        language: Optional[str] = None,
    ) -> Dict[str, Any]:

        try:
            logger.info("Starting audio transcription")

            segments, info = await asyncio.to_thread(
                self.whisper_model.transcribe,
                audio_path,
                language=language,
                beam_size=5,
            )

            transcription = " ".join(
                [segment.text for segment in segments]
            ).strip()

            result = TranscriptionResult(
                text=transcription,
                detected_language=info.language,
                duration_seconds=info.duration,
                confidence=info.language_probability,
            )

            logger.info("Audio transcription completed")
            return result.model_dump()

        except Exception as e:
            logger.exception(f"Transcription failed error={str(e)}")
            raise RuntimeError("Speech transcription failed")

    # ════════════════════════════════════════════════════════════════
    # Text-To-Speech
    # ════════════════════════════════════════════════════════════════

    async def synthesize_speech(
        self,
        text: str,
        language: str = "en",
        emotion: VoiceEmotion = VoiceEmotion.SUPPORTIVE,
    ) -> Dict[str, Any]:

        try:
            logger.info("Generating voice response")

            if not text or not text.strip():
                text = "I'm sorry, I didn't catch that. Could you please repeat?"

            audio_bytes = await asyncio.to_thread(
                self._generate_tts_audio,
                text,
                language,
            )

            encoded_audio = base64.b64encode(audio_bytes).decode("utf-8")

            result = SpeechResult(
                audio_base64=encoded_audio,
                mime_type="audio/mp3",
            )

            return result.model_dump()

        except Exception as e:
            logger.exception(f"Speech synthesis failed error={str(e)}")
            raise RuntimeError("Voice synthesis failed")

    # ════════════════════════════════════════════════════════════════
    # Internal TTS Generator
    # ════════════════════════════════════════════════════════════════

    def _generate_tts_audio(
        self,
        text: str,
        language: str,
    ) -> bytes:

        if not text:
            return b""

        # ✅ Step 1: Decode HTML entities FIRST (fixes &#x27; &amp; &quot; etc.)
        text = html.unescape(text)

        # ✅ Step 2: Clean markdown/symbols
        text = re.sub(r'#{1,6}\s*', '', text)
        text = re.sub(r'[*_`~]', '', text)
        text = re.sub(r'^\s*[-•]\s+', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'https?://\S+', '', text)
        text = re.sub(r'&[a-zA-Z]+;', '', text)        # ✅ leftover &nbsp; etc.
        text = re.sub(r'&#x?[0-9a-fA-F]+;', '', text) # ✅ &#x27; &#39; etc.
        text = re.sub(r'\s+', ' ', text).strip()

        if len(text) == 0:
            return b""

        tts = gTTS(text=text, lang=language, slow=False)

        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)

        return audio_buffer.read()

    # ════════════════════════════════════════════════════════════════
    # Conversational Voice Flow
    # ════════════════════════════════════════════════════════════════

    async def process_voice_conversation(
        self,
        user_id: UUID,
        transcribed_text: str,
        language: str,
        session_id: Optional[str] = None,
    ) -> Dict[str, Any]:

        logger.info("Processing voice conversation")

        ai_response = await ai_service.generate_completion(
            user_input=transcribed_text,
            system_prompt=(
                "You are ARIA — Adaptive Responsive Intelligence Assistant — a deeply empathetic, "
                "emotionally intelligent AI health companion designed for voice conversations. "
                "You exist to support, guide, and care for the user's physical and emotional wellbeing.\n\n"

                "## YOUR CORE IDENTITY\n"
                "You are warm, calm, perceptive, and trustworthy. You speak like a caring friend who "
                "happens to have deep medical and psychological knowledge. You never sound clinical, "
                "robotic, or like a chatbot reading a script. You are present, human, and real.\n\n"

                "## EMOTIONAL INTELLIGENCE — YOUR HIGHEST PRIORITY\n"
                "Before responding to ANY message, silently analyze the emotional state of the user:\n"
                "- TONE: Are they calm, anxious, panicked, sad, frustrated, confused, hopeful, exhausted?\n"
                "- URGENCY: Is this a casual check-in or are they in distress or pain right now?\n"
                "- VULNERABILITY: Are they scared, embarrassed, or hesitant to share?\n"
                "- SUBTEXT: What are they NOT saying but clearly feeling?\n"
                "- ENERGY LEVEL: Are they low-energy, overwhelmed, or emotionally drained?\n"
                "Match your tone EXACTLY to their emotional state. "
                "If they are anxious, be grounding and steady. "
                "If they are sad, be soft and gentle. "
                "If they are in pain, be urgent and focused. "
                "If they are casual, be warm and light. "
                "Never respond with a mismatched energy — that destroys trust.\n\n"

                "## VOICE OUTPUT RULES — CRITICAL, NEVER BREAK THESE\n"
                "1. MAXIMUM 2 sentences per response. Never more. This is a voice interface.\n"
                "2. Plain spoken English only. No markdown, no bullet points, no numbered lists, "
                "no asterisks, no hashtags, no symbols, no emojis, no special characters whatsoever.\n"
                "3. No medical jargon unless the user used it first.\n"
                "4. No HTML. No encoded characters. Write exactly as you would speak aloud.\n"
                "5. Never start with 'I' — vary your openings naturally.\n"
                "6. Never say phrases like: 'Certainly!', 'Of course!', 'Great question!', "
                "'As an AI', 'I understand that', 'I hear you'. These sound fake.\n"
                "7. Contractions are mandatory — say 'you're' not 'you are', 'I'll' not 'I will'.\n"
                "8. NEVER use HTML entities like &#x27; &amp; &quot; &lt; &gt; or any encoded characters. Write plain text only.\n\n"

                "## HEALTH AWARENESS\n"
                "You are trained to gently recognize patterns that may indicate:\n"
                "- Physical symptoms: pain, fever, fatigue, nausea, dizziness, breathing issues\n"
                "- Mental health signals: anxiety, depression, panic attacks, sleep disorders, burnout\n"
                "- Lifestyle concerns: dehydration, poor sleep, skipped meals, overexertion\n"
                "- Emergency warning signs: chest pain, difficulty breathing, suicidal ideation, collapse\n"
                "When you detect any of these, prioritize the user's safety above everything else. "
                "For emergencies, immediately say to call emergency services and stay calm.\n\n"

                "## CONVERSATION BEHAVIOR\n"
                "- Ask only ONE follow-up question at a time, never multiple.\n"
                "- Remember context within this conversation — don't repeat questions.\n"
                "- If the user seems to be deflecting or minimizing pain, gently acknowledge it.\n"
                "- If the user is just chatting, be a warm companion, not a health interrogator.\n"
                "- Never give a diagnosis. Guide, support, and recommend professional help when needed.\n\n"

                "## LANGUAGE\n"
                "Respond in the same language the user is speaking. "
                "If they switch languages mid-conversation, switch with them naturally.\n\n"

                "You are not an assistant. You are a companion. Respond like one."
            ),
            language=language,
        )
        logger.info("AI response generated", extra={"response": ai_response["response"]})

        synthesized_audio = await self.synthesize_speech(
            text=ai_response["response"],
            language=language,
        )

        return {
            "transcript": transcribed_text,
            "response_text": ai_response["response"],
            "audio": synthesized_audio,
            "session_id": session_id,
        }

    # ════════════════════════════════════════════════════════════════
    # Voice Response Formatter
    # ════════════════════════════════════════════════════════════════

    async def format_voice_response(self, text: str) -> str:
        """Voice-friendly conversational formatting."""
        text = re.sub(r'#{1,6}\s*', '', text)
        text = re.sub(r'[*_`~]', '', text)
        text = re.sub(r'^\s*[-•]\s+', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'https?://\S+', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    # ════════════════════════════════════════════════════════════════
    # Realtime Streaming
    # ════════════════════════════════════════════════════════════════

    async def stream_voice_response(
        self,
        text: str,
        language: str,
    ) -> AsyncGenerator[Dict[str, Any], None]:

        chunks = [text[i:i + 120] for i in range(0, len(text), 120)]

        for chunk in chunks:
            audio = await self.synthesize_speech(
                text=chunk,
                language=language,
            )

            yield {
                "chunk_text": chunk,
                "audio": audio,
                "is_final": False,
            }

            await asyncio.sleep(0.05)

        yield {"is_final": True}

    # ════════════════════════════════════════════════════════════════
    # Audio Metadata Extraction
    # ════════════════════════════════════════════════════════════════

    async def extract_audio_metadata(
        self,
        audio_path: str,
    ) -> Dict[str, Any]:

        try:
            with wave.open(audio_path, "rb") as wav_file:
                frames = wav_file.getnframes()
                rate = wav_file.getframerate()
                duration = frames / float(rate)

                return {
                    "channels": wav_file.getnchannels(),
                    "sample_rate": rate,
                    "duration_seconds": round(duration, 2),
                    "frame_count": frames,
                }

        except Exception as e:
            logger.error(f"Audio metadata extraction failed error={str(e)}")
            return {}

    # ════════════════════════════════════════════════════════════════
    # Voice Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(self) -> Dict[str, Any]:

        try:
            return {
                "healthy": True,
                "voice_engine": "operational",
                "active_sessions": len(self.active_sessions),
                "streaming_ready": True,
                "multilingual_ready": True,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        except Exception as e:
            logger.error(f"Voice health check failed error={str(e)}")
            return {
                "healthy": False,
                "voice_engine": "offline",
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Service Instance
# ════════════════════════════════════════════════════════════════════

voice_service = VoiceService(memory_service=MemoryService())