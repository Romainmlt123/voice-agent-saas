"""
ElevenLabs Text-to-Speech service.
"""

import httpx
from typing import Optional
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ElevenLabsService:
    """Service for text-to-speech using ElevenLabs API."""

    def __init__(self):
        """Initialize ElevenLabs service."""
        self.api_key = settings.elevenlabs_api_key
        self.base_url = "https://api.elevenlabs.io/v1"
        self.default_voice_id = settings.elevenlabs_voice_id
        logger.info(f"ElevenLabs service initialized with voice: {self.default_voice_id}")

    async def text_to_speech(
        self, text: str, voice_id: Optional[str] = None, optimize_latency: bool = True
    ) -> bytes:
        """
        Convert text to speech audio.

        Args:
            text: Text to convert to speech
            voice_id: ElevenLabs voice ID (uses default if not provided)
            optimize_latency: Whether to optimize for low latency

        Returns:
            Audio data in bytes (MP3 format)
        """
        voice_id = voice_id or self.default_voice_id

        url = f"{self.base_url}/text-to-speech/{voice_id}"

        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key,
        }

        # Request payload
        payload = {
            "text": text,
            "model_id": "eleven_turbo_v2" if optimize_latency else "eleven_monolingual_v1",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True},
        }

        if optimize_latency:
            # Use streaming for low latency
            payload["optimize_streaming_latency"] = 3

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                logger.debug(f"Sending TTS request to ElevenLabs: {text[:50]}...")
                response = await client.post(url, json=payload, headers=headers)

                if response.status_code == 200:
                    audio_data = response.content
                    logger.info(
                        f"Generated audio from ElevenLabs: {len(audio_data)} bytes",
                        extra={"text_length": len(text), "voice_id": voice_id},
                    )
                    return audio_data
                else:
                    logger.error(
                        f"ElevenLabs API error: {response.status_code} - {response.text}",
                        extra={"status_code": response.status_code},
                    )
                    raise Exception(f"ElevenLabs API error: {response.status_code}")

        except Exception as e:
            logger.error(f"Error in text-to-speech: {e}")
            raise

    async def text_to_speech_stream(self, text: str, voice_id: Optional[str] = None):
        """
        Stream text-to-speech audio for lower latency.

        Args:
            text: Text to convert to speech
            voice_id: ElevenLabs voice ID

        Yields:
            Audio chunks as they're generated
        """
        voice_id = voice_id or self.default_voice_id

        url = f"{self.base_url}/text-to-speech/{voice_id}/stream"

        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key,
        }

        payload = {
            "text": text,
            "model_id": "eleven_turbo_v2",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
            "optimize_streaming_latency": 3,
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                async with client.stream("POST", url, json=payload, headers=headers) as response:
                    if response.status_code == 200:
                        async for chunk in response.aiter_bytes(chunk_size=1024):
                            if chunk:
                                yield chunk
                    else:
                        logger.error(f"ElevenLabs streaming error: {response.status_code}")
                        raise Exception(f"ElevenLabs streaming error: {response.status_code}")

        except Exception as e:
            logger.error(f"Error in streaming TTS: {e}")
            raise

    async def get_voices(self) -> dict:
        """
        Get list of available voices from ElevenLabs.

        Returns:
            Dictionary with available voices
        """
        url = f"{self.base_url}/voices"

        headers = {"xi-api-key": self.api_key}

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=headers)

                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Error fetching voices: {response.status_code}")
                    return {"voices": []}

        except Exception as e:
            logger.error(f"Error fetching voices: {e}")
            return {"voices": []}


# Global instance
elevenlabs_service = ElevenLabsService()
