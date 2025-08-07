"""
Unit tests for LLM providers.

This module contains unit tests for the LLM provider implementations.
"""

import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import asyncio

from app.llm.base import LLMRequest, LLMResponse
from app.llm.providers.openai_provider import OpenAIProvider
from app.llm.providers.anthropic_provider import AnthropicProvider


class TestOpenAIProvider(unittest.TestCase):
    """Test cases for OpenAI provider."""
    
    def setUp(self):
        """Set up test fixtures."""
        with patch('app.core.config.settings') as mock_settings:
            mock_settings.openai_api_key = "test_key"
            mock_settings.openai_base_url = "https://api.openai.com/v1"
            mock_settings.openai_model = "gpt-4"
            mock_settings.openai_max_tokens = 100
            mock_settings.openai_temperature = 0.7
            
            self.provider = OpenAIProvider()
    
    def test_initialization(self):
        """Test provider initialization."""
        self.assertEqual(self.provider.name, "OpenAIProvider")
        self.assertEqual(self.provider.default_model, "gpt-4")
        self.assertEqual(self.provider.default_max_tokens, 100)
        self.assertEqual(self.provider.default_temperature, 0.7)
    
    def test_is_available(self):
        """Test availability check."""
        with patch('app.core.config.settings') as mock_settings:
            mock_settings.openai_api_key = "test_key"
            self.assertTrue(self.provider.is_available())
            
            mock_settings.openai_api_key = None
            self.assertFalse(self.provider.is_available())
    
    def test_get_available_models(self):
        """Test available models list."""
        models = self.provider.get_available_models()
        expected_models = [
            "gpt-4", "gpt-4-turbo", "gpt-4-turbo-preview",
            "gpt-3.5-turbo", "gpt-3.5-turbo-16k"
        ]
        self.assertEqual(models, expected_models)
    
    @patch('app.llm.providers.openai_provider.AsyncOpenAI')
    async def test_generate_success(self, mock_openai):
        """Test successful text generation."""
        # Mock the OpenAI client
        mock_client = AsyncMock()
        mock_openai.return_value = mock_client
        
        # Mock the response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Test response"
        mock_response.choices[0].finish_reason = "stop"
        mock_response.usage = MagicMock()
        mock_response.usage.prompt_tokens = 10
        mock_response.usage.completion_tokens = 5
        mock_response.usage.total_tokens = 15
        
        mock_client.chat.completions.create.return_value = mock_response
        
        # Create request
        request = LLMRequest(
            prompt="Test prompt",
            model="gpt-4",
            max_tokens=50,
            temperature=0.5
        )
        
        # Generate response
        response = await self.provider.generate(request)
        
        # Assertions
        self.assertIsInstance(response, LLMResponse)
        self.assertEqual(response.content, "Test response")
        self.assertEqual(response.model, "gpt-4")
        self.assertEqual(response.provider, "openai")
        self.assertIsNotNone(response.usage)
    
    @patch('app.llm.providers.openai_provider.AsyncOpenAI')
    async def test_generate_failure(self, mock_openai):
        """Test text generation failure."""
        # Mock the OpenAI client to raise an exception
        mock_client = AsyncMock()
        mock_openai.return_value = mock_client
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        
        # Create request
        request = LLMRequest(prompt="Test prompt")
        
        # Test that exception is raised
        with self.assertRaises(Exception):
            await self.provider.generate(request)


