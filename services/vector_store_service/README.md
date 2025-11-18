># Vector Store Service

High-performance vector storage and retrieval service using Milvus, optimized with Zig mathematical operations.

## Features

- **Milvus Integration**: Full-featured vector database operations
- **Collection Management**: Create, list, and delete vector collections
- **Vector Operations**: Insert, search, and delete vectors with metadata
- **Batch Operations**: Efficient batch insertion and search
- **Multiple Distance Metrics**: Support for COSINE, L2, and IP metrics
- **Flexible Indexing**: IVF_FLAT, HNSW, and other index types
- **HTTP API**: RESTful API for all operations
- **Async/Await**: Fully asynchronous for high concurrency

## Installation

```bash
cd services/vector_store_service
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
VECTOR_STORE_HOST=0.0.0.0
VECTOR_STORE_PORT=8001
VECTOR_STORE_MILVUS__HOST=localhost
VECTOR_STORE_MILVUS__PORT=19530
VECTOR_STORE_DEFAULT_DIMENSION=768
VECTOR_STORE_LOG_LEVEL=INFO
```

## Running

```bash
python main.py
```

## API Endpoints

### Health Check
```http
GET /health
```

### List Collections
```http
GET /collections
```

### Create Collection
```http
POST /collections
Content-Type: application/json

{
  "name": "embeddings",
  "dimension": 768,
  "metric_type": "COSINE",
  "index_type": "IVF_FLAT"
}
```

### Insert Vectors
```http
POST /vectors/insert
Content-Type: application/json

{
  "collection": "embeddings",
  "vectors": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
  "ids": ["id1", "id2"],
  "metadata": [{"source": "doc1"}, {"source": "doc2"}]
}
```

### Search Vectors
```http
POST /vectors/search
Content-Type: application/json

{
  "collection": "embeddings",
  "vectors": [[0.1, 0.2, ...]],
  "top_k": 10,
  "filters": "metadata['source'] == 'doc1'"
}
```

### Delete Vectors
```http
DELETE /vectors/delete
Content-Type: application/json

{
  "collection": "embeddings",
  "ids": ["id1", "id2"]
}
```

### Get Collection Stats
```http
GET /collections/{name}/stats
```

### Delete Collection
```http
DELETE /collections/{name}
```

## Architecture

```
vector_store_service/
├── config.py          # Configuration management
├── vector_store.py    # Core Milvus integration
├── main.py            # HTTP service and API
├── requirements.txt   # Python dependencies
└── tests/             # Unit and integration tests
```

## Integration with Zig

The service will use Zig-optimized operations for:
- Batch vector normalization
- Distance calculations
- Similarity computations
- Vector preprocessing

## Performance Considerations

- Uses connection pooling for Milvus
- Batch operations for efficiency
- Async I/O for high concurrency
- Structured logging for observability

## Dependencies

- **pymilvus**: Milvus Python SDK
- **aiohttp**: Async HTTP server
- **numpy**: Vector operations
- **pydantic**: Configuration validation
- **structlog**: Structured logging

## Monitoring

The Vector Store Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{service="vector-store",method,endpoint,status}` - Total requests
- `http_request_duration_seconds{service="vector-store",method,endpoint}` - Request latency histogram
- `http_requests_in_progress{service="vector-store",method,endpoint}` - In-progress requests

**Service Health**:
- `service_up{service="vector-store"}` - Health status (1=healthy, 0=unhealthy)
- `service_info{service="vector-store",version="1.0.0",tier="storage"}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "vector-store",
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
  "service": "vector-store",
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
rate(http_requests_total{service="vector-store"}[5m])

# Error rate
rate(http_requests_total{service="vector-store",status=~"5.."}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{service="vector-store"}[5m]))
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for Vector Store Service
- Storage tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get vector-store metrics
curl http://localhost:8012/api/v1/services/vector-store

# Get storage tier overview
curl http://localhost:8012/api/v1/tiers/storage
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All vector-store logs
{service="vector-store"}

# Error logs only
{service="vector-store"} | json | level="ERROR"

# Specific events
{service="vector-store"} | json | event="request_processed"

# Average latency
avg_over_time({service="vector-store"} | json | unwrap duration [5m])
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.

## Future Enhancements

- [ ] Zig bindings integration for performance
- [ ] Distributed tracing
- [ ] Prometheus metrics
- [ ] Request validation with Protocol Buffers
- [ ] Automatic index optimization
- [ ] Caching layer
- [ ] Multi-collection search
- [ ] Vector compression
