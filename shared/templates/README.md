# Service Templates

This directory contains templates for creating new O-RAG services with integrated monitoring from the start.

## Overview

All new services in the O-RAG system should include comprehensive monitoring, logging, and metrics collection. The templates in this directory provide boilerplate code to ensure consistency across all services.

## Templates

### 1. `service_monitoring_template.py`

Complete Python service template with integrated:
- **Structured logging** using `structlog`
- **Prometheus metrics** collection
- **Event-based logging** for actionable events
- **Health check** endpoint
- **Metrics** endpoint
- **Middleware** for automatic request tracking

## Quick Start

### Creating a New Service

1. **Create service directory**:
   ```bash
   mkdir -p services/my_new_service
   cd services/my_new_service
   ```

2. **Copy the template**:
   ```bash
   cp ../../shared/templates/service_monitoring_template.py main.py
   ```

3. **Replace placeholders** in `main.py`:
   - `{{SERVICE_NAME}}` → Your service name (e.g., `"my-new-service"`)
   - `{{SERVICE_NAME_UPPER}}` → Uppercase service name (e.g., `"MY_NEW_SERVICE"`)
   - `{{SERVICE_CLASS_NAME}}` → Service class name (e.g., `"MyNewService"`)
   - `{{SERVICE_PORT}}` → Assigned port number (e.g., `"8013"`)
   - `{{SERVICE_TIER}}` → Service tier (see below)

4. **Create configuration file** (`config.py`):
   ```python
   from pydantic_settings import BaseSettings

   class MyNewServiceConfig(BaseSettings):
       host: str = "0.0.0.0"
       port: int = 8013

       class Config:
           env_prefix = "MY_NEW_SERVICE_"
   ```

5. **Create requirements file** (`requirements.txt`):
   ```
   aiohttp>=3.9.0
   pydantic>=2.5.0
   pydantic-settings>=2.1.0
   structlog>=24.1.0
   prometheus-client>=0.19.0
   ```

6. **Create Dockerfile**:
   ```dockerfile
   FROM python:3.11-slim
   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY main.py config.py ./
   COPY ../../shared /app/shared

   EXPOSE 8013
   CMD ["python", "main.py"]
   ```

7. **Add to docker-compose.yml**:
   ```yaml
   my-new-service:
     build:
       context: .
       dockerfile: services/my_new_service/Dockerfile
     container_name: orag-my-new-service
     environment:
       - MY_NEW_SERVICE_HOST=0.0.0.0
       - MY_NEW_SERVICE_PORT=8013
     ports:
       - "8013:8013"
     networks:
       - orag-network
     restart: unless-stopped
   ```

8. **Add to Prometheus** (`monitoring/prometheus/prometheus.yml`):
   ```yaml
   - job_name: 'my-new-service'
     static_configs:
       - targets: ['my-new-service:8013']
         labels:
           service: 'my-new-service'
           tier: 'your-tier'
     metrics_path: '/metrics'
   ```

9. **Update monitoring aggregator** (`services/monitoring_aggregator_service/config.py`):
   ```python
   class ServiceTierConfig(BaseSettings):
       your_tier: List[str] = ["my-new-service", ...]
   ```

10. **Create service README** with API documentation

11. **Add integration tests**

12. **Update `documentation/COMPREHENSIVE_REFERENCE.md`**

## Service Tiers

Choose the appropriate tier for your service:

- **storage**: Vector storage and retrieval services
  - Example: `vector-store`

- **ml**: Machine learning and embedding services
  - Example: `embedding`

- **memory**: Memory services
  - Example: `working-memory`, `episodic-memory`, `semantic-memory`

- **infrastructure**: Caching, databases, and infrastructure
  - Example: `caching`, `redis`, `milvus`

- **orchestration**: Planning and execution coordination
  - Example: `memory-manager`, `meta-planner`, `executor`

- **intelligence**: Consolidation and distillation
  - Example: `consolidation`, `distillation`

- **security**: Authentication and authorization
  - Example: `auth-service` (future)

- **monitoring**: Monitoring and aggregation
  - Example: `monitoring-aggregator`

## Port Allocation

Reserve ports according to tier:

- **8001-8002**: Storage tier
- **8003-8005**: Memory tier
- **8006**: Infrastructure tier (caching)
- **8007-8011**: Orchestration tier
- **8012**: Monitoring tier
- **8013+**: New services

## Monitoring Features

### Automatic Metrics

Services using this template automatically track:

1. **HTTP Request Metrics**:
   - `http_requests_total` - Total requests by service, method, endpoint, status
   - `http_request_duration_seconds` - Request duration histogram
   - `http_requests_in_progress` - Current in-progress requests

2. **Service Health**:
   - `service_up` - Service health status (1=healthy, 0=unhealthy)
   - `service_info` - Service metadata (name, version, tier)

### Structured Logging

All log statements are output as JSON with:
- `timestamp` - ISO 8601 timestamp
- `level` - Log level (INFO, WARNING, ERROR)
- `service` - Service name
- `message` - Log message
- Additional context fields

Example log output:
```json
{
  "timestamp": "2025-11-16T12:00:00.123Z",
  "level": "INFO",
  "service": "my-new-service",
  "event": "request_processed",
  "endpoint": "example",
  "success": true
}
```

### Event-Based Logging

For actionable events that may trigger automated responses:

