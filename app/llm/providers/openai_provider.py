"""
OpenAI LLM provider implementation.

This module implements the OpenAI LLM provider.
"""

from typing import Any, Dict, List, Optional, AsyncGenerator

from openai import AsyncOpenAI

from app.core.config import settings
from app.core.logging import get_logger
from app.llm.base import BaseLLMProvider, LLMRequest, LLMResponse

logger = get_logger(__name__)


class OpenAIProvider(BaseLLMProvider):
    """OpenAI LLM provider implementation."""
    
    def __init__(self):
        super().__init__("openai")
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.default_model = settings.openai_model
        self.default_max_tokens = settings.openai_max_tokens
        self.default_temperature = settings.openai_temperature
    
    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate text using OpenAI."""
        try:
            # Use request parameters or defaults
            model = request.model or self.default_model
            max_tokens = request.max_tokens or self.default_max_tokens
            temperature = request.temperature or self.default_temperature
            
            # Prepare parameters
            params = {
                "model": model,
                "messages": [{"role": "user", "content": request.prompt}],
                "max_tokens": max_tokens,
                "temperature": temperature,
            }
            
            # Add optional parameters
            if request.top_p is not None:
                params["top_p"] = request.top_p
            if request.frequency_penalty is not None:
                params["frequency_penalty"] = request.frequency_penalty
            if request.presence_penalty is not None:
                params["presence_penalty"] = request.presence_penalty
            if request.stop:
                params["stop"] = request.stop
            
            # Add any additional parameters
            params.update(request.kwargs)
            
            # Make the API call
            response = await self.client.chat.completions.create(**params)
            
            # Extract content and usage
            content = response.choices[0].message.content
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            } if response.usage else None
            
            return LLMResponse(
                content=content,
                model=model,
                provider=self.name,
                usage=usage,
                metadata={"finish_reason": response.choices[0].finish_reason}
            )
            
        except Exception as e:
            logger.error(f"OpenAI generation failed: {e}")
            raise
    
    async def generate_stream(self, request: LLMRequest) -> AsyncGenerator[str, None]:
        """Generate text stream using OpenAI."""
        try:
            # Use request parameters or defaults
            model = request.model or self.default_model
            max_tokens = request.max_tokens or self.default_max_tokens
            temperature = request.temperature or self.default_temperature
            
            # Prepare parameters
            params = {
                "model": model,
                "messages": [{"role": "user", "content": request.prompt}],
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": True,
            }
            
            # Add optional parameters
            if request.top_p is not None:
                params["top_p"] = request.top_p
            if request.frequency_penalty is not None:
                params["frequency_penalty"] = request.frequency_penalty
            if request.presence_penalty is not None:
                params["presence_penalty"] = request.presence_penalty
            if request.stop:
                params["stop"] = request.stop
            
            # Add any additional parameters
            params.update(request.kwargs)
            
            # Make the streaming API call
            async with self.client.chat.completions.create(**params) as stream:
                async for chunk in stream:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
                        
        except Exception as e:
            logger.error(f"OpenAI streaming generation failed: {e}")
            raise
    
    def get_available_models(self) -> List[str]:
        """Get list of available OpenAI models."""
        return [
            "gpt-4",
            "gpt-4-turbo",
            "gpt-4-turbo-preview",
            "gpt-3.5-turbo",
            "gpt-3.5-turbo-16k",
        ]
    
    def is_available(self) -> bool:
        """Check if OpenAI provider is available."""
        return bool(settings.openai_api_key) 