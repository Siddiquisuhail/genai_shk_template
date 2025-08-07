# GenAI Project Template - Usage Guide

## 🎯 **How to Use This Template for Your Projects**

This guide explains how to effectively use this GenAI Project Template as a starting point for your own projects.

## 📋 **Step-by-Step Usage Process**

### 1. **Template Setup**

```bash
# Clone the template
git clone <your-template-repo>
cd genai_project_template

# Copy environment template
cp env.example .env

# Edit environment variables
nano .env
```

### 2. **Customize for Your Project**

#### A. **Update Project Metadata**
```toml
# In pyproject.toml
[tool.poetry]
name = "your-project-name"
version = "0.1.0"
description = "Your project description"
authors = ["Your Name <your.email@example.com>"]
```

#### B. **Configure Environment Variables**
```bash
# In .env file
APP_NAME=Your AI Application
APP_VERSION=1.0.0
ENVIRONMENT=development

# Add your API keys
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
```

#### C. **Customize Application Settings**
```python
# In app/core/config.py - Add your custom settings
class Settings(BaseSettings):
    # Your custom settings here
    CUSTOM_FEATURE_ENABLED: bool = True
    CUSTOM_API_ENDPOINT: str = "https://api.example.com"
```

### 3. **Add Your Custom Components**

#### A. **Adding a New LLM Provider**

```python
# Create app/llm/providers/custom_provider.py
from app.llm.base import BaseLLMProvider, LLMRequest, LLMResponse

class CustomProvider(BaseLLMProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = CustomClient(api_key)
    
    async def generate(self, request: LLMRequest) -> LLMResponse:
        # Your implementation here
        response = await self.client.generate(
            prompt=request.prompt,
            model=request.model,
            max_tokens=request.max_tokens
        )
        return LLMResponse(
            content=response.text,
            model=request.model,
            provider="custom"
        )
    
    def get_available_models(self) -> List[str]:
        return ["custom-model-1", "custom-model-2"]
    
    def is_available(self) -> bool:
        return True

# Register in app/llm/manager.py
def _initialize_providers(self) -> None:
    if settings.custom_api_key:
        custom_provider = CustomProvider(settings.custom_api_key)
        self._providers["custom"] = custom_provider
```

#### B. **Adding a Custom Agent**

```python
# Create app/agents/implementations/custom_agent.py
from app.agents.base import BaseAgent
from app.utils import generate_text, set_state, get_state

class CustomAgent(BaseAgent):
    def __init__(self, name: str = "custom_agent"):
        super().__init__(name, "Custom AI Agent for specific tasks")
    
    async def execute(self, input_data: Dict[str, Any], **kwargs: Any) -> Dict[str, Any]:
        # Your agent logic here
        user_input = input_data.get("user_input")
        
        # Use LLM to process
        response = await generate_text(
            prompt=f"Process this input: {user_input}",
            provider="openai"
        )
        
        # Store state
        await set_state(f"agent_session_{self.name}", {
            "input": user_input,
            "response": response.content,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return {
            "result": response.content,
            "status": "success",
            "agent": self.name
        }
    
    def get_capabilities(self) -> List[str]:
        return ["custom_processing", "state_management"]
    
    def get_required_inputs(self) -> List[str]:
        return ["user_input"]

# Register the agent
from app.agents.base import agent_registry
agent_registry.register("custom_agent", CustomAgent())
```

#### C. **Adding a Custom Tool**

```python
# Create app/tools/implementations/custom_tool.py
from app.tools.base import BaseTool

class CustomTool(BaseTool):
    def __init__(self, name: str = "custom_tool"):
        super().__init__(name, "Custom tool for specific operations")
    
    async def execute(self, parameters: Dict[str, Any], **kwargs: Any) -> Dict[str, Any]:
        # Your tool logic here
        input_data = parameters.get("input_data")
        operation = parameters.get("operation", "default")
        
        # Process the data
        result = self._process_data(input_data, operation)
        
        return {
            "result": result,
            "operation": operation,
            "status": "success"
        }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "input_data": {"type": "string", "description": "Input data to process"},
                "operation": {"type": "string", "enum": ["default", "advanced"], "default": "default"}
            },
            "required": ["input_data"]
        }
    
    def get_capabilities(self) -> List[str]:
        return ["data_processing", "custom_operations"]
    
    def _process_data(self, data: str, operation: str) -> str:
        # Your processing logic here
        if operation == "advanced":
            return f"Advanced processing of: {data}"
        return f"Default processing of: {data}"

# Register the tool
from app.tools.base import tool_registry
tool_registry.register("custom_tool", CustomTool())
```

#### D. **Creating Custom Prompt Templates**

