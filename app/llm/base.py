"""
Base classes for LLM providers.

This module defines the abstract base class for LLM providers.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, AsyncGenerator

from app.core.logging import get_logger

logger = get_logger(__name__)


class LLMProviderInfo:
    """Information about an LLM provider."""
    
    def __init__(self, name: str, available: bool, models: List[str], config: Dict[str, Any]):
        self.name = name
        self.available = available
        self.models = models
        self.config = config


class LLMRequest:
    """Request model for LLM generation."""
    
    def __init__(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        frequency_penalty: Optional[float] = None,
        presence_penalty: Optional[float] = None,
        stop: Optional[List[str]] = None,
        stream: bool = False,
        **kwargs: Any
    ):
        self.prompt = prompt
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.top_p = top_p
        self.frequency_penalty = frequency_penalty
        self.presence_penalty = presence_penalty
        self.stop = stop or []
        self.stream = stream
        self.kwargs = kwargs


class LLMResponse:
    """Response model for LLM generation."""
    
    def __init__(
        self,
        content: str,
        model: str,
        provider: str,
        usage: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.content = content
        self.model = model
        self.provider = provider
        self.usage = usage or {}
        self.metadata = metadata or {}


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, name: str):
        self.name = name
        logger.info(f"Initialized LLM provider: {name}")
    
    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate text using the LLM provider."""
        pass
    
    @abstractmethod
    async def generate_stream(self, request: LLMRequest) -> AsyncGenerator[str, None]:
        """Generate text stream using the LLM provider."""
        pass
    
    @abstractmethod
    def get_available_models(self) -> List[str]:
        """Get list of available models."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is available."""
        pass
    
    def get_provider_info(self) -> Dict[str, Any]:
        """Get provider information."""
        return {
            "name": self.name,
            "available": self.is_available(),
            "models": self.get_available_models(),
        }


class LLMProviderRegistry:
    """Registry for managing LLM providers."""
    
    def __init__(self):
        self._providers: Dict[str, BaseLLMProvider] = {}
        logger.info("LLM provider registry initialized")
    
    def register(self, name: str, provider: BaseLLMProvider) -> None:
        """Register an LLM provider."""
        self._providers[name] = provider
        logger.info(f"Registered LLM provider: {name}")
    
    def get(self, name: str) -> Optional[BaseLLMProvider]:
        """Get an LLM provider by name."""
        return self._providers.get(name)
    
    def get_available_providers(self) -> Dict[str, BaseLLMProvider]:
        """Get all available providers."""
        return {
            name: provider 
            for name, provider in self._providers.items() 
            if provider.is_available()
        }
    
    def list_providers(self) -> List[str]:
        """List all registered providers."""
        return list(self._providers.keys())


# Global registry instance
llm_registry = LLMProviderRegistry() 