```python
event_logger.log_event(
    "critical_error_detected",
    category="error",
    actionable=True,
    severity="high",
    metadata={"details": "..."}
)
```

These events can be retrieved via the monitoring aggregator:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
```

### Health Checks

The template includes a `/health` endpoint that should be customized with service-specific checks:

```python
async def health(self, request: web.Request) -> web.Response:
    """Health check with service-specific validation."""
    try:
        # Check database connectivity
        await self.db.ping()

        # Check external dependencies
        await self.external_service.health_check()

        return web.json_response({"status": "healthy"})
    except Exception as e:
        logger.error("health_check_failed", error=str(e))
        return web.json_response(
            {"status": "unhealthy", "error": str(e)},
            status=503
        )
```

### Metrics Endpoint

The `/metrics` endpoint automatically exposes Prometheus metrics:

```bash
curl http://localhost:8013/metrics
```

Output:
```
# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total{service="my-new-service",method="GET",endpoint="/health",status="200"} 42

# HELP http_request_duration_seconds HTTP request duration
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{service="my-new-service",method="GET",endpoint="/health",le="0.005"} 10
...
```

## Best Practices

### Logging

1. **Use structured logging** for all log statements:
   ```python
   # Good
   logger.info("user_authenticated", user_id=user_id, method="oauth")

   # Bad
   logger.info(f"User {user_id} authenticated via oauth")
   ```

2. **Log at appropriate levels**:
   - `DEBUG`: Detailed debugging information
   - `INFO`: Normal operational events
   - `WARNING`: Unexpected but handled events
   - `ERROR`: Error events that need attention
   - `CRITICAL`: Critical failures requiring immediate action

3. **Include context** in log messages:
   ```python
   logger.info("task_completed",
              task_id=task_id,
              duration=duration,
              items_processed=count)
   ```

### Metrics

1. **Use labels** to add dimensions to metrics:
   ```python
   TASK_DURATION.labels(
       service="my-service",
       task_type="processing"
   ).observe(duration)
   ```

2. **Don't create high-cardinality labels** (e.g., user IDs, UUIDs)
   - Good: `status="success"`, `status="failure"`
   - Bad: `request_id="uuid-1234-..."`

3. **Track key business metrics**:
   ```python
   ITEMS_PROCESSED.labels(service="my-service").inc()
   PROCESSING_ERRORS.labels(service="my-service", error_type="timeout").inc()
   ```

### Event Logging

1. **Use actionable events** for critical issues:
   ```python
   event_logger.log_event(
       "database_connection_lost",
       category="infrastructure",
       actionable=True,
       severity="critical"
   )
   ```

2. **Include metadata** for debugging:
   ```python
   event_logger.log_event(
       "rate_limit_exceeded",
       category="security",
       actionable=True,
       metadata={
           "client_ip": client_ip,
           "rate": current_rate,
           "limit": rate_limit
       }
   )
   ```

### Error Handling

1. **Always log errors** with context:
   ```python
   try:
       result = await process()
   except ValueError as e:
       logger.warning("invalid_input", error=str(e), input_data=data)
       raise
   except Exception as e:
       logger.error("processing_failed",
                   error=str(e),
                   error_type=type(e).__name__)
       event_logger.log_event(
           "unexpected_error",
           category="error",
           actionable=True,
           severity="high",
           metadata={"error": str(e)}
       )
       raise
   ```

2. **Return appropriate HTTP status codes**:
   - `200`: Success
   - `400`: Invalid request (client error)
   - `404`: Resource not found
   - `500`: Internal server error
   - `503`: Service unavailable

## Integration Testing

Create integration tests for your new service:

```python
# tests/test_my_new_service.py
import pytest
import httpx

@pytest.mark.asyncio
async def test_health_check():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8013/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

@pytest.mark.asyncio
async def test_metrics_endpoint():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8013/metrics")
        assert response.status_code == 200
        assert b"http_requests_total" in response.content
```

## Documentation

Create a README for your service with:

1. **Overview** - What the service does
2. **Architecture** - How it works
3. **API Documentation** - All endpoints with examples
4. **Configuration** - Environment variables
5. **Deployment** - Docker and standalone instructions
6. **Integration** - How other services interact with it
7. **Monitoring** - What metrics are tracked
8. **Troubleshooting** - Common issues and solutions

See `services/monitoring_aggregator_service/README.md` for a comprehensive example.

## Checklist

When creating a new service, ensure you've completed:

- [ ] Copied and customized template
- [ ] Replaced all placeholders
- [ ] Created config.py
- [ ] Created requirements.txt
- [ ] Created Dockerfile
- [ ] Added to docker-compose.yml
- [ ] Added to Prometheus configuration
- [ ] Updated monitoring aggregator tier configuration
- [ ] Implemented service-specific logic
- [ ] Added health check validations
- [ ] Created service README
- [ ] Added integration tests
- [ ] Updated COMPREHENSIVE_REFERENCE.md
- [ ] Tested service locally
- [ ] Tested service in Docker
- [ ] Verified metrics in Prometheus
- [ ] Verified logs in Loki/Grafana

## Support

For questions or issues with service templates:

1. Check existing service implementations for examples
2. Review `documentation/COMPREHENSIVE_REFERENCE.md`
3. Check monitoring aggregator integration patterns
4. Review Session 7/8 notes in `GEMINI.md` for monitoring system details
