"""
Logging configuration for the GenAI application.

This module configures structured logging using structlog.
"""

import logging
import sys
from pathlib import Path
from typing import Optional

import structlog
from structlog.stdlib import LoggerFactory

from app.core.config import settings


def setup_logging():
    """Setup structured logging."""
    
    # Create logs directory if it doesn't exist
    log_file = Path(settings.log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer() if settings.log_format == "json" else structlog.dev.ConsoleRenderer(),
        ],
        context_class=dict,
        logger_factory=LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level),
    )
    
    # Add file handler if log file is specified
    if settings.log_file:
        file_handler = logging.FileHandler(settings.log_file)
        file_handler.setLevel(getattr(logging, settings.log_level))
        
        # Get the root logger and add the file handler
        root_logger = logging.getLogger()
        root_logger.addHandler(file_handler)


def get_logger(name: str) -> structlog.BoundLogger:
    """Get a structured logger instance."""
    return structlog.get_logger(name)


def log_llm_request(provider: str, model: str, prompt: str, **kwargs):
    """Log LLM request."""
    logger = get_logger("llm.request")
    logger.info(
        "LLM request",
        provider=provider,
        model=model,
        prompt_length=len(prompt),
        **kwargs
    )


def log_llm_response(provider: str, model: str, response: str, usage: Optional[dict] = None, **kwargs):
    """Log LLM response."""
    logger = get_logger("llm.response")
    logger.info(
        "LLM response",
        provider=provider,
        model=model,
        response_length=len(response),
        usage=usage,
        **kwargs
    )


def log_error(error: Exception, context: Optional[dict] = None):
    """Log error with context."""
    logger = get_logger("error")
    logger.error(
        "Application error",
        error_type=type(error).__name__,
        error_message=str(error),
        context=context or {},
        exc_info=True
    )


def log_performance(operation: str, duration: float, **kwargs):
    """Log performance metrics."""
    logger = get_logger("performance")
    logger.info(
        "Performance metric",
        operation=operation,
        duration=duration,
        **kwargs
    ) 