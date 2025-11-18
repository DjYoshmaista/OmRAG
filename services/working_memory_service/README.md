# Working Memory Service

Short-term session memory storage service using Redis, designed for ephemeral state management with automatic expiration.

## Features

- **Session-Scoped Storage**: Isolated namespaces per session
- **Automatic Expiration**: Configurable TTL for all keys
- **Data Compression**: Optional compression for large values
- **List Operations**: Append-only lists with max length
- **Efficient Serialization**: MessagePack for fast encoding/decoding
- **Connection Pooling**: High-performance Redis connection pool
- **HTTP API**: RESTful API for all operations

## Use Cases

Working Memory stores:
- Current conversation context
- Active plan state
- Intermediate execution results
- Tool call history
- User session metadata
- Temporary state during task execution

## Installation

```bash
cd services/working_memory_service
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
WORKING_MEMORY_HOST=0.0.0.0
WORKING_MEMORY_PORT=8003
WORKING_MEMORY_REDIS__HOST=localhost
WORKING_MEMORY_REDIS__PORT=6379
WORKING_MEMORY_REDIS__DB=0
WORKING_MEMORY_SESSION__DEFAULT_TTL=3600
WORKING_MEMORY_SESSION__KEY_PREFIX=wm:
WORKING_MEMORY_ENABLE_COMPRESSION=true
WORKING_MEMORY_LOG_LEVEL=INFO
```

## Running

```bash
# Start Redis first
docker run -d -p 6379:6379 redis:latest

# Start the service
python main.py
```

## API Endpoints

### Health Check
```http
GET /health
```

Response:
```json
{
  "service": "working_memory",
  "version": "0.1.0",
  "status": "healthy",
  "latency_ms": 1.23,
  "used_memory_mb": 2.5
}
```

### Set Value
```http
POST /set
Content-Type: application/json

{
  "session_id": "session-123",
  "key": "current_context",
  "value": {"messages": [], "state": "active"},
  "ttl": 3600
}
```

### Get Value
```http
POST /get
Content-Type: application/json

{
  "session_id": "session-123",
  "key": "current_context"
}
```

### Delete Value
```http
POST /delete
Content-Type: application/json

{
  "session_id": "session-123",
  "key": "current_context"
}
```

### Check Exists
```http
POST /exists
Content-Type: application/json

{
  "session_id": "session-123",
  "key": "current_context"
}
```

### Get All Values
```http
POST /get_all
Content-Type: application/json

{
  "session_id": "session-123"
}
```

### Clear Session
```http
POST /clear
Content-Type: application/json

{
  "session_id": "session-123"
}
```

### Extend TTL
```http
POST /extend_ttl
Content-Type: application/json

{
  "session_id": "session-123",
  "key": "current_context",
  "ttl": 7200
}
```

### Get TTL
```http
POST /get_ttl
Content-Type: application/json

{
  "session_id": "session-123",
  "key": "current_context"
}
```

### Append to List
```http
POST /list/append
Content-Type: application/json

{
  "session_id": "session-123",
  "key": "tool_calls",
  "value": {"tool": "search", "result": "..."},
  "max_length": 100,
  "ttl": 3600
}
```

### Get List
```http
POST /list/get
Content-Type: application/json

{
  "session_id": "session-123",
  "key": "tool_calls",
  "start": 0,
  "end": -1
}
```

## Architecture

```
working_memory_service/
├── config.py          # Configuration management
├── working_memory.py  # Core Redis integration
├── main.py            # HTTP service
├── requirements.txt   # Python dependencies
└── tests/             # Unit tests
```

## Data Storage

- **Keys**: Namespaced as `wm:{session_id}:{key}`
- **Serialization**: MessagePack for efficiency
- **Compression**: Zlib for values > 1KB (configurable)
- **TTL**: Default 1 hour, max 24 hours

## Performance Features

- MessagePack serialization (faster than JSON)
- Optional zlib compression for large values
- Redis pipelining for batch operations
- Connection pooling with configurable size
- SCAN-based iteration for large datasets

## Integration with Other Services

Working Memory is used by:
- Meta-Planner Service (current plan state)
- Executor Service (execution context)
- API Gateway (session tracking)
- All services (temporary state)

## Dependencies

- **redis**: Async Redis client
- **msgpack**: Fast serialization
- **aiohttp**: Async HTTP server
- **pydantic**: Configuration validation
- **structlog**: Structured logging

## Monitoring

The Working Memory Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{service="working-memory",method,endpoint,status}` - Total requests
- `http_request_duration_seconds{service="working-memory",method,endpoint}` - Request latency histogram
- `http_requests_in_progress{service="working-memory",method,endpoint}` - In-progress requests

**Service Health**:
- `service_up{service="working-memory"}` - Health status (1=healthy, 0=unhealthy)
- `service_info{service="working-memory",version="1.0.0",tier="memory"}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "working-memory",
  "event": "request_processed",
  "endpoint": "/api/v1/endpoint",
  "duration": 0.045,
  "success": true
}
```

### Actionable Events

Critical events are logged with `actionable=true` for automated response triggers:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "ERROR",
  "service": "working-memory",
  "event": "critical_error",
  "category": "error",
  "actionable": true,
  "severity": "high"
}
```

Retrieve via Monitoring Aggregator:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
```

### Viewing Metrics

**Prometheus**: `http://localhost:9090`
```promql
# Request rate
rate(http_requests_total{service="working-memory"}[5m])

# Error rate
rate(http_requests_total{service="working-memory",status=~"5.."}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{service="working-memory"}[5m]))
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for Working Memory Service
- Memory tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get working-memory metrics
curl http://localhost:8012/api/v1/services/working-memory

# Get memory tier overview
curl http://localhost:8012/api/v1/tiers/memory
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All working-memory logs
{service="working-memory"}

# Error logs only
{service="working-memory"} | json | level="ERROR"

# Specific events
{service="working-memory"} | json | event="request_processed"

# Average latency
avg_over_time({service="working-memory"} | json | unwrap duration [5m])
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.

## Future Enhancements

- [ ] Pub/Sub for real-time updates
- [ ] Redis Streams for event log
- [ ] Distributed tracing integration
- [ ] Prometheus metrics
- [ ] Redis cluster support
- [ ] Multi-tenant isolation
- [ ] Backup/restore functionality
- [ ] Memory usage alerts
