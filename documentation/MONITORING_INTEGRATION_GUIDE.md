# Monitoring Integration Guide

This guide shows how to integrate Prometheus metrics and structlog logging into O-RAG services.

## Table of Contents

1. [Quick Start](#quick-start)
2. [FastAPI Integration](#fastapi-integration)
3. [aiohttp Integration](#aiohttp-integration)
4. [Structured Logging](#structured-logging)
5. [Custom Metrics](#custom-metrics)
6. [Event-Based Logging](#event-based-logging)
7. [Testing Monitoring](#testing-monitoring)

## Quick Start

### For FastAPI Services

```python
from fastapi import FastAPI
import sys
sys.path.append('/app/shared/utils/python')

from shared.utils.python import (
    setup_monitoring,
    add_health_endpoint,
    configure_logging,
    get_logger
)

# Configure structured logging
configure_logging(
    service_name="my-service",
    log_level="INFO",
    json_logs=True  # Set to False for development
)

# Create FastAPI app
app = FastAPI(title="My Service")

# Set up monitoring (metrics + logging middleware)
setup_monitoring(
    app,
    service_name="my-service",
    version="1.0.0",
    environment="production"
)

# Add health endpoint with custom checks
async def custom_health_check():
    # Add service-specific health checks
    return {
        "database": "connected",
        "cache": "available"
    }

add_health_endpoint(app, "my-service", custom_health_check)

# Get logger for use in endpoints
logger = get_logger(__name__)

@app.get("/example")
async def example_endpoint():
    logger.info("processing_request", action="example")
    return {"status": "ok"}
```

### For aiohttp Services

```python
from aiohttp import web
import sys
sys.path.append('/app/shared/utils/python')

from shared.utils.python import (
    configure_logging,
    get_logger,
    EventLogger,
    get_metrics,
    get_metrics_content_type,
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    SERVICE_UP,
    set_service_info
)
import time

# Configure structured logging
configure_logging(
    service_name="my-service",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("my-service")

# Set service info
set_service_info("my-service", "1.0.0", environment="production")
SERVICE_UP.labels(service="my-service").set(1)

# Metrics middleware
@web.middleware
async def metrics_middleware(request, handler):
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path
    start_time = time.time()

    try:
        response = await handler(request)
        status = response.status
        return response
    except Exception as e:
        status = 500
        logger.error("request_failed", error=str(e))
        raise
    finally:
        duration = time.time() - start_time

        HTTP_REQUEST_DURATION_SECONDS.labels(
            service="my-service",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="my-service",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

# Health endpoint
async def health(request):
    logger.info("health_check")
    return web.json_response({
        "service": "my-service",
        "status": "healthy"
    })

# Metrics endpoint
async def metrics(request):
    metrics_output = get_metrics()
    return web.Response(
        body=metrics_output,
        content_type=get_metrics_content_type()
    )

# Create app
app = web.Application(middlewares=[metrics_middleware])
app.router.add_get("/health", health)
app.router.add_get("/metrics", metrics)
```

## FastAPI Integration

### Complete Example

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sys
sys.path.append('/app/shared/utils/python')

from shared.utils.python import (
    setup_monitoring,
    add_health_endpoint,
    configure_logging,
    get_logger,
    EventLogger,
    # Import specific metrics you want to track
    EMBEDDINGS_GENERATED_TOTAL,
    EMBEDDING_GENERATION_DURATION_SECONDS,
    DB_OPERATIONS_TOTAL,
    track_db_operation
)

# Configure logging
configure_logging(
    service_name="embedding-service",
    log_level="INFO",
    json_logs=True,
    environment="production"
)

logger = get_logger(__name__)
event_logger = EventLogger("embedding-service")

# Create app
app = FastAPI(
    title="Embedding Service",
    description="Text embedding generation service",
    version="1.0.0"
)

# Set up monitoring
setup_monitoring(
    app,
    service_name="embedding-service",
    version="1.0.0",
    model="sentence-transformers/all-mpnet-base-v2"
)

# Health check
async def embedding_health_check():
    """Custom health check for embedding service."""
    # Check if model is loaded
    model_loaded = hasattr(app.state, "embedder")
    return {
        "model_loaded": model_loaded,
        "model_name": "sentence-transformers/all-mpnet-base-v2"
    }

add_health_endpoint(app, "embedding-service", embedding_health_check)

# Request model
class EmbedRequest(BaseModel):
    text: str
    normalize: bool = True

# Endpoint with logging and metrics
@app.post("/embed")
async def generate_embedding(request: EmbedRequest):
    logger.info(
        "embedding_request_received",
        text_length=len(request.text),
        normalize=request.normalize
    )

    try:
        import time
        start_time = time.time()

        # Generate embedding (example)
        embedding = [0.1] * 768  # Mock embedding

        # Track duration
        duration = time.time() - start_time
        EMBEDDING_GENERATION_DURATION_SECONDS.labels(
            service="embedding-service",
            model="all-mpnet-base-v2"
        ).observe(duration)

        # Increment counter
        EMBEDDINGS_GENERATED_TOTAL.labels(
            service="embedding-service",
            model="all-mpnet-base-v2"
        ).inc()

        logger.info(
            "embedding_generated",
            duration=duration,
            embedding_dim=len(embedding)
        )

        return {
            "embedding": embedding,
            "dimension": len(embedding)
        }

    except Exception as e:
        logger.error(
            "embedding_generation_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        event_logger.log_event(
            event_type="embedding_error",
            message=f"Failed to generate embedding: {str(e)}",
            severity="error",
            actionable=True,
            text_length=len(request.text)
        )
        raise HTTPException(status_code=500, detail=str(e))

# Example with database operation tracking
@track_db_operation("embedding-service", "insert", "embeddings")
async def store_embedding(embedding_id: str, embedding: list):
    """Store embedding in database (tracked by decorator)."""
    # Database insertion logic
    pass
```

## aiohttp Integration

### Complete Example

```python
from aiohttp import web
import sys
sys.path.append('/app/shared/utils/python')

from shared.utils.python import (
    configure_logging,
    get_logger,
    EventLogger,
    get_metrics,
    get_metrics_content_type,
    # Metrics
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_IN_PROGRESS,
    SERVICE_UP,
    TOOL_EXECUTIONS_TOTAL,
    TOOL_EXECUTION_DURATION_SECONDS,
    set_service_info
)
import time
import json

# Configure logging
configure_logging(
    service_name="executor-service",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("executor-service")

# Set service info
set_service_info("executor-service", "1.0.0")
SERVICE_UP.labels(service="executor-service").set(1)

# Metrics middleware
@web.middleware
async def metrics_middleware(request, handler):
    """Track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    # Track in-progress
    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="executor-service",
        method=method,
        endpoint=endpoint
    ).inc()

    start_time = time.time()
    status = 500

    try:
        response = await handler(request)
        status = response.status
        return response

    except Exception as e:
        logger.error(
            "request_failed",
            method=method,
            endpoint=endpoint,
            error=str(e)
        )
        raise

    finally:
        duration = time.time() - start_time

        HTTP_REQUEST_DURATION_SECONDS.labels(
            service="executor-service",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="executor-service",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="executor-service",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info(
            "request_completed",
            method=method,
            endpoint=endpoint,
            status=status,
            duration=duration
        )

# Health endpoint
async def health(request):
    """Health check endpoint."""
    logger.info("health_check")

    health_data = {
        "service": "executor-service",
        "status": "healthy",
        "tools": {
            "total": 7,
            "available": 7
        }
    }

    return web.json_response(health_data)

# Metrics endpoint
async def metrics(request):
    """Prometheus metrics endpoint."""
    metrics_output = get_metrics()
    return web.Response(
        body=metrics_output,
        content_type=get_metrics_content_type()
    )

# Example endpoint with tool execution tracking
async def execute_tool(request):
    """Execute a tool and track metrics."""
    data = await request.json()
    tool_name = data.get("tool")
    parameters = data.get("parameters", {})

    logger.info(
        "tool_execution_started",
        tool=tool_name,
        parameters=parameters
    )

    start_time = time.time()
    success = False

    try:
        # Execute tool (mock example)
        result = {"output": "tool executed"}
        success = True

        return web.json_response({
            "success": True,
            "output": result["output"]
        })

    except Exception as e:
        logger.error(
            "tool_execution_failed",
            tool=tool_name,
            error=str(e)
        )
        return web.json_response({
            "success": False,
            "error": str(e)
        }, status=500)

    finally:
        duration = time.time() - start_time

        TOOL_EXECUTION_DURATION_SECONDS.labels(
            service="executor-service",
            tool_name=tool_name
        ).observe(duration)

        TOOL_EXECUTIONS_TOTAL.labels(
            service="executor-service",
            tool_name=tool_name,
            status="success" if success else "failure"
        ).inc()

        logger.info(
            "tool_execution_completed",
            tool=tool_name,
            success=success,
            duration=duration
        )

# Create app
app = web.Application(middlewares=[metrics_middleware])
app.router.add_get("/health", health)
app.router.add_get("/metrics", metrics)
app.router.add_post("/execute/tool", execute_tool)
```

## Structured Logging

### Basic Usage

```python
from shared.utils.python import get_logger

logger = get_logger(__name__)

# Simple log
logger.info("operation_started")

# Log with context
logger.info(
    "user_action",
    user_id="123",
    action="login",
    ip_address="192.168.1.1"
)

# Log with different levels
logger.debug("debugging_info", variable=some_value)
logger.warning("potential_issue", threshold_exceeded=True)
logger.error("operation_failed", error=str(e), retries=3)
logger.critical("system_failure", component="database")
```

### Request Context

```python
from shared.utils.python import log_request_context

async def handle_request(request_id, user_id):
    # All logs within this context will include request_id and user_id
    with log_request_context(request_id=request_id, user_id=user_id):
        logger.info("processing_started")
        # Do work
        logger.info("processing_completed")
```

### Event-Based Logging

```python
from shared.utils.python import EventLogger

event_logger = EventLogger("my-service")

# Log events that can trigger operational changes
event_logger.high_error_rate(
    error_rate=0.15,  # 15%
    threshold=0.05,   # 5% threshold
    endpoint="/api/users"
)

event_logger.high_latency(
    operation="database_query",
    latency=5.2,
    threshold=1.0
)

event_logger.memory_pressure(
    memory_type="working_memory",
    usage_percent=92.5
)

event_logger.cache_miss_rate_high(
    cache_layer="L1",
    miss_rate=0.65,
    threshold=0.3
)

# Custom events
event_logger.log_event(
    event_type="custom_event",
    message="Something important happened",
    severity="warning",
    actionable=True,  # This event should trigger automated response
    custom_field="value"
)
```

## Custom Metrics

### Creating Service-Specific Metrics

```python
from prometheus_client import Counter, Histogram, Gauge

# Custom counter
CUSTOM_OPERATIONS = Counter(
    'custom_operations_total',
    'Total custom operations',
    ['service', 'operation_type']
)

# Custom histogram
CUSTOM_DURATION = Histogram(
    'custom_operation_duration_seconds',
    'Custom operation duration',
    ['service', 'operation_type'],
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0)
)

# Custom gauge
CUSTOM_QUEUE_SIZE = Gauge(
    'custom_queue_size',
    'Current queue size',
    ['service', 'queue_name']
)

# Usage
CUSTOM_OPERATIONS.labels(
    service="my-service",
    operation_type="data_processing"
).inc()

CUSTOM_DURATION.labels(
    service="my-service",
    operation_type="data_processing"
).observe(1.23)

CUSTOM_QUEUE_SIZE.labels(
    service="my-service",
    queue_name="processing_queue"
).set(42)
```

### Using Provided Metrics

```python
from shared.utils.python import (
    LLM_REQUESTS_TOTAL,
    LLM_REQUEST_DURATION_SECONDS,
    LLM_TOKENS_USED,
    MEMORY_OPERATIONS_TOTAL,
    EPISODES_STORED_TOTAL,
    CONSOLIDATION_JOBS_TOTAL
)

# Track LLM usage
LLM_REQUESTS_TOTAL.labels(
    service="meta-planner",
    provider="openai",
    model="gpt-4",
    status="success"
).inc()

LLM_TOKENS_USED.labels(
    service="meta-planner",
    provider="openai",
    model="gpt-4",
    token_type="prompt"
).inc(150)

LLM_TOKENS_USED.labels(
    service="meta-planner",
    provider="openai",
    model="gpt-4",
    token_type="completion"
).inc(300)

# Track memory operations
MEMORY_OPERATIONS_TOTAL.labels(
    service="episodic-memory",
    memory_type="episodic",
    operation="store",
    status="success"
).inc()

EPISODES_STORED_TOTAL.labels(
    service="episodic-memory",
    category="coding"
).inc()

# Track consolidation
CONSOLIDATION_JOBS_TOTAL.labels(
    service="consolidation",
    job_type="clustering",
    status="success"
).inc()
```

## Event-Based Logging

### Actionable Events

Events marked as `actionable=True` can be consumed by monitoring systems to trigger automated responses:

```python
from shared.utils.python import EventLogger

event_logger = EventLogger("my-service")

# These events set actionable=True and can trigger automated actions
event_logger.health_check_failed(
    dependency="redis",
    error="Connection timeout"
)

event_logger.high_error_rate(
    error_rate=0.15,
    threshold=0.05
)

event_logger.db_connection_pool_exhausted(
    pool_name="milvus_pool"
)

event_logger.consolidation_backlog(
    backlog_size=500,
    threshold=100
)
```

### Event Processing

These events can be consumed from Loki/Grafana to trigger actions:

1. **Alert via AlertManager**: Configure Prometheus rules to query Loki logs
2. **Webhook triggers**: Send events to external systems
3. **Auto-scaling**: Trigger service scaling based on load
4. **Circuit breaking**: Automatically disable failing components

Example Prometheus rule querying Loki logs:

```yaml
# In prometheus rules
- alert: ActionableEventDetected
  expr: |
    count_over_time({actionable="true"}[5m]) > 10
  for: 1m
  labels:
    severity: warning
  annotations:
    summary: "Multiple actionable events detected"
```

## Testing Monitoring

### Test Metrics Endpoint

```python
import httpx
import pytest

@pytest.mark.asyncio
async def test_metrics_endpoint():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8001/metrics")
        assert response.status_code == 200
        assert "http_requests_total" in response.text
        assert "service_up" in response.text
```

### Test Health Endpoint

```python
@pytest.mark.asyncio
async def test_health_endpoint():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8001/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "my-service"
```

### Test Structured Logs

```python
from shared.utils.python import get_logger
import json

def test_structured_logging():
    logger = get_logger(__name__)

    # Logs should be JSON formatted when json_logs=True
    logger.info(
        "test_event",
        user_id="123",
        action="test"
    )

    # Verify logs contain expected fields
    # (requires capturing log output)
```

## Accessing Monitoring

Once the stack is deployed with `docker-compose up`:

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)
- **Loki**: http://localhost:3100
- **AlertManager**: http://localhost:9093

### Grafana Dashboards

Pre-configured dashboards are available at:
- O-RAG System Overview: Shows all services, metrics, health
- Log Exploration: Query structured logs with Loki

### Querying Metrics

In Prometheus or Grafana, use PromQL:

```promql
# Request rate per service
sum(rate(http_requests_total[5m])) by (service)

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Error rate
rate(errors_total{severity="error"}[5m])

# Cache hit ratio
cache_hit_ratio

# LLM token usage
sum(rate(llm_tokens_used_total[1h])) by (provider, model)
```

### Querying Logs

In Loki (via Grafana Explore):

```logql
# All logs from a service
{service="episodic-memory"}

# Error logs
{service="episodic-memory"} |= "error"

# Actionable events
{actionable="true"}

# Specific event type
{event_type="high_latency"}

# Logs with specific request ID
{request_id="12345"}
```

## Summary

1. **For FastAPI services**: Use `setup_monitoring()` and `add_health_endpoint()`
2. **For aiohttp services**: Add metrics middleware and /metrics endpoint manually
3. **Always use structlog**: Replace all `print()` and standard logging
4. **Track important operations**: Use provided metrics or create custom ones
5. **Log actionable events**: Use `EventLogger` for events that should trigger responses
6. **Test your endpoints**: Verify `/health` and `/metrics` work correctly

All services now have:
- Automatic HTTP metrics collection
- Structured JSON logging
- Health check endpoints
- Prometheus metrics exposition
- Integration with Grafana/Loki
