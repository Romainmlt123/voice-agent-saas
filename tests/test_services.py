"""
Unit tests for services.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.mistral_service import MistralService
from app.services.elevenlabs_service import ElevenLabsService
from app.services.pipecat_service import VoiceAgentPipeline, PipecatService
from app.models.business import BusinessProfile


class TestMistralService:
    """Test Mistral AI service."""

    @pytest.fixture
    def mistral_service(self):
        """Create Mistral service instance."""
        with patch("app.services.mistral_service.MistralClient"):
            service = MistralService()
            return service

    @pytest.mark.asyncio
    async def test_generate_response(self, mistral_service):
        """Test generating response from Mistral."""
        # Mock the client
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Bonjour, comment puis-je vous aider ?"

        mistral_service.client.chat = MagicMock(return_value=mock_response)

        response = await mistral_service.generate_response(
            user_message="Bonjour",
            system_prompt="Tu es un assistant",
        )

        assert response == "Bonjour, comment puis-je vous aider ?"

    @pytest.mark.asyncio
    async def test_generate_response_with_error(self, mistral_service):
        """Test response generation with error handling."""
        mistral_service.client.chat = MagicMock(side_effect=Exception("API Error"))

        response = await mistral_service.generate_response(
            user_message="Test",
            system_prompt="Test prompt",
        )

        # Should return fallback message
        assert "désolé" in response.lower() or "problème" in response.lower()


class TestElevenLabsService:
    """Test ElevenLabs TTS service."""

    @pytest.fixture
    def elevenlabs_service(self):
        """Create ElevenLabs service instance."""
        service = ElevenLabsService()
        return service

    @pytest.mark.asyncio
    async def test_text_to_speech(self, elevenlabs_service):
        """Test text-to-speech conversion."""
        with patch("httpx.AsyncClient") as mock_client:
            # Mock response
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.content = b"fake_audio_data"

            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )

            audio_data = await elevenlabs_service.text_to_speech("Bonjour")

            assert audio_data == b"fake_audio_data"

    @pytest.mark.asyncio
    async def test_text_to_speech_error(self, elevenlabs_service):
        """Test TTS with API error."""
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 500
            mock_response.text = "Server Error"

            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )

            with pytest.raises(Exception):
                await elevenlabs_service.text_to_speech("Test")


class TestVoiceAgentPipeline:
    """Test voice agent pipeline."""

    @pytest.fixture
    def business_profile(self):
        """Create test business profile."""
        return BusinessProfile(
            id="test-id",
            business_name="Test Business",
            phone_number="+33123456789",
            voice_id="test-voice",
            system_prompt="Tu es un assistant test",
            context={"type": "test", "hours": "24/7"},
            active=True,
        )

    @pytest.fixture
    def pipeline(self, business_profile):
        """Create pipeline instance."""
        return VoiceAgentPipeline(business_profile, "test-call-sid")

    @pytest.mark.asyncio
    async def test_start_greeting(self, pipeline):
        """Test initial greeting generation."""
        greeting = await pipeline.start_greeting()

        assert "Test Business" in greeting
        assert len(greeting) > 0

    @pytest.mark.asyncio
    async def test_generate_ai_response(self, pipeline):
        """Test AI response generation."""
        with patch("app.services.mistral_service.mistral_service.generate_response") as mock_gen:
            mock_gen.return_value = "Oui, nous sommes ouverts 24/7"

            response = await pipeline.generate_ai_response("Quels sont vos horaires ?")

            assert response == "Oui, nous sommes ouverts 24/7"
            assert len(pipeline.conversation_history) == 2  # User + assistant

    @pytest.mark.asyncio
    async def test_synthesize_speech(self, pipeline):
        """Test speech synthesis."""
        with patch(
            "app.services.elevenlabs_service.elevenlabs_service.text_to_speech"
        ) as mock_tts:
            mock_tts.return_value = b"audio_data"

            audio = await pipeline.synthesize_speech("Test message")

            assert audio == b"audio_data"
            mock_tts.assert_called_once()


class TestPipecatService:
    """Test Pipecat orchestration service."""

    @pytest.fixture
    def pipecat_service(self):
        """Create Pipecat service instance."""
        return PipecatService()

    @pytest.fixture
    def business_profile(self):
        """Create test business profile."""
        return BusinessProfile(
            id="test-id",
            business_name="Test",
            phone_number="+33123456789",
            voice_id="voice",
            system_prompt="Prompt",
            context={},
            active=True,
        )

    @pytest.mark.asyncio
    async def test_create_pipeline(self, pipecat_service, business_profile):
        """Test creating a new pipeline."""
        pipeline = await pipecat_service.create_pipeline(business_profile, "call-123")

        assert pipeline is not None
        assert pipeline.call_sid == "call-123"
        assert "call-123" in pipecat_service.active_pipelines

    @pytest.mark.asyncio
    async def test_get_pipeline(self, pipecat_service, business_profile):
        """Test getting existing pipeline."""
        await pipecat_service.create_pipeline(business_profile, "call-456")

        pipeline = await pipecat_service.get_pipeline("call-456")

        assert pipeline is not None
        assert pipeline.call_sid == "call-456"

    @pytest.mark.asyncio
    async def test_remove_pipeline(self, pipecat_service, business_profile):
        """Test removing a pipeline."""
        await pipecat_service.create_pipeline(business_profile, "call-789")

        await pipecat_service.remove_pipeline("call-789")

        assert "call-789" not in pipecat_service.active_pipelines
