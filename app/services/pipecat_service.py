"""
Pipecat pipeline service for real-time voice agent orchestration.
Integrates STT (Twilio) -> LLM (Mistral) -> TTS (ElevenLabs) -> Audio Output.
"""

import asyncio
import base64
import json
from typing import Optional, Dict, Any
from datetime import datetime

from app.core.logging import get_logger
from app.services.mistral_service import mistral_service
from app.services.elevenlabs_service import elevenlabs_service
from app.models.business import BusinessProfile

logger = get_logger(__name__)


class VoiceAgentPipeline:
    """
    Real-time voice agent pipeline using Pipecat architecture.
    Orchestrates audio streaming, transcription, LLM, and TTS.
    """

    def __init__(self, business_profile: BusinessProfile, call_sid: str):
        """
        Initialize voice agent pipeline for a specific call.

        Args:
            business_profile: Business configuration
            call_sid: Twilio Call SID for this session
        """
        self.business_profile = business_profile
        self.call_sid = call_sid
        self.conversation_history = []
        self.audio_buffer = []
        self.is_active = True

        logger.info(
            f"Initialized voice pipeline for call {call_sid}",
            extra={"business": business_profile.business_name, "call_sid": call_sid},
        )

    async def process_audio_stream(self, audio_chunk: bytes) -> None:
        """
        Process incoming audio chunk from Twilio.

        Args:
            audio_chunk: Raw audio data (μ-law encoded, 8kHz)
        """
        # Buffer audio for transcription
        self.audio_buffer.append(audio_chunk)

        # In production, integrate with real STT service
        # For MVP, we'll simulate transcription triggers

    async def transcribe_audio(self) -> Optional[str]:
        """
        Transcribe buffered audio to text.
        In production, integrate with Deepgram, AssemblyAI, or Twilio's STT.

        Returns:
            Transcribed text or None
        """
        if not self.audio_buffer:
            return None

        try:
            # TODO: Integrate real STT service
            # For MVP demonstration, we'll return a placeholder
            # In production:
            # - Use Deepgram for real-time STT
            # - Or use Twilio's built-in transcription
            # - Or use Google Speech-to-Text

            # Placeholder transcription
            logger.debug("Audio transcription triggered")

            # Clear buffer after transcription
            self.audio_buffer = []

            # Return placeholder (in real implementation, return actual transcription)
            return None

        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return None

    async def generate_ai_response(self, user_text: str) -> str:
        """
        Generate AI response using Mistral LLM with business context.

        Args:
            user_text: Transcribed user speech

        Returns:
            AI-generated response text
        """
        try:
            # Build system prompt with business context
            system_prompt = self._build_system_prompt()

            # Generate response
            response = await mistral_service.generate_response(
                user_message=user_text,
                system_prompt=system_prompt,
                conversation_history=self.conversation_history,
            )

            # Update conversation history
            self.conversation_history.append({"role": "user", "content": user_text})
            self.conversation_history.append({"role": "assistant", "content": response})

            logger.info(
                f"Generated AI response",
                extra={
                    "call_sid": self.call_sid,
                    "user_text": user_text[:100],
                    "response": response[:100],
                },
            )

            return response

        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return "Je suis désolé, je rencontre un problème technique."

    async def synthesize_speech(self, text: str) -> bytes:
        """
        Convert AI response text to speech audio.

        Args:
            text: Text to synthesize

        Returns:
            Audio data in bytes
        """
        try:
            audio_data = await elevenlabs_service.text_to_speech(
                text=text, voice_id=self.business_profile.voice_id, optimize_latency=True
            )

            logger.info(
                f"Synthesized speech",
                extra={"call_sid": self.call_sid, "text_length": len(text), "audio_bytes": len(audio_data)},
            )

            return audio_data

        except Exception as e:
            logger.error(f"Error synthesizing speech: {e}")
            raise

    async def process_user_input(self, user_text: str) -> bytes:
        """
        Complete pipeline: User text -> AI response -> Audio.

        Args:
            user_text: Transcribed user input

        Returns:
            Audio response as bytes
        """
        # Generate AI response
        ai_response = await self.generate_ai_response(user_text)

        # Convert to speech
        audio_response = await self.synthesize_speech(ai_response)

        return audio_response

    def _build_system_prompt(self) -> str:
        """
        Build system prompt with business context.

        Returns:
            Complete system prompt
        """
        base_prompt = self.business_profile.system_prompt

        # Add business context
        context = self.business_profile.context
        context_str = ""

        if "hours" in context:
            context_str += f"\n\nHoraires: {context['hours']}"

        if "services" in context:
            context_str += f"\nServices: {context['services']}"

        if "type" in context:
            context_str += f"\nType d'établissement: {context['type']}"

        # Additional instructions
        instructions = """

Règles importantes:
- Réponds en français de manière naturelle et conversationnelle
- Sois concis (max 2-3 phrases par réponse)
- Si on te demande de réserver, note les informations et confirme
- Si tu ne connais pas la réponse, dis-le honnêtement
- Reste professionnel mais chaleureux
"""

        return base_prompt + context_str + instructions

    async def start_greeting(self) -> str:
        """
        Generate initial greeting for the call.

        Returns:
            Greeting text
        """
        business_name = self.business_profile.business_name

        greeting = f"Bonjour, vous êtes bien chez {business_name}. Comment puis-je vous aider aujourd'hui ?"

        logger.info(f"Starting call with greeting", extra={"call_sid": self.call_sid, "greeting": greeting})

        return greeting

    async def cleanup(self) -> None:
        """Clean up resources when call ends."""
        self.is_active = False
        self.audio_buffer.clear()
        logger.info(f"Pipeline cleanup completed", extra={"call_sid": self.call_sid})


class PipecatService:
    """
    Service to manage multiple concurrent voice agent pipelines.
    """

    def __init__(self):
        """Initialize Pipecat service."""
        self.active_pipelines: Dict[str, VoiceAgentPipeline] = {}
        logger.info("Pipecat service initialized")

    async def create_pipeline(self, business_profile: BusinessProfile, call_sid: str) -> VoiceAgentPipeline:
        """
        Create a new voice agent pipeline for a call.

        Args:
            business_profile: Business configuration
            call_sid: Twilio Call SID

        Returns:
            VoiceAgentPipeline instance
        """
        if call_sid in self.active_pipelines:
            logger.warning(f"Pipeline already exists for call {call_sid}")
            return self.active_pipelines[call_sid]

        pipeline = VoiceAgentPipeline(business_profile, call_sid)
        self.active_pipelines[call_sid] = pipeline

        logger.info(
            f"Created new pipeline",
            extra={"call_sid": call_sid, "active_pipelines": len(self.active_pipelines)},
        )

        return pipeline

    async def get_pipeline(self, call_sid: str) -> Optional[VoiceAgentPipeline]:
        """Get existing pipeline for a call."""
        return self.active_pipelines.get(call_sid)

    async def remove_pipeline(self, call_sid: str) -> None:
        """Remove pipeline when call ends."""
        if call_sid in self.active_pipelines:
            pipeline = self.active_pipelines[call_sid]
            await pipeline.cleanup()
            del self.active_pipelines[call_sid]

            logger.info(
                f"Removed pipeline",
                extra={"call_sid": call_sid, "remaining_pipelines": len(self.active_pipelines)},
            )


# Global instance
pipecat_service = PipecatService()
