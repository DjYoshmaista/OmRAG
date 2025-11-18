# Embedding Service

High-performance text embedding generation service using transformer models, with optional ONNX optimization and Zig-accelerated post-processing.

## Features

- **Transformer Models**: Support for any sentence-transformers model
- **Multiple Backends**: PyTorch (default) and ONNX Runtime
- **Batch Processing**: Efficient batch encoding
- **Caching**: LRU cache for frequently requested embeddings
- **Similarity Computation**: Single and batch similarity calculations
- **HTTP API**: RESTful API for all operations
- **Async/Await**: Fully asynchronous for high concurrency

## Installation

```bash
cd services/embedding_service
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
EMBEDDING_HOST=0.0.0.0
EMBEDDING_PORT=8002
EMBEDDING_MODEL__NAME=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_MODEL__DIMENSION=384
EMBEDDING_MODEL__DEVICE=cpu
EMBEDDING_CACHE__ENABLED=true
EMBEDDING_CACHE__MAX_SIZE=10000
EMBEDDING_LOG_LEVEL=INFO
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

### Embed Text
```http
POST /embed
Content-Type: application/json

{
  "texts": ["Hello world", "How are you?"]
}
```

Response:
```json
{
  "embeddings": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
  "dimension": 384,
  "count": 2
}
```

### Batch Embed
```http
POST /embed/batch
Content-Type: application/json

{
  "texts": ["Text 1", "Text 2", "Text 3"],
  "batch_size": 32
}
```

### Compute Similarity
```http
POST /similarity
Content-Type: application/json

{
  "embedding1": [0.1, 0.2, ...],
  "embedding2": [0.3, 0.4, ...]
}
```

Or for batch similarity:
```http
POST /similarity
Content-Type: application/json

{
  "embedding1": [0.1, 0.2, ...],
  "embeddings2": [[0.3, 0.4, ...], [0.5, 0.6, ...]]
}
```

### Model Info
```http
GET /model/info
```

### Clear Cache
```http
POST /cache/clear
```

## Architecture

```
embedding_service/
├── config.py          # Configuration management
├── embedder.py        # Core embedding logic
├── main.py            # HTTP service and API
├── requirements.txt   # Python dependencies
└── tests/             # Unit and integration tests
```

## Supported Models

Any model from sentence-transformers is supported, including:

- `sentence-transformers/all-MiniLM-L6-v2` (384 dim, fast)
- `sentence-transformers/all-mpnet-base-v2` (768 dim, quality)
- `sentence-transformers/multi-qa-MiniLM-L6-cos-v1` (384 dim, QA)
- Custom fine-tuned models

## Performance Optimizations

- **Batch Processing**: Automatic batching for efficiency
- **Caching**: LRU cache for repeated texts
- **ONNX Runtime**: Optional ONNX backend for faster inference
- **Zig Integration**: Planned integration with Zig math libs for similarity

## Integration with Zig

Future integration points:
- Batch normalization using Zig vector operations
- Fast cosine similarity computation
- Top-K similarity search
- Vector preprocessing

## Dependencies

- **sentence-transformers**: Embedding model library
- **torch**: PyTorch backend
- **aiohttp**: Async HTTP server
- **numpy**: Numerical operations
- **pydantic**: Configuration validation
- **structlog**: Structured logging

## Monitoring

The Embedding Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{service="embedding",method,endpoint,status}` - Total requests
- `http_request_duration_seconds{service="embedding",method,endpoint}` - Request latency histogram
- `http_requests_in_progress{service="embedding",method,endpoint}` - In-progress requests

**Service Health**:
- `service_up{service="embedding"}` - Health status (1=healthy, 0=unhealthy)
- `service_info{service="embedding",version="1.0.0",tier="ml"}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "embedding",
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
  "service": "embedding",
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
rate(http_requests_total{service="embedding"}[5m])

# Error rate
rate(http_requests_total{service="embedding",status=~"5.."}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{service="embedding"}[5m]))
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for Embedding Service
- Ml tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get embedding metrics
curl http://localhost:8012/api/v1/services/embedding

# Get ml tier overview
curl http://localhost:8012/api/v1/tiers/ml
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All embedding logs
{service="embedding"}

# Error logs only
{service="embedding"} | json | level="ERROR"

# Specific events
{service="embedding"} | json | event="request_processed"

# Average latency
avg_over_time({service="embedding"} | json | unwrap duration [5m])
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.

## Future Enhancements

- [ ] ONNX model conversion and loading
- [ ] Zig bindings for similarity computation
- [ ] GPU support with CUDA
- [ ] Model quantization for smaller memory footprint
- [ ] Distributed inference across multiple workers
- [ ] Prometheus metrics
- [ ] Request batching with time-based windows
- [ ] Support for multiple models simultaneously
