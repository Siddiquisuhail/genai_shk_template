"""
Integration tests for the API endpoints.

This module contains integration tests for the FastAPI application.
"""

import unittest
import asyncio
from unittest.mock import patch, AsyncMock
import json

from fastapi.testclient import TestClient

from app.main import app


class TestAPIEndpoints(unittest.TestCase):
    """Test cases for API endpoints."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.client = TestClient(app)
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("status", data)
        self.assertEqual(data["status"], "healthy")
        self.assertIn("app_name", data)
        self.assertIn("version", data)
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("message", data)
        self.assertIn("version", data)
        self.assertIn("docs", data)
        self.assertIn("health", data)
    
    @patch('app.api.routes.llm_manager')
    def test_list_providers(self, mock_llm_manager):
        """Test list providers endpoint."""
        # Mock the LLM manager
        mock_provider_info = type('MockProviderInfo', (), {
            'name': 'test-provider',
            'available': True,
            'models': ['model1', 'model2'],
            'config': {'test': 'config'}
        })()
        
        mock_llm_manager.get_all_providers_info.return_value = [mock_provider_info]
        
        response = self.client.get("/api/v1/providers")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
        
        provider = data[0]
        self.assertIn("name", provider)
        self.assertIn("available", provider)
        self.assertIn("models", provider)
        self.assertIn("config", provider)
    
    @patch('app.api.routes.prompt_engine')
    def test_list_templates(self, mock_prompt_engine):
        """Test list templates endpoint."""
        # Mock the prompt engine
        mock_prompt_engine.list_templates.return_value = ["template1", "template2"]
        
        response = self.client.get("/api/v1/templates")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIsInstance(data, list)
    
    def test_system_status(self):
        """Test system status endpoint."""
        response = self.client.get("/api/v1/status")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("status", data)
        self.assertIn("providers", data)
        self.assertIn("templates", data)
        self.assertIn("environment", data)


if __name__ == '__main__':
    unittest.main() 