# Semantic Memory Service

Long-term storage of abstracted principles and patterns derived from episodic memory consolidation.

## Features

- **Principle Storage**: Stores abstracted knowledge and patterns
- **Automatic Embedding**: Generates embeddings for semantic search
- **Similarity Search**: Find relevant principles for current tasks
- **Usage Tracking**: Tracks how often principles are applied
- **Domain Organization**: Organize principles by domain and category
- **Protocol Buffer Integration**: Uses Principle schema
- **HTTP API**: RESTful API for all operations

## What is a Principle?

A principle represents abstracted knowledge derived from multiple episodes:

- **Title**: Short descriptive name
- **Description**: Detailed explanation
- **Category**: Type (strategy, pattern, heuristic, etc.)
- **Domain**: Subject area (coding, debugging, planning, etc.)
- **Conditions**: When to apply this principle
- **Actions**: Steps to take
- **Examples**: Concrete examples from episodes
- **Confidence**: How reliable this principle is (0.0-1.0)
- **Source Episode IDs**: Episodes this was derived from
- **Usage Count**: How many times it's been applied

## Installation

```bash
cd services/semantic_memory_service
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
SEMANTIC_MEMORY_HOST=0.0.0.0
SEMANTIC_MEMORY_PORT=8005
SEMANTIC_MEMORY_MILVUS__HOST=localhost
SEMANTIC_MEMORY_MILVUS__PORT=19530
SEMANTIC_MEMORY_COLLECTION__NAME=principles
SEMANTIC_MEMORY_COLLECTION__DIMENSION=768
SEMANTIC_MEMORY_EMBEDDING__MODEL_NAME=sentence-transformers/all-mpnet-base-v2
SEMANTIC_MEMORY_DEFAULT_TOP_K=5
SEMANTIC_MEMORY_LOG_LEVEL=INFO
```

## Running

```bash
# Start Milvus first
docker run -d -p 19530:19530 milvusdb/milvus:latest

# Start the service
python main.py
```

## API Endpoints

### Store Principle
```http
POST /principles
Content-Type: application/json

{
  "title": "Use JWT for stateless authentication",
  "description": "JWT tokens provide stateless authentication...",
  "category": "strategy",
  "domain": "authentication",
  "conditions": [
    "Need stateless authentication",
    "Microservices architecture"
  ],
  "actions": [
    "Generate JWT on login",
    "Validate JWT on each request",
    "Include user claims in token"
  ],
  "confidence": 0.9,
  "source_episode_ids": ["ep1", "ep2", "ep3"]
}
```

### Get Principle
```http
GET /principles/{id}
```

### Search Principles
```http
POST /principles/search
Content-Type: application/json

{
  "query_text": "how to implement authentication",
  "top_k": 5,
  "domain": "authentication",
  "min_confidence": 0.7
}
```

### Update Usage
```http
POST /principles/{id}/use
```

This increments the usage count for tracking principle effectiveness.

### List by Domain
```http
GET /principles/domain/{domain}?limit=100
```

### Delete Principle
```http
DELETE /principles/{id}
```

### Get Statistics
```http
GET /statistics
```

Response:
```json
{
  "total_principles": 234,
  "average_confidence": 0.82,
  "max_confidence": 0.95,
  "min_confidence": 0.60,
  "collection_name": "principles",
  "dimension": 768
}
```

## Use Cases

Semantic Memory is used for:
- **Planning**: Retrieve relevant strategies for new tasks
- **Decision Making**: Apply learned principles
- **Knowledge Transfer**: Share patterns across domains
- **Meta-Learning**: Continuously improve from experience
- **Explainability**: Explain why certain approaches are chosen

## Generation Process

Principles are typically created by the **Consolidation Service**:

1. Cluster similar episodes from Episodic Memory
2. Extract common patterns and strategies
3. Synthesize with LLM into abstract principles
4. Store in Semantic Memory with confidence scores
5. Track usage and refine over time

## Integration with Other Services

- **Meta-Planner**: Retrieves principles for planning
- **Consolidation Service**: Creates principles from episodes
- **Episodic Memory**: Source of raw experience
- **Memory Manager**: Decides when to consolidate

## Architecture

```
semantic_memory_service/
├── config.py           # Configuration management
├── semantic_memory.py  # Core Milvus + Principle integration
├── main.py             # HTTP service
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Data Schema

Stored in Milvus:
- `id` (VARCHAR): Unique principle identifier
- `embedding` (FLOAT_VECTOR): Principle embedding
- `title` (VARCHAR): Short title
- `category` (VARCHAR): Category
- `domain` (VARCHAR): Domain
- `confidence` (FLOAT): Confidence score
- `usage_count` (INT64): Usage tracking
- `created_at` (INT64): Timestamp
- `serialized_principle` (VARCHAR): Full Principle protobuf

## Performance Considerations

- Smaller collection than episodes (consolidated knowledge)
- Fast similarity search with IVF_FLAT index
- Usage tracking for relevance scoring
- Domain-specific retrieval for efficiency

## Dependencies

- **pymilvus**: Milvus Python SDK
- **sentence-transformers**: Embedding generation
- **scikit-learn**: Clustering for consolidation
- **protobuf**: Principle schema
- **aiohttp**: Async HTTP server
- **pydantic**: Configuration validation
- **structlog**: Structured logging

## Monitoring

The Semantic Memory Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{service="semantic-memory",method,endpoint,status}` - Total requests
- `http_request_duration_seconds{service="semantic-memory",method,endpoint}` - Request latency histogram
- `http_requests_in_progress{service="semantic-memory",method,endpoint}` - In-progress requests

**Service Health**:
- `service_up{service="semantic-memory"}` - Health status (1=healthy, 0=unhealthy)
- `service_info{service="semantic-memory",version="1.0.0",tier="memory"}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "semantic-memory",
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
  "service": "semantic-memory",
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
rate(http_requests_total{service="semantic-memory"}[5m])

# Error rate
rate(http_requests_total{service="semantic-memory",status=~"5.."}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{service="semantic-memory"}[5m]))
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for Semantic Memory Service
- Memory tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get semantic-memory metrics
curl http://localhost:8012/api/v1/services/semantic-memory

# Get memory tier overview
curl http://localhost:8012/api/v1/tiers/memory
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All semantic-memory logs
{service="semantic-memory"}

# Error logs only
{service="semantic-memory"} | json | level="ERROR"

# Specific events
{service="semantic-memory"} | json | event="request_processed"

# Average latency
avg_over_time({service="semantic-memory"} | json | unwrap duration [5m])
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.

## Future Enhancements

- [ ] Confidence decay over time
- [ ] Automatic principle merging
- [ ] Hierarchical principle organization
- [ ] Cross-domain principle transfer
- [ ] A/B testing of principles
- [ ] Principle effectiveness metrics
- [ ] Version control for principles
- [ ] Collaborative filtering for recommendations
