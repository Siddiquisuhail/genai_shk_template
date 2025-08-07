"""
Main FastAPI application entry point.

This module initializes and configures the FastAPI application.
"""

import asyncio
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.telemetry import setup_telemetry, instrument_fastapi
from app.llm.manager import llm_manager
from app.state.implementations.redis_state import RedisStateManager
from app.api.routes import router as api_router

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting GenAI application")
    
    # Initialize components
    await initialize_components()
    
    yield
    
    # Shutdown
    logger.info("Shutting down GenAI application")
    await cleanup_components()


async def initialize_components():
    """Initialize application components."""
    try:
        # Initialize LLM providers
        await initialize_llm_providers()
        
        # Initialize state manager
        await initialize_state_manager()
        
        logger.info("All components initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize components: {e}")
        raise


async def initialize_llm_providers():
    """Initialize LLM providers."""
    try:
        # LLM providers are now initialized in the LLM manager
        # The manager is imported and will initialize providers automatically
        available_providers = llm_manager.get_available_providers()
        logger.info(f"Available LLM providers: {available_providers}")
        
    except Exception as e:
        logger.error(f"Failed to initialize LLM providers: {e}")
        raise


async def initialize_state_manager():
    """Initialize state manager."""
    try:
        # Initialize Redis state manager
        redis_manager = RedisStateManager()
        
        # Test connection
        if await redis_manager.test_connection():
            logger.info("Redis state manager connected successfully")
        else:
            logger.warning("Redis state manager connection failed")
        
    except Exception as e:
        logger.error(f"Failed to initialize state manager: {e}")
        # Don't fail the application if state manager fails


async def cleanup_components():
    """Cleanup application components."""
    try:
        # Close Redis connections
        # This would be implemented if we had a global state manager instance
        
        logger.info("Components cleaned up successfully")
        
    except Exception as e:
        logger.error(f"Failed to cleanup components: {e}")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    
    # Setup logging
    setup_logging()
    
    # Setup telemetry
    setup_telemetry()
    
    # Create FastAPI app
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="A robust and modular GenAI application template",
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        lifespan=lifespan,
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=settings.allowed_methods,
        allow_headers=settings.allowed_headers,
    )
    
    # Instrument with OpenTelemetry
    instrument_fastapi(app)
    
    # Include API routes
    app.include_router(api_router, prefix="/api/v1")
    
    # Health check endpoint
    @app.get("/health")
    async def health_check() -> Dict[str, Any]:
        """Health check endpoint."""
        return {
            "status": "healthy",
            "app_name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
        }
    
    # Root endpoint
    @app.get("/")
    async def root() -> Dict[str, Any]:
        """Root endpoint."""
        return {
            "message": f"Welcome to {settings.app_name}",
            "version": settings.app_version,
            "docs": "/docs" if settings.debug else None,
            "health": "/health",
        }
    
    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        """Global exception handler."""
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"}
        )
    
    logger.info(f"FastAPI application created: {settings.app_name} v{settings.app_version}")
    return app


# Create the application instance
app = create_app()


def main():
    """Main entry point for the application."""
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        workers=settings.workers,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main() 