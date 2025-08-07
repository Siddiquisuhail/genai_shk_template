"""
Anthropic LLM provider implementation.

This module implements the Anthropic (Claude) LLM provider.
"""

from typing import Any, Dict, List, Optional, AsyncGenerator

from anthropic import AsyncAnthropic

from app.core.config import settings
from app.core.logging import get_logger
from app.llm.base import BaseLLMProvider, LLMRequest, LLMResponse

logger = get_logger(__name__)


class AnthropicProvider(BaseLLMProvider):
    """Anthropic LLM provider implementation."""
    
    def __init__(self):
        super().__init__("anthropic")
        self.client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.default_model = settings.anthropic_model
        self.default_max_tokens = settings.anthropic_max_tokens
        self.default_temperature = settings.anthropic_temperature
    
    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate text using Anthropic."""
        try:
            # Use request parameters or defaults
            model = request.model or self.default_model
            max_tokens = request.max_tokens or self.default_max_tokens
            temperature = request.temperature or self.default_temperature
            
            # Prepare parameters
            params = {
                "model": model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [{"role": "user", "content": request.prompt}],
            }
            
            # Add optional parameters
            if request.top_p is not None:
                params["top_p"] = request.top_p
            if request.stop:
                params["stop_sequences"] = request.stop
            
            # Add any additional parameters
            params.update(request.kwargs)
            
            # Make the API call
            response = await self.client.messages.create(**params)
            
            # Extract content and usage
            content = response.content[0].text
            usage = {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            } if response.usage else None
            
            return LLMResponse(
                content=content,
                model=model,
                provider=self.name,
                usage=usage,
                metadata={"stop_reason": response.stop_reason}
            )
            
        except Exception as e:
            logger.error(f"Anthropic generation failed: {e}")
            raise
    
    async def generate_stream(self, request: LLMRequest) -> AsyncGenerator[str, None]:
        """Generate text stream using Anthropic."""
        try:
            # Use request parameters or defaults
            model = request.model or self.default_model
            max_tokens = request.max_tokens or self.default_max_tokens
            temperature = request.temperature or self.default_temperature
            
            # Prepare parameters
            params = {
                "model": model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [{"role": "user", "content": request.prompt}],
                "stream": True,
            }
            
            # Add optional parameters
            if request.top_p is not None:
                params["top_p"] = request.top_p
            if request.stop:
                params["stop_sequences"] = request.stop
            
            # Add any additional parameters
            params.update(request.kwargs)
            
            # Make the streaming API call
            async with self.client.messages.create(**params) as stream:
                async for chunk in stream:
                    if chunk.type == "content_block_delta":
                        yield chunk.delta.text
                        
        except Exception as e:
            logger.error(f"Anthropic streaming generation failed: {e}")
            raise
    
    def get_available_models(self) -> List[str]:
        """Get list of available Anthropic models."""
        return [
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307",
            "claude-2.1",
            "claude-2.0",
        ]
    
    def is_available(self) -> bool:
        """Check if Anthropic provider is available."""
        return bool(settings.anthropic_api_key) 