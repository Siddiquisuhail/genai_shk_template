# GenAI Project Template - Setup Guide

This guide provides detailed instructions for setting up and using the GenAI Project Template for your own projects.

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.9+** - The template requires Python 3.9 or higher
- **Docker & Docker Compose** - For containerized development and deployment
- **Redis** - For state management (can be run via Docker)
- **Git** - For version control

## 🚀 Quick Start

### 1. Clone the Template

```bash
git clone <your-repo-url>
cd genai_project_template
```

### 2. Environment Setup

```bash
# Copy the environment template
cp env.example .env

# Edit the environment file with your configuration
nano .env
```

### 3. Install Dependencies

#### Option A: Using Poetry (Recommended)

```bash
# Install Poetry if you haven't already
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate the virtual environment
poetry shell
```

#### Option B: Using pip

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Start Services

#### Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps
```

#### Manual Setup

```bash
# Start Redis
docker run -d -p 6379:6379 redis:7-alpine

# Start the FastAPI application
python -m app.main

# Start Streamlit UI (optional)
streamlit run ui/streamlit/app.py
```

### 5. Verify Installation

- **FastAPI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Streamlit UI**: http://localhost:8501
- **Health Check**: http://localhost:8000/health

## 🔧 Configuration

### Environment Variables

The following environment variables can be configured in your `.env` file:

#### Application Configuration
```bash
APP_NAME=Your GenAI App
APP_VERSION=1.0.0
DEBUG=true
ENVIRONMENT=development
```

#### Server Configuration
```bash
HOST=0.0.0.0
PORT=8000
WORKERS=1
RELOAD=true
```

#### LLM Provider Configuration
```bash
# OpenAI
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
OPENAI_MAX_TOKENS=4096
OPENAI_TEMPERATURE=0.7

# Anthropic/Claude
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ANTHROPIC_MODEL=claude-3-sonnet-20240229
ANTHROPIC_MAX_TOKENS=4096
ANTHROPIC_TEMPERATURE=0.7

# Default provider
DEFAULT_LLM_PROVIDER=openai
```

#### State Management
```bash
REDIS_URL=redis://localhost:6379
REDIS_DB=0
```

#### Logging and Telemetry
```bash
LOG_LEVEL=INFO
LOG_FORMAT=json
ENABLE_TELEMETRY=true
OTEL_ENDPOINT=http://localhost:4317
```

## 📁 Project Structure

```
genai_project_template/
├── app/                          # Main application code
│   ├── api/                      # FastAPI routes and middleware
│   │   ├── __init__.py
│   │   └── routes.py             # API endpoints
│   ├── core/                     # Core configuration and utilities
│   │   ├── __init__.py
│   │   ├── config.py            # Application settings
│   │   ├── logging.py           # Logging configuration
│   │   └── telemetry.py         # OpenTelemetry setup
│   ├── llm/                      # LLM provider implementations
│   │   ├── __init__.py
│   │   ├── base.py              # Base provider interface
│   │   ├── manager.py           # LLM manager
│   │   └── providers/           # Provider implementations
│   │       ├── __init__.py
│   │       ├── openai_provider.py
│   │       └── anthropic_provider.py
│   ├── state/                    # State management
│   │   ├── __init__.py
│   │   ├── base.py              # Base state interface
│   │   └── implementations/     # State implementations
│   │       ├── __init__.py
│   │       └── redis_state.py
│   ├── prompts/                  # Prompt template engine
│   │   ├── __init__.py
│   │   └── engines.py           # Jinja2 template engine
│   ├── __init__.py
│   └── main.py                   # FastAPI application entry point
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── unit/                     # Unit tests
│   │   └── test_llm_providers.py
│   └── integration/              # Integration tests
│       └── test_api.py
├── ui/                           # User interfaces
│   ├── __init__.py
│   └── streamlit/               # Streamlit web interface
│       ├── __init__.py
│       └── app.py
├── logs/                         # Application logs
├── config/                       # Configuration files
├── docs/                         # Documentation
├── pyproject.toml               # Project configuration (Poetry)
├── requirements.txt             # Python dependencies
├── requirements-dev.txt         # Development dependencies
├── env.example                  # Environment variables template
├── .gitignore                   # Git ignore rules
├── Dockerfile                   # Main application Dockerfile
├── Dockerfile.streamlit         # Streamlit UI Dockerfile
├── docker-compose.yml           # Development environment
└── README.md                    # Project documentation
```

## 🛠️ Development Workflow

### 1. Adding New LLM Providers

1. Create a new provider class in `app/llm/providers/`
2. Inherit from `BaseLLMProvider`
3. Implement required methods
4. Register in `app/llm/manager.py`

Example:
```python
from app.llm.base import BaseLLMProvider, LLMRequest, LLMResponse

