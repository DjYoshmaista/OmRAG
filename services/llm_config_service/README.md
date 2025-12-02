# LLM Config Service

**Port**: 8014
**Tier**: Infrastructure
**Status**: ✓ FUNCTIONAL (Week 1 implementation)
**Mock Integration**: ⚠ Mock clients for Meta-Planner (will be real in Week 8)

Centralized LLM provider configuration and model selection service for O-RAG. Manages provider registry (OpenAI, Anthropic, local models), user configurations, and LLM testing.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [API Endpoints](#api-endpoints)
- [Data Models](#data-models)
- [Configuration](#configuration)
- [Deployment](#deployment)
- [Testing](#testing)
- [Monitoring](#monitoring)
- [Integration](#integration)
- [Development](#development)

## Overview

The LLM Config Service provides a centralized way to:
- Register and manage LLM providers (OpenAI, Anthropic, local models)
- Catalog available models per provider with pricing and capabilities
- Store and retrieve user-specific LLM configurations
- Test LLM configurations with sample prompts
- Encrypt API keys at rest
- Track configuration changes and usage metrics

## Features

### Core Functionality ✓

- **Provider Registry**: Built-in catalog of LLM providers
  - OpenAI (GPT-4, GPT-4 Turbo, GPT-3.5 Turbo)
  - Anthropic (Claude 3 Opus, Sonnet, Haiku)
  - Local/Self-hosted (Llama 2, Mistral)

- **Model Catalog**: Detailed model specifications
  - Context window sizes
  - Max output tokens
  - Streaming support
  - Function calling support
  - Cost per 1k tokens (input/output)

- **Configuration Management**:
  - Save/retrieve user configurations
  - Parameter validation (temperature, top_p, max_tokens, etc.)
  - Custom endpoints for local models
  - Configuration metadata
  - Active/inactive status

- **API Key Security**:
  - Fernet encryption for API keys at rest
  - Redis-backed storage with separate DB
  - Environment-based encryption key management

- **Testing Endpoint** (Mock in Week 1-7):
  - Test configurations with sample prompts
  - Latency measurement
  - Token usage estimation
  - Cost calculation

### Mock Integration Layer ⚠

- **MockMetaPlannerClient**: Simulates Meta-Planner notifications
  - Will be replaced with real httpx client in Week 8
  - Notifies planner of configuration changes
  - Clear mock warnings in logs

## Architecture

```
┌─────────────────────────────────────────────────────┐
│            LLM Config Service (8014)                │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐  ┌─────────────┐  ┌───────────┐ │
│  │   FastAPI    │→ │ LLMManager  │→ │   Redis   │ │
│  │   Server     │  │  Business   │  │  Storage  │ │
│  │  (7 routes)  │  │   Logic     │  │  (DB 6)   │ │
│  └──────────────┘  └─────────────┘  └───────────┘ │
│         ↓                 ↓                         │
│  ┌──────────────┐  ┌─────────────┐                 │
│  │  Prometheus  │  │    Mock     │ ⚠               │
│  │   Metrics    │  │   Clients   │ (Week 8: Real) │
│  └──────────────┘  └─────────────┘                 │
│                                                     │
└─────────────────────────────────────────────────────┘
         │                       │
         ↓                       ↓
  [Meta-Planner]          [Future Services]
  Notification (Mock)     LLM Config Client
```

## API Endpoints

### Health & Monitoring

#### `GET /health`

Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "service": "llm-config-service",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z",
  "dependencies": {
    "redis": "healthy"
  }
}
```

#### `GET /metrics`

Prometheus metrics endpoint.

**Metrics Exposed**:
- `llm_config_requests_total` - Total HTTP requests (by method, endpoint, status)
- `llm_config_changes_total` - Configuration changes (by user, provider, model)
- `llm_config_test_latency_seconds` - Test endpoint latency histogram
- `llm_providers_total` - Available providers gauge
- `llm_models_total` - Available models gauge

### Provider Management

#### `GET /api/v1/llm/providers`

List all available LLM providers.

**Response**:
```json
[
  {
    "provider_id": "openai",
    "name": "OpenAI",
    "description": "OpenAI GPT models",
    "requires_api_key": true,
    "supported_features": ["streaming", "function_calling", "vision"],
    "status": "active"
  },
  {
    "provider_id": "anthropic",
    "name": "Anthropic",
    "description": "Anthropic Claude models",
    "requires_api_key": true,
    "supported_features": ["streaming", "function_calling", "vision"],
    "status": "active"
  },
  {
    "provider_id": "local",
    "name": "Local/Self-Hosted",
    "description": "Self-hosted models (Ollama, vLLM, etc.)",
    "requires_api_key": false,
    "supported_features": ["streaming"],
    "status": "active"
  }
]
```

#### `GET /api/v1/llm/providers/{provider_id}/models`

List all models for a specific provider.

**Parameters**:
- `provider_id` (path): Provider identifier (e.g., "openai", "anthropic")

**Response**:
```json
[
  {
    "model_id": "gpt-4",
    "provider_id": "openai",
    "name": "GPT-4",
    "description": "Most capable GPT-4 model",
    "context_window": 8192,
    "max_output_tokens": 4096,
    "supports_streaming": true,
    "supports_function_calling": true,
    "cost_per_1k_input_tokens": 0.03,
    "cost_per_1k_output_tokens": 0.06,
    "status": "active"
  },
  {
    "model_id": "gpt-4-turbo",
    "provider_id": "openai",
    "name": "GPT-4 Turbo",
    "description": "Faster GPT-4 with larger context",
    "context_window": 128000,
    "max_output_tokens": 4096,
    "supports_streaming": true,
    "supports_function_calling": true,
    "cost_per_1k_input_tokens": 0.01,
    "cost_per_1k_output_tokens": 0.03,
    "status": "active"
  }
]
```

### Configuration Management

#### `GET /api/v1/llm/config?user_id={user_id}`

Get user's LLM configuration.

**Parameters**:
- `user_id` (query): User identifier

**Response**:
```json
{
  "config_id": "config_user123_1705320000.0",
  "user_id": "user123",
  "provider_id": "openai",
  "model_id": "gpt-4",
  "api_key": "sk-...",
  "parameters": {
    "temperature": 0.7,
    "top_p": 0.9,
    "max_tokens": 2048,
    "frequency_penalty": 0.0,
    "presence_penalty": 0.0,
    "stop_sequences": []
  },
  "custom_endpoint": null,
  "metadata": {},
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:00:00Z",
  "is_active": true
}
```

**Error Responses**:
- `404 Not Found`: No configuration found for user

#### `POST /api/v1/llm/config`

Save or update user's LLM configuration.

**Request Body**:
```json
{
  "user_id": "user123",
  "provider_id": "openai",
  "model_id": "gpt-4",
  "api_key": "sk-test-key",
  "parameters": {
    "temperature": 0.7,
    "top_p": 0.9,
    "max_tokens": 2048,
    "frequency_penalty": 0.0,
    "presence_penalty": 0.0,
    "stop_sequences": ["END"]
  },
  "metadata": {
    "purpose": "customer_support",
    "team": "support"
  }
}
```

**Validation**:
- Provider must exist in registry
- Model must be available for provider
- Temperature: 0.0 - 2.0
- Top_p: 0.0 - 1.0
- Max_tokens: 1 - 100000
- Frequency/presence penalty: -2.0 - 2.0
- Max 4 stop sequences

**Response**:
```json
{
  "config_id": "config_user123_1705320000.0",
  "user_id": "user123",
  "provider_id": "openai",
  "model_id": "gpt-4",
  "parameters": {...},
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:00:00Z",
  "is_active": true
}
```

**Error Responses**:
- `400 Bad Request`: Invalid provider, model, or parameters
- `500 Internal Server Error`: Storage failure

### Testing

#### `POST /api/v1/llm/test`

Test an LLM configuration with a sample prompt.

⚠ **Mock Implementation (Week 1-7)**: Returns simulated response. Real LLM API calls will be implemented in Week 8.

**Request Body**:
```json
{
  "config": {
    "user_id": "user123",
    "provider_id": "openai",
    "model_id": "gpt-4",
    "parameters": {
      "temperature": 0.7
    }
  },
  "prompt": "Hello, how are you?"
}
```

**Response**:
```json
{
  "success": true,
  "response_text": "MOCK RESPONSE: This is a simulated response from gpt-4. In Week 8, this will call the actual LLM API.",
  "error": null,
  "latency_ms": 150.5,
  "tokens_used": 50,
  "cost_usd": 0.0015
}
```

**Error Response**:
```json
{
  "success": false,
  "response_text": null,
  "error": "API key invalid",
  "latency_ms": 10.0,
  "tokens_used": null,
  "cost_usd": null
}
```

## Data Models

### LLMConfigParameters

```python
{
  "temperature": float,        # 0.0 - 2.0, default 0.7
  "top_p": float,              # 0.0 - 1.0, default 1.0
  "max_tokens": int,           # 1 - 100000, default 2048
  "frequency_penalty": float,  # -2.0 - 2.0, default 0.0
  "presence_penalty": float,   # -2.0 - 2.0, default 0.0
  "stop_sequences": [str]      # Max 4 sequences
}
```

## Configuration

### Environment Variables

```bash
# Service Configuration
HOST=0.0.0.0
PORT=8014

# Redis Configuration
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_LLM_CONFIG_DB=6
REDIS_PASSWORD=
REDIS_MAX_CONNECTIONS=50

# Security
ENCRYPT_API_KEYS=true
ENCRYPTION_KEY=<fernet-key>  # Optional: if not set, service will generate and persist a key

# LLM Provider API Keys (Optional)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Logging
LOG_LEVEL=INFO

# Monitoring
ENABLE_METRICS=true
METRICS_PORT=9014

# Features
ENABLE_TEST_ENDPOINT=true
ENABLE_MOCK_CLIENTS=true  # Set to false in Week 8+

# Service Communication
META_PLANNER_HOST=meta-planner-service
META_PLANNER_PORT=8010
```

### Auto-Generated Encryption Keys

If `ENCRYPT_API_KEYS` is true and `ENCRYPTION_KEY` is not provided in the environment:
1. The service checks for a persistent `secret.key` file.
2. If not found, it generates a secure Fernet key.
3. The key is saved to `secret.key` (persisted via Docker volume) and used.

### Generating Encryption Key Manually

```python
from cryptography.fernet import Fernet
key = Fernet.generate_key()
print(key.decode())
```

## Deployment

### Docker Compose

Service is already configured in `docker-compose.yml`:

```bash
# Start all services
docker-compose up -d

# Start only LLM Config Service
docker-compose up -d llm-config-service

# View logs
docker-compose logs -f llm-config-service

# Health check
curl http://localhost:8014/health
```

### Kubernetes

```yaml
apiVersion: v1
kind: Service
metadata:
  name: llm-config-service
spec:
  selector:
    app: llm-config
  ports:
    - port: 8014
      targetPort: 8014
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: llm-config
spec:
  replicas: 2
  template:
    spec:
      containers:
        - name: llm-config
          image: orag/llm-config-service:latest
          ports:
            - containerPort: 8014
          env:
            - name: REDIS_HOST
              value: redis-service
            - name: ENCRYPTION_KEY
              valueFrom:
                secretKeyRef:
                  name: llm-config-secrets
                  key: encryption-key
```

## Testing

### Running Tests

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest services/llm_config_service/tests/

# Run with coverage
pytest services/llm_config_service/tests/ --cov=services/llm_config_service --cov-report=html

# Run specific test file
pytest services/llm_config_service/tests/test_llm_manager.py -v
```

### Test Coverage

Current coverage: **80%+**

- ✓ Model validation tests
- ✓ Business logic tests (LLMManager)
- ✓ API endpoint integration tests
- ✓ End-to-end workflow tests

### Manual Testing

```bash
# List providers
curl http://localhost:8014/api/v1/llm/providers

# List OpenAI models
curl http://localhost:8014/api/v1/llm/providers/openai/models

# Save configuration
curl -X POST http://localhost:8014/api/v1/llm/config \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "provider_id": "openai",
    "model_id": "gpt-4",
    "api_key": "sk-test",
    "parameters": {"temperature": 0.7}
  }'

# Test configuration
curl -X POST http://localhost:8014/api/v1/llm/test \
  -H "Content-Type: application/json" \
  -d '{
    "config": {
      "user_id": "test_user",
      "provider_id": "openai",
      "model_id": "gpt-4",
      "parameters": {"temperature": 0.7}
    },
    "prompt": "Hello, world!"
  }'
```

## Monitoring

### Prometheus Metrics

Service exposes metrics at `/metrics`:

```promql
# Request rate by endpoint
rate(llm_config_requests_total[5m])

# Configuration change rate
rate(llm_config_changes_total[5m])

# Test endpoint latency (p95)
histogram_quantile(0.95, llm_config_test_latency_seconds_bucket)

# Provider/model counts
llm_providers_total
llm_models_total
```

### Structured Logging

Service uses structlog for JSON logging:

```json
{
  "event": "saving_config",
  "user_id": "user123",
  "provider": "openai",
  "model": "gpt-4",
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "info"
}
```

### Grafana Dashboard

Recommended panels:
- Request rate by endpoint
- Error rate
- Test latency histogram
- Configuration changes over time
- Provider distribution

## Integration

### Using from Meta-Planner Service (Week 8+)

```python
import httpx

class LLMConfigClient:
    def __init__(self, base_url="http://llm-config-service:8014"):
        self.client = httpx.AsyncClient(base_url=base_url, timeout=10.0)

    async def get_user_config(self, user_id: str):
        response = await self.client.get(
            "/api/v1/llm/config",
            params={"user_id": user_id}
        )
        response.raise_for_status()
        return response.json()

    async def save_config(self, config: dict):
        response = await self.client.post(
            "/api/v1/llm/config",
            json=config
        )
        response.raise_for_status()
        return response.json()
```

### Notification to Meta-Planner

When a configuration is saved, the service notifies Meta-Planner:

**Week 1-7 (Mock)**:
```python
# Logs warning and returns mock response
await meta_planner_client.notify_config_change(user_id, new_config)
```

**Week 8+ (Real)**:
```python
# POST http://meta-planner-service:8010/api/v1/llm/config/update
# Body: {"user_id": "...", "provider": "...", "model": "..."}
```

## Development

### Project Structure

```
services/llm_config_service/
├── __init__.py           # Package init
├── main.py               # ✓ FastAPI server (7 endpoints)
├── config.py             # ✓ Environment configuration
├── models.py             # ✓ Pydantic models
├── llm_manager.py        # ✓ Business logic
├── mock_clients.py       # ⚠ Mock clients (Week 8: Real)
├── Dockerfile            # ✓ Container build
├── requirements.txt      # ✓ Dependencies
├── README.md             # This file
└── tests/
    ├── __init__.py
    ├── conftest.py       # ✓ Test fixtures
    ├── test_models.py    # ✓ Model validation tests
    ├── test_llm_manager.py  # ✓ Business logic tests
    └── test_main.py      # ✓ API endpoint tests
```

### Adding a New Provider

1. Add provider to `llm_manager.py` `initialize_providers()`:
```python
LLMProvider(
    provider_id="new_provider",
    name="New Provider",
    description="Description",
    requires_api_key=True,
    supported_features=["streaming"]
)
```

2. Add models for the provider:
```python
LLMModel(
    model_id="new_model",
    provider_id="new_provider",
    name="Model Name",
    description="Description",
    context_window=8192,
    max_output_tokens=4096
)
```

3. Add tests for the new provider

### Week 8 Real Implementation Plan

**Replace Mock Clients**:
1. Create `real_clients.py` with httpx-based clients
2. Add timeout, retry logic, circuit breaker
3. Update `llm_manager.py` to use real clients
4. Add integration tests with real Meta-Planner
5. Update documentation

## License

Part of the Omega-RAG (O-RAG) project.

## Support

For issues or questions:
- Check logs: `docker-compose logs llm-config-service`
- Verify Redis connection: `docker-compose exec redis redis-cli ping`
- Test endpoints: `curl http://localhost:8014/health`
- Review metrics: `curl http://localhost:8014/metrics`
