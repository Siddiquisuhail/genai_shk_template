"""
Telemetry configuration for the GenAI application.

This module configures OpenTelemetry for distributed tracing and metrics.
"""

import time
from contextlib import contextmanager
from typing import Any, Dict, Optional

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from app.core.config import settings

# Global tracer
tracer = None


def setup_telemetry():
    """Setup OpenTelemetry telemetry."""
    global tracer
    
    if not settings.enable_telemetry:
        return
    
    # Create resource
    resource = Resource.create({
        "service.name": settings.app_name,
        "service.version": settings.app_version,
        "service.environment": settings.environment,
    })
    
    # Create tracer provider
    provider = TracerProvider(resource=resource)
    
    # Add span processor
    if settings.otel_endpoint:
        otlp_exporter = OTLPSpanExporter(endpoint=settings.otel_endpoint)
        provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
    
    # Set the tracer provider
    trace.set_tracer_provider(provider)
    
    # Get the tracer
    tracer = trace.get_tracer(__name__)


def instrument_fastapi(app):
    """Instrument FastAPI with OpenTelemetry."""
    if settings.enable_telemetry:
        FastAPIInstrumentor.instrument_app(app)


@contextmanager
def trace_span(name: str, attributes: Optional[Dict[str, Any]] = None):
    """Context manager for creating spans."""
    if not tracer:
        yield
        return
    
    with tracer.start_as_current_span(name, attributes=attributes or {}) as span:
        try:
            yield span
        except Exception as e:
            span.record_exception(e)
            span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
            raise


@contextmanager
def measure_time(operation: str):
    """Context manager for measuring operation time."""
    start_time = time.time()
    try:
        yield
    finally:
        duration = time.time() - start_time
        if tracer:
            with tracer.start_as_current_span(f"{operation}.duration") as span:
                span.set_attribute("operation", operation)
                span.set_attribute("duration", duration)


def trace_llm_request(provider: str, model: str, **kwargs):
    """Create span for LLM request."""
    if not tracer:
        return
    
    with tracer.start_as_current_span("llm.request") as span:
        span.set_attribute("llm.provider", provider)
        span.set_attribute("llm.model", model)
        for key, value in kwargs.items():
            span.set_attribute(f"llm.{key}", str(value))


def add_span_attribute(key: str, value: Any):
    """Add attribute to current span."""
    if tracer:
        current_span = trace.get_current_span()
        if current_span:
            current_span.set_attribute(key, str(value))


def add_span_event(name: str, attributes: Optional[Dict[str, Any]] = None):
    """Add event to current span."""
    if tracer:
        current_span = trace.get_current_span()
        if current_span:
            current_span.add_event(name, attributes or {}) 