class CustomProvider(BaseLLMProvider):
    async def generate(self, request: LLMRequest) -> LLMResponse:
        # Implementation here
        pass
    
    def get_available_models(self) -> List[str]:
        return ["custom-model-1", "custom-model-2"]
    
    def is_available(self) -> bool:
        return True
```

### 2. Creating Prompt Templates

1. Create a new `.j2` file in `app/prompts/templates/`
2. Use Jinja2 syntax for variables
3. Add a comment header describing the template

Example:
```jinja2
# Custom Template
# This template is used for custom tasks

You are a {{ role }} with expertise in {{ expertise }}.

User input: {{ user_input }}

Please provide a response that is {{ tone }} and {{ style }}.
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/unit/test_llm_providers.py

# Run integration tests
pytest tests/integration/
```

### Test Structure

- `tests/unit/` - Unit tests for individual components
- `tests/integration/` - Integration tests for API endpoints
- `tests/fixtures/` - Test data and fixtures (create as needed)

## 🚀 Deployment

### Docker Deployment

```bash
# Build the application
docker build -t genai-app .

# Run the application
docker run -p 8000:8000 genai-app

# Using docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

### Production Configuration

1. Set `ENVIRONMENT=production`
2. Configure production Redis
3. Set up proper logging
4. Configure monitoring
5. Set up SSL/TLS
6. Configure environment-specific settings

## 📚 API Documentation

### Core Endpoints

- `POST /api/v1/generate` - Generate text with LLM
- `GET /api/v1/providers` - List available providers
- `GET /api/v1/providers/{name}` - Get provider information
- `GET /api/v1/templates` - List prompt templates
- `GET /api/v1/templates/{name}` - Get template information
- `POST /api/v1/templates/{name}/render` - Render template
- `POST /api/v1/templates` - Create new template
- `DELETE /api/v1/templates/{name}` - Delete template
- `GET /api/v1/status` - System status

### Example Usage

```python
import requests

# Generate text
response = requests.post("http://localhost:8000/api/v1/generate", json={
    "prompt": "Hello, how are you?",
    "provider": "openai",
    "model": "gpt-4",
    "max_tokens": 100,
    "temperature": 0.7
})

print(response.json())
```

## 🔍 Monitoring & Observability

### Logging

- Structured JSON logging
- File and console output
- Configurable log levels
- Log files stored in `logs/` directory

### Telemetry

- OpenTelemetry integration
- Distributed tracing
- Performance metrics
- Jaeger UI for visualization (http://localhost:16686)

### Health Checks

- `/health` endpoint for health monitoring
- Redis connection status
- LLM provider availability

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

### Development Guidelines

- Follow PEP 8 style guide
- Add type hints
- Write comprehensive tests
- Update documentation
- Use conventional commits

## 🆘 Troubleshooting

### Common Issues

1. **Redis Connection Failed**
   - Ensure Redis is running: `docker run -d -p 6379:6379 redis:7-alpine`
   - Check Redis URL in `.env` file

2. **LLM Provider Not Available**
   - Verify API keys are set in `.env`
   - Check provider configuration
   - Test provider connection

3. **Template Not Found**
   - Ensure template file exists in `app/prompts/templates/`
   - Check template name spelling
   - Verify file permissions

4. **Import Errors**
   - Ensure virtual environment is activated
   - Install all dependencies: `poetry install` or `pip install -r requirements.txt`
   - Check Python version (3.9+)

### Getting Help

- Check the logs in `logs/` directory
- Review the API documentation at `/docs`
- Check the health endpoint: `/health`
- Review the system status: `/api/v1/status`

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details. 