class TestAnthropicProvider(unittest.TestCase):
    """Test cases for Anthropic provider."""
    
    def setUp(self):
        """Set up test fixtures."""
        with patch('app.core.config.settings') as mock_settings:
            mock_settings.anthropic_api_key = "test_key"
            mock_settings.anthropic_base_url = "https://api.anthropic.com"
            mock_settings.anthropic_model = "claude-3-sonnet-20240229"
            mock_settings.anthropic_max_tokens = 100
            mock_settings.anthropic_temperature = 0.7
            
            self.provider = AnthropicProvider()
    
    def test_initialization(self):
        """Test provider initialization."""
        self.assertEqual(self.provider.name, "AnthropicProvider")
        self.assertEqual(self.provider.default_model, "claude-3-sonnet-20240229")
        self.assertEqual(self.provider.default_max_tokens, 100)
        self.assertEqual(self.provider.default_temperature, 0.7)
    
    def test_is_available(self):
        """Test availability check."""
        with patch('app.core.config.settings') as mock_settings:
            mock_settings.anthropic_api_key = "test_key"
            self.assertTrue(self.provider.is_available())
            
            mock_settings.anthropic_api_key = None
            self.assertFalse(self.provider.is_available())
    
    def test_get_available_models(self):
        """Test available models list."""
        models = self.provider.get_available_models()
        expected_models = [
            "claude-3-opus-20240229", "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307", "claude-2.1", "claude-2.0",
            "claude-instant-1.2"
        ]
        self.assertEqual(models, expected_models)
    
    @patch('app.llm.providers.anthropic_provider.AsyncAnthropic')
    async def test_generate_success(self, mock_anthropic):
        """Test successful text generation."""
        # Mock the Anthropic client
        mock_client = AsyncMock()
        mock_anthropic.return_value = mock_client
        
        # Mock the response
        mock_response = MagicMock()
        mock_response.content = [MagicMock()]
        mock_response.content[0].text = "Test response"
        mock_response.stop_reason = "end_turn"
        mock_response.usage = MagicMock()
        mock_response.usage.input_tokens = 10
        mock_response.usage.output_tokens = 5
        
        mock_client.messages.create.return_value = mock_response
        
        # Create request
        request = LLMRequest(
            prompt="Test prompt",
            model="claude-3-sonnet-20240229",
            max_tokens=50,
            temperature=0.5
        )
        
        # Generate response
        response = await self.provider.generate(request)
        
        # Assertions
        self.assertIsInstance(response, LLMResponse)
        self.assertEqual(response.content, "Test response")
        self.assertEqual(response.model, "claude-3-sonnet-20240229")
        self.assertEqual(response.provider, "anthropic")
        self.assertIsNotNone(response.usage)
    
    @patch('app.llm.providers.anthropic_provider.AsyncAnthropic')
    async def test_generate_failure(self, mock_anthropic):
        """Test text generation failure."""
        # Mock the Anthropic client to raise an exception
        mock_client = AsyncMock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.side_effect = Exception("API Error")
        
        # Create request
        request = LLMRequest(prompt="Test prompt")
        
        # Test that exception is raised
        with self.assertRaises(Exception):
            await self.provider.generate(request)


class TestLLMRequest(unittest.TestCase):
    """Test cases for LLMRequest model."""
    
    def test_llm_request_creation(self):
        """Test LLMRequest creation."""
        request = LLMRequest(
            prompt="Test prompt",
            model="gpt-4",
            max_tokens=100,
            temperature=0.7
        )
        
        self.assertEqual(request.prompt, "Test prompt")
        self.assertEqual(request.model, "gpt-4")
        self.assertEqual(request.max_tokens, 100)
        self.assertEqual(request.temperature, 0.7)
        self.assertFalse(request.stream)
    
    def test_llm_request_defaults(self):
        """Test LLMRequest default values."""
        request = LLMRequest(prompt="Test prompt")
        
        self.assertEqual(request.prompt, "Test prompt")
        self.assertIsNone(request.model)
        self.assertIsNone(request.max_tokens)
        self.assertIsNone(request.temperature)
        self.assertFalse(request.stream)


class TestLLMResponse(unittest.TestCase):
    """Test cases for LLMResponse model."""
    
    def test_llm_response_creation(self):
        """Test LLMResponse creation."""
        response = LLMResponse(
            content="Test response",
            model="gpt-4",
            provider="openai",
            usage={"total_tokens": 15},
            metadata={"finish_reason": "stop"}
        )
        
        self.assertEqual(response.content, "Test response")
        self.assertEqual(response.model, "gpt-4")
        self.assertEqual(response.provider, "openai")
        self.assertEqual(response.usage["total_tokens"], 15)
        self.assertEqual(response.metadata["finish_reason"], "stop")


if __name__ == '__main__':
    unittest.main() 