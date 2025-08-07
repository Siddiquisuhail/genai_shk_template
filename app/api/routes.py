"""
API routes for the GenAI application.

This module defines all API endpoints.
"""

import asyncio
from typing import Dict, Any, List, Optional

from fastapi import APIRouter, HTTPException, Depends

from app.core.logging import get_logger
from app.core.telemetry import trace_span, measure_time
from app.llm.manager import llm_manager
from app.llm.base import LLMRequest
from app.prompts.engines import prompt_engine

logger = get_logger(__name__)

router = APIRouter()

# LLM Generation Endpoints
@router.post("/generate")
async def generate_text(request: Dict[str, Any]) -> Dict[str, Any]:
    """Generate text using an LLM provider."""
    with trace_span("api.generate_text"):
        with measure_time("generate_text"):
            try:
                # Extract request parameters
                prompt = request.get("prompt")
                provider = request.get("provider")
                model = request.get("model")
                max_tokens = request.get("max_tokens")
                temperature = request.get("temperature")
                stream = request.get("stream", False)
                
                if not prompt:
                    raise HTTPException(
                        status_code=400,
                        detail="Prompt is required"
                    )
                
                # Determine provider
                provider_name = provider or llm_manager.get_default_provider() or "openai"
                llm_provider = llm_manager.get_provider(provider_name)
                
                if not llm_provider:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Provider '{provider_name}' not found"
                    )
                
                if not llm_provider.is_available():
                    raise HTTPException(
                        status_code=503,
                        detail=f"Provider '{provider_name}' is not available"
                    )
                
                # Create LLM request
                llm_request = LLMRequest(
                    prompt=prompt,
                    model=model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    stream=stream
                )
                
                # Generate response
                if stream:
                    # Handle streaming response
                    content_parts = []
                    async for chunk in llm_provider.generate_stream(llm_request):
                        content_parts.append(chunk)
                    
                    content = "".join(content_parts)
                else:
                    # Handle regular response
                    response = await llm_provider.generate(llm_request)
                    content = response.content
                
                return {
                    "content": content,
                    "model": model or llm_provider.default_model,
                    "provider": provider_name,
                    "usage": getattr(response, 'usage', None) if not stream else None,
                    "metadata": getattr(response, 'metadata', {}) if not stream else {}
                }
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Text generation failed: {e}")
                raise HTTPException(
                    status_code=500,
                    detail="Text generation failed"
                )


@router.get("/providers")
async def list_providers() -> List[Dict[str, Any]]:
    """List all available LLM providers."""
    with trace_span("api.list_providers"):
        try:
            providers = []
            providers_info = llm_manager.get_all_providers_info()
            for provider_info in providers_info:
                providers.append({
                    "name": provider_info.name,
                    "available": provider_info.available,
                    "models": provider_info.models,
                    "config": provider_info.config,
                })
            
            return providers
            
        except Exception as e:
            logger.error(f"Failed to list providers: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to list providers"
            )


@router.get("/providers/{provider_name}")
async def get_provider_info(provider_name: str) -> Dict[str, Any]:
    """Get information about a specific provider."""
    with trace_span("api.get_provider_info"):
        try:
            provider_info = llm_manager.get_provider_info(provider_name)
            if not provider_info:
                raise HTTPException(
                    status_code=404,
                    detail=f"Provider '{provider_name}' not found"
                )
            
            return {
                "name": provider_info.name,
                "available": provider_info.available,
                "models": provider_info.models,
                "config": provider_info.config,
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to get provider info: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to get provider info"
            )


# Prompt Template Endpoints
@router.get("/templates")
async def list_templates() -> List[str]:
    """List all available prompt templates."""
    with trace_span("api.list_templates"):
        try:
            return prompt_engine.list_templates()
        except Exception as e:
            logger.error(f"Failed to list templates: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to list templates"
            )


@router.get("/templates/{template_name}")
async def get_template(template_name: str) -> Dict[str, Any]:
    """Get information about a specific template."""
    with trace_span("api.get_template"):
        try:
            template_info = prompt_engine.get_template_info(template_name)
            if not template_info:
                raise HTTPException(
                    status_code=404,
                    detail=f"Template '{template_name}' not found"
                )
            
            return {
                "name": template_info.name,
                "template": template_info.template,
                "description": template_info.description,
                "variables": template_info.variables,
                "metadata": template_info.metadata,
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to get template: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to get template"
            )


@router.post("/templates/{template_name}/render")
async def render_template(template_name: str, variables: Dict[str, Any]) -> Dict[str, str]:
    """Render a prompt template with variables."""
    with trace_span("api.render_template"):
        try:
            rendered = prompt_engine.render(template_name, **variables)
            if rendered is None:
                raise HTTPException(
                    status_code=400,
                    detail=f"Failed to render template '{template_name}'"
                )
            
            return {"rendered": rendered}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to render template: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to render template"
            )


@router.post("/templates")
async def create_template(request: Dict[str, Any]) -> Dict[str, str]:
    """Create a new prompt template."""
    with trace_span("api.create_template"):
        try:
            name = request.get("name")
            content = request.get("content")
            description = request.get("description")
            
            if not name or not content:
                raise HTTPException(
                    status_code=400,
                    detail="Name and content are required"
                )
            
            success = prompt_engine.create_template(name, content, description)
            if not success:
                raise HTTPException(
                    status_code=400,
                    detail="Failed to create template"
                )
            
            return {"message": f"Template '{name}' created successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to create template: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to create template"
            )


@router.delete("/templates/{template_name}")
async def delete_template(template_name: str) -> Dict[str, str]:
    """Delete a prompt template."""
    with trace_span("api.delete_template"):
        try:
            success = prompt_engine.delete_template(template_name)
            if not success:
                raise HTTPException(
                    status_code=404,
                    detail=f"Template '{template_name}' not found"
                )
            
            return {"message": f"Template '{template_name}' deleted successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to delete template: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to delete template"
            )


# System Status Endpoint
@router.get("/status")
async def get_status() -> Dict[str, Any]:
    """Get system status information."""
    with trace_span("api.get_status"):
        try:
            # Get provider status
            providers = {}
            providers_info = llm_manager.get_all_providers_info()
            for provider_info in providers_info:
                providers[provider_info.name] = {
                    "available": provider_info.available,
                    "models": provider_info.models,
                }
            
            # Get template count
            templates = prompt_engine.list_templates()
            
            return {
                "status": "healthy",
                "providers": providers,
                "templates": {
                    "count": len(templates),
                    "list": templates
                },
                "environment": "development"  # This should come from settings
            }
            
        except Exception as e:
            logger.error(f"Failed to get system status: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to get system status"
            ) 