```jinja2
# Create app/prompts/templates/custom_task.j2
# Custom Task Template
# This template is used for your specific AI task

You are a {{ role }} with expertise in {{ domain }}.

{% if context %}
Context Information:
{{ context }}
{% endif %}

{% if user_input %}
User Request: {{ user_input }}
{% endif %}

{% if constraints %}
Constraints:
{% for constraint in constraints %}
- {{ constraint }}
{% endfor %}
{% endif %}

{% if examples %}
Examples:
{% for example in examples %}
{{ example }}
{% endfor %}
{% endif %}

Please provide a response that is:
- {{ tone }}
- {{ style }}
- Focused on {{ domain }}

Your response should be comprehensive and actionable.
```

### 4. **Extending the API**

#### A. **Adding Custom Endpoints**

```python
# In app/api/routes.py - Add your custom endpoints
@router.post("/custom/process")
async def custom_process(request: CustomProcessRequest) -> CustomProcessResponse:
    """Custom processing endpoint."""
    with trace_span("api.custom_process"):
        try:
            # Your custom logic here
            result = await custom_agent.execute({
                "user_input": request.input_data,
                "options": request.options
            })
            
            return CustomProcessResponse(
                result=result["result"],
                status="success",
                metadata=result.get("metadata", {})
            )
            
        except Exception as e:
            logger.error(f"Custom processing failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))
```

#### B. **Adding Custom Models**

```python
# In app/models/requests.py
class CustomProcessRequest(BaseModel):
    input_data: str = Field(..., description="Input data to process")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Processing options")

# In app/models/responses.py
class CustomProcessResponse(BaseModel):
    result: str = Field(..., description="Processing result")
    status: str = Field(..., description="Processing status")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")
```

### 5. **Customizing the UI**

#### A. **Streamlit UI Customization**

```python
# In ui/streamlit/app.py - Add your custom UI components
def custom_processing_section():
    st.header("Custom Processing")
    
    user_input = st.text_area("Enter your input:")
    options = st.multiselect("Select options:", ["option1", "option2", "option3"])
    
    if st.button("Process"):
        if user_input:
            with st.spinner("Processing..."):
                response = requests.post(
                    "http://localhost:8000/api/v1/custom/process",
                    json={
                        "input_data": user_input,
                        "options": options
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.success("Processing completed!")
                    st.write("Result:", result["result"])
                else:
                    st.error("Processing failed!")
```

## 🔧 **Configuration Best Practices**

### 1. **Environment-Specific Configuration**

```python
# In app/core/config.py
class Settings(BaseSettings):
    # Development settings
    if ENVIRONMENT == "development":
        DEBUG: bool = True
        LOG_LEVEL: str = "DEBUG"
        ENABLE_TELEMETRY: bool = False
    
    # Production settings
    elif ENVIRONMENT == "production":
        DEBUG: bool = False
        LOG_LEVEL: str = "INFO"
        ENABLE_TELEMETRY: bool = True
```

### 2. **Feature Flags**

```python
# In app/core/config.py
class Settings(BaseSettings):
    # Feature flags
    ENABLE_CUSTOM_FEATURE: bool = True
    ENABLE_EXPERIMENTAL_AGENTS: bool = False
    ENABLE_ADVANCED_TOOLS: bool = True
```

### 3. **Security Configuration**

```python
# In app/core/config.py
class Settings(BaseSettings):
    # Security settings
    SECRET_KEY: str = Field(..., description="Secret key for security")
    ALLOWED_HOSTS: List[str] = Field(default=["localhost", "127.0.0.1"])
    CORS_ORIGINS: List[str] = Field(default=["http://localhost:3000"])
```

## 🚀 **Deployment Customization**

### 1. **Production Dockerfile**

```dockerfile
# Customize Dockerfile for your needs
FROM python:3.11-slim

# Add your custom dependencies
RUN apt-get update && apt-get install -y \
    your-custom-package \
    && rm -rf /var/lib/apt/lists/*

# Copy your application
COPY . /app
WORKDIR /app

# Install dependencies
RUN pip install -r requirements.txt

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose your custom port
EXPOSE 8000

# Start your application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. **Custom Docker Compose**

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  genai-app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=production
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
    volumes:
      - ./logs:/app/logs
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  redis_data:
```

## 📊 **Monitoring and Observability**

### 1. **Custom Logging**

```python
# In app/core/logging.py - Add custom loggers
def get_custom_logger(name: str) -> structlog.BoundLogger:
    """Get a custom logger for specific functionality."""
    return structlog.get_logger(name).bind(
        component="custom_feature",
        version=settings.app_version
    )

# Usage in your code
custom_logger = get_custom_logger(__name__)
custom_logger.info("Custom feature executed", user_id="123", action="process")
```

