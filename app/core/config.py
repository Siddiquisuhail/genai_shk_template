"""
Application configuration settings.

This module defines all application configuration using Pydantic Settings.
"""

from typing import List, Optional
from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # Application Configuration
    app_name: str = Field(default="GenAI Project Template", description="Application name")
    app_version: str = Field(default="0.1.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    environment: str = Field(default="development", description="Environment")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    workers: int = Field(default=1, description="Number of workers")
    reload: bool = Field(default=True, description="Auto-reload on changes")
    
    # CORS Configuration
    allowed_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8501"],
        description="Allowed CORS origins"
    )
    allowed_methods: List[str] = Field(
        default=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        description="Allowed HTTP methods"
    )
    allowed_headers: List[str] = Field(
        default=["*"],
        description="Allowed HTTP headers"
    )
    
    # Logging Configuration
    log_level: str = Field(default="INFO", description="Log level")
    log_format: str = Field(default="json", description="Log format")
    log_file: Optional[str] = Field(default="logs/app.log", description="Log file path")
    
    # Telemetry Configuration
    enable_telemetry: bool = Field(default=True, description="Enable telemetry")
    otel_endpoint: Optional[str] = Field(default=None, description="OpenTelemetry endpoint")
    
    # LLM Provider Configuration
    default_llm_provider: str = Field(default="openai", description="Default LLM provider")
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    openai_model: str = Field(default="gpt-4", description="OpenAI model")
    openai_max_tokens: int = Field(default=4096, description="OpenAI max tokens")
    openai_temperature: float = Field(default=0.7, description="OpenAI temperature")
    
    # Anthropic Configuration
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    anthropic_model: str = Field(default="claude-3-sonnet-20240229", description="Anthropic model")
    anthropic_max_tokens: int = Field(default=4096, description="Anthropic max tokens")
    anthropic_temperature: float = Field(default=0.7, description="Anthropic temperature")
    
    # Redis Configuration
    redis_url: str = Field(default="redis://localhost:6379", description="Redis URL")
    redis_db: int = Field(default=0, description="Redis database number")
    
    # Prompt Templates Configuration
    prompt_templates_path: str = Field(
        default="app/prompts/templates",
        description="Path to prompt templates"
    )
    
    # Agent Configuration
    agent_timeout: int = Field(default=300, description="Agent execution timeout")
    max_concurrent_agents: int = Field(default=10, description="Max concurrent agents")
    
    # Tool Configuration
    tool_timeout: int = Field(default=60, description="Tool execution timeout")
    max_concurrent_tools: int = Field(default=20, description="Max concurrent tools")
    
    # Security Configuration
    secret_key: str = Field(default="your-secret-key-here", description="Secret key")
    
    @validator("log_level")
    def validate_log_level(cls, v):
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()
    
    @validator("environment")
    def validate_environment(cls, v):
        """Validate environment."""
        valid_environments = ["development", "staging", "production"]
        if v.lower() not in valid_environments:
            raise ValueError(f"Environment must be one of {valid_environments}")
        return v.lower()
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings() 