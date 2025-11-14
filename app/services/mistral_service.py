"""
Mistral AI service for LLM text generation.
"""

from typing import List, Dict, Optional
from mistralai.client import MistralClient
from mistralai.models.chat_completion import ChatMessage

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class MistralService:
    """Service for interacting with Mistral AI API."""

    def __init__(self):
        """Initialize Mistral client."""
        self.client = MistralClient(api_key=settings.mistral_api_key)
        self.model = settings.mistral_model
        logger.info(f"Mistral service initialized with model: {self.model}")

    async def generate_response(
        self,
        user_message: str,
        system_prompt: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        """
        Generate a response using Mistral AI.

        Args:
            user_message: The user's input message
            system_prompt: System prompt with business context
            conversation_history: Optional list of previous messages

        Returns:
            Generated response text
        """
        try:
            # Build messages list
            messages = []

            # Add system prompt
            messages.append(ChatMessage(role="system", content=system_prompt))

            # Add conversation history if provided
            if conversation_history:
                for msg in conversation_history:
                    messages.append(ChatMessage(role=msg["role"], content=msg["content"]))

            # Add current user message
            messages.append(ChatMessage(role="user", content=user_message))

            # Call Mistral API
            logger.debug(f"Sending request to Mistral with {len(messages)} messages")
            response = self.client.chat(model=self.model, messages=messages)

            # Extract response text
            response_text = response.choices[0].message.content

            logger.info(
                f"Generated response from Mistral: {len(response_text)} characters",
                extra={"user_message": user_message[:100], "response": response_text[:100]},
            )

            return response_text

        except Exception as e:
            logger.error(f"Error generating response from Mistral: {e}")
            # Fallback response
            return "Je suis désolé, je rencontre un problème technique. Pouvez-vous répéter s'il vous plaît ?"

    async def generate_streaming_response(
        self, user_message: str, system_prompt: str, conversation_history: Optional[List[Dict[str, str]]] = None
    ):
        """
        Generate a streaming response using Mistral AI.
        Yields response chunks as they arrive.

        Args:
            user_message: The user's input message
            system_prompt: System prompt with business context
            conversation_history: Optional list of previous messages

        Yields:
            Text chunks from the response
        """
        try:
            messages = []
            messages.append(ChatMessage(role="system", content=system_prompt))

            if conversation_history:
                for msg in conversation_history:
                    messages.append(ChatMessage(role=msg["role"], content=msg["content"]))

            messages.append(ChatMessage(role="user", content=user_message))

            # Stream response
            for chunk in self.client.chat_stream(model=self.model, messages=messages):
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(f"Error in streaming response from Mistral: {e}")
            yield "Je suis désolé, je rencontre un problème technique."


# Global instance
mistral_service = MistralService()