### 2. **Custom Metrics**

```python
# In app/core/telemetry.py - Add custom metrics
from opentelemetry import metrics

meter = metrics.get_meter(__name__)
custom_counter = meter.create_counter("custom_operations_total")
custom_histogram = meter.create_histogram("custom_operation_duration")

# Usage in your code
def custom_operation():
    start_time = time.time()
    try:
        # Your operation here
        result = perform_operation()
        custom_counter.add(1, {"status": "success"})
        return result
    except Exception as e:
        custom_counter.add(1, {"status": "error"})
        raise
    finally:
        duration = time.time() - start_time
        custom_histogram.record(duration, {"operation": "custom"})
```

## 🧪 **Testing Your Custom Components**

### 1. **Unit Tests for Custom Components**

```python
# tests/unit/test_custom_components.py
import unittest
from unittest.mock import patch, AsyncMock
from app.agents.implementations.custom_agent import CustomAgent
from app.tools.implementations.custom_tool import CustomTool

class TestCustomAgent(unittest.TestCase):
    def setUp(self):
        self.agent = CustomAgent()
    
    @patch('app.utils.generate_text')
    async def test_execute_success(self, mock_generate):
        mock_generate.return_value = AsyncMock(content="Test response")
        
        result = await self.agent.execute({"user_input": "test input"})
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["result"], "Test response")

class TestCustomTool(unittest.TestCase):
    def setUp(self):
        self.tool = CustomTool()
    
    async def test_execute_success(self):
        result = await self.tool.execute({"input_data": "test data"})
        
        self.assertEqual(result["status"], "success")
        self.assertIn("result", result)
```

### 2. **Integration Tests**

```python
# tests/integration/test_custom_api.py
import unittest
from fastapi.testclient import TestClient
from app.main import app

class TestCustomAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    
    def test_custom_process_endpoint(self):
        response = self.client.post("/api/v1/custom/process", json={
            "input_data": "test input",
            "options": ["option1"]
        })
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
```

## 📈 **Performance Optimization**

### 1. **Caching Strategies**

```python
# In app/utils/cache_utils.py
import asyncio
from typing import Any, Optional
import json

class CacheManager:
    def __init__(self):
        self._cache = {}
        self._locks = {}
    
    async def get_or_set(self, key: str, getter_func, ttl: int = 300) -> Any:
        """Get from cache or set if not exists."""
        if key in self._cache:
            return self._cache[key]
        
        # Use lock to prevent multiple simultaneous calls
        if key not in self._locks:
            self._locks[key] = asyncio.Lock()
        
        async with self._locks[key]:
            # Double-check after acquiring lock
            if key in self._cache:
                return self._cache[key]
            
            # Get fresh data
            result = await getter_func()
            self._cache[key] = result
            
            # Schedule cleanup
            asyncio.create_task(self._cleanup_after(key, ttl))
            
            return result
    
    async def _cleanup_after(self, key: str, ttl: int):
        """Remove key after TTL."""
        await asyncio.sleep(ttl)
        self._cache.pop(key, None)
        self._locks.pop(key, None)

# Global cache instance
cache_manager = CacheManager()
```

### 2. **Async Optimization**

```python
# Example of optimized async operations
async def optimized_batch_processing(items: List[str]) -> List[str]:
    """Process items in batches for better performance."""
    batch_size = 10
    results = []
    
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        
        # Process batch concurrently
        batch_tasks = [
            process_single_item(item) 
            for item in batch
        ]
        
        batch_results = await asyncio.gather(*batch_tasks)
        results.extend(batch_results)
    
    return results
```

## 🎯 **Best Practices Summary**

### 1. **Code Organization**
- Keep custom components in appropriate directories
- Use consistent naming conventions
- Follow the existing patterns in the template

### 2. **Error Handling**
- Always handle exceptions gracefully
- Log errors with appropriate context
- Return meaningful error responses

### 3. **Configuration Management**
- Use environment variables for configuration
- Provide sensible defaults
- Validate configuration on startup

### 4. **Testing**
- Write tests for all custom components
- Use mocking for external dependencies
- Maintain good test coverage

### 5. **Documentation**
- Document your custom components
- Update API documentation
- Provide usage examples

## 🚀 **Next Steps**

1. **Start Small** - Begin with basic customizations
2. **Iterate** - Add features incrementally
3. **Test** - Ensure everything works as expected
4. **Deploy** - Use the provided deployment tools
5. **Monitor** - Use the built-in observability features

This template provides a solid foundation that you can build upon for any GenAI project. The modular architecture makes it easy to add new features while maintaining code quality and performance. 