"""
LLM manager for centralized LLM operations.

This module provides a centralized manager for LLM providers.
"""

from typing import Dict, Optional, List

from app.core.config import settings
from app.core.logging import get_logger
from app.llm.base import BaseLLMProvider, LLMProviderInfo
from app.llm.providers.openai_provider import OpenAIProvider
from app.llm.providers.anthropic_provider import AnthropicProvider

logger = get_logger(__name__)


class LLMManager:
    """Centralized manager for LLM providers."""
    
    def __init__(self):
        self._providers: Dict[str, BaseLLMProvider] = {}
        self._default_provider: Optional[str] = None
        self._initialize_providers()
    
    def _initialize_providers(self) -> None:
        """Initialize available LLM providers."""
        try:
            # Initialize OpenAI provider
            if settings.openai_api_key:
                openai_provider = OpenAIProvider()
                self._providers["openai"] = openai_provider
                logger.info("OpenAI provider initialized")
            
            # Initialize Anthropic provider
            if settings.anthropic_api_key:
                anthropic_provider = AnthropicProvider()
                self._providers["anthropic"] = anthropic_provider
                logger.info("Anthropic provider initialized")
            
            # Set default provider
            self._default_provider = settings.default_llm_provider
            
            # Log available providers
            available_providers = self.get_available_providers()
            logger.info(f"Available LLM providers: {list(available_providers.keys())}")
            
        except Exception as e:
            logger.error(f"Failed to initialize LLM providers: {e}")
    
    def get_provider(self, name: str) -> Optional[BaseLLMProvider]:
        """Get a provider by name."""
        return self._providers.get(name)
    
    def get_default_provider(self) -> Optional[str]:
        """Get the default provider name."""
        return self._default_provider
    
    def get_available_providers(self) -> Dict[str, BaseLLMProvider]:
        """Get all available providers."""
        return {
            name: provider 
            for name, provider in self._providers.items() 
            if provider.is_available()
        }
    
    def get_all_providers_info(self) -> List[LLMProviderInfo]:
        """Get information about all providers."""
        providers_info = []
        for name, provider in self._providers.items():
            providers_info.append(LLMProviderInfo(
                name=name,
                available=provider.is_available(),
                models=provider.get_available_models(),
                config=provider.get_provider_info()
            ))
        return providers_info
    
    def get_provider_info(self, name: str) -> Optional[LLMProviderInfo]:
        """Get information about a specific provider."""
        provider = self._providers.get(name)
        if provider:
            return LLMProviderInfo(
                name=name,
                available=provider.is_available(),
                models=provider.get_available_models(),
                config=provider.get_provider_info()
            )
        return None
    
    def list_providers(self) -> List[str]:
        """List all registered providers."""
        return list(self._providers.keys())


# Global LLM manager instance
llm_manager = LLMManager() 