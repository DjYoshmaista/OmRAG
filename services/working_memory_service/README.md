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

## Future Enhancements

- [ ] Pub/Sub for real-time updates
- [ ] Redis Streams for event log
- [ ] Distributed tracing integration
- [ ] Prometheus metrics
- [ ] Redis cluster support
- [ ] Multi-tenant isolation
- [ ] Backup/restore functionality
- [ ] Memory usage alerts
