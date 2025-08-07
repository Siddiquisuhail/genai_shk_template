# GenAI Project Template

A robust and modular GenAI application template for rapid development of AI projects. This template provides a comprehensive foundation for building production-ready GenAI applications with FastAPI, multiple LLM providers, state management, and more.

## 🚀 Features

- **FastAPI Modular Development**: Clean, scalable API architecture
- **Multi-LLM Support**: OpenAI and Claude integration with easy extensibility
- **State Management**: Redis-based state management with modular design
- **Prompt Templates**: Jinja2-based template engine for complex prompts
- **Telemetry & Logging**: OpenTelemetry integration with structured logging
- **Agent Framework**: Extensible agent system with tools support
- **Testing**: Comprehensive unit and integration tests
- **Streamlit UI**: Independent web interface for testing
- **Docker Support**: Complete containerization with docker-compose
- **CI/CD Ready**: Production-ready configuration

## 📁 Project Structure

```
genai_project_template/
├── app/                          # Main application code
│   ├── api/                      # FastAPI routes and middleware
│   ├── core/                     # Core configuration and utilities
│   │   ├── config.py            # Application settings
│   │   ├── logging.py           # Logging configuration
│   │   └── telemetry.py         # OpenTelemetry setup
│   ├── llm/                      # LLM provider implementations
│   │   ├── base.py              # Base provider interface
│   │   └── providers/           # Provider implementations
│   ├── models/                   # Pydantic models
│   ├── agents/                   # Agent implementations
│   ├── tools/                    # Tool implementations
│   ├── state/                    # State management
│   ├── prompts/                  # Prompt template engine
│   └── main.py                   # FastAPI application entry point
├── tests/                        # Test suite
│   ├── unit/                     # Unit tests
│   └── integration/              # Integration tests
├── ui/                           # User interfaces
│   └── streamlit/               # Streamlit web interface
├── logs/                         # Application logs
├── config/                       # Configuration files
├── docs/                         # Documentation
├── pyproject.toml               # Project configuration
├── env.example                  # Environment variables template
├── Dockerfile                   # Main application Dockerfile
├── Dockerfile.streamlit         # Streamlit UI Dockerfile
├── docker-compose.yml           # Development environment
└── README.md                    # This file
```

## 🛠️ Installation

### Prerequisites

- Python 3.9+
- Redis (for state management)
- Docker & Docker Compose (optional)

### Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd genai_project_template
   ```

2. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your API keys and configuration
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Access the services**
   - FastAPI: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Streamlit UI: http://localhost:8501
   - Jaeger (tracing): http://localhost:16686

### Local Development

1. **Install dependencies**
   ```bash
   pip install uv
   uv pip install -e .
   ```

2. **Set up environment**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

3. **Start Redis**
   ```bash
   docker run -d -p 6379:6379 redis:7-alpine
   ```

4. **Run the application**
   ```bash
   python -m app.main
   ```

5. **Run Streamlit UI (optional)**
   ```bash
   streamlit run ui/streamlit/app.py
   ```

## 🔧 Configuration

### Environment Variables

Copy `env.example` to `.env` and configure:

```bash
# LLM Providers
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Redis Configuration
REDIS_URL=redis://localhost:6379

# Application Settings
DEBUG=true
LOG_LEVEL=INFO
ENABLE_TELEMETRY=true
```

### Adding New LLM Providers

1. Create a new provider class in `app/llm/providers/`
2. Inherit from `BaseLLMProvider`
3. Implement required methods
4. Register in `app/main.py`

Example:
```python
from app.llm.base import BaseLLMProvider, LLMRequest, LLMResponse

class CustomProvider(BaseLLMProvider):
    async def generate(self, request: LLMRequest) -> LLMResponse:
        # Implementation here
        pass
```

## 📚 API Documentation

### Core Endpoints

- `POST /api/v1/generate` - Generate text with LLM
- `GET /api/v1/providers` - List available providers
- `GET /api/v1/templates` - List prompt templates
- `POST /api/v1/templates/{name}/render` - Render template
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

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/unit/test_llm_providers.py
```

### Test Structure

- `tests/unit/` - Unit tests for individual components
- `tests/integration/` - Integration tests for API endpoints
- `tests/fixtures/` - Test data and fixtures

## 🚀 Deployment

### Docker Deployment

```bash
# Build and run
docker build -t genai-app .
docker run -p 8000:8000 genai-app

# With docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

### Production Configuration

1. Set `ENVIRONMENT=production`
2. Configure production Redis
3. Set up proper logging
4. Configure monitoring
5. Set up SSL/TLS

## 🔍 Monitoring & Observability

### Logging

- Structured JSON logging
- File and console output
- Configurable log levels

### Telemetry

- OpenTelemetry integration
- Distributed tracing
- Performance metrics
- Jaeger UI for visualization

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

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: Create an issue on GitHub
- **Documentation**: Check the `/docs` folder
- **Examples**: See `/examples` for usage examples

## 🔄 Changelog

### v0.1.0
- Initial release
- FastAPI application structure
- OpenAI and Claude providers
- Redis state management
- Prompt template engine
- Streamlit UI
- Docker support
- Comprehensive testing

## 🎯 Roadmap

- [ ] Additional LLM providers (Google, Cohere, etc.)
- [ ] Advanced agent frameworks
- [ ] Vector database integration
- [ ] Advanced prompt management
- [ ] WebSocket support for streaming
- [ ] Authentication and authorization
- [ ] Rate limiting and quotas
- [ ] Advanced monitoring and alerting
- [ ] Kubernetes deployment manifests
- [ ] Multi-language support

---

**Built with ❤️ for the AI community** 