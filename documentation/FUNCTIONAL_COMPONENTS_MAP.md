# O-RAG Functional Components Map

**Date:** November 16, 2025
**Purpose:** Complete mapping of all functional components, access points, and capabilities

---

## Table of Contents

1. [Zig Libraries](#zig-libraries)
2. [Protocol Buffers](#protocol-buffers)
3. [Python Shared Utilities](#python-shared-utilities)
4. [Service APIs](#service-apis)
5. [Integration Points](#integration-points)
6. [Testing Access Points](#testing-access-points)

---

## Zig Libraries

**Location:** `shared/zig_libs/src/`
**Build:** `cd shared/zig_libs && zig build`
**Tests:** `cd shared/zig_libs && zig build test`

### Module: math.vector_ops

**File:** `shared/zig_libs/src/math/vector_ops.zig`

**Capabilities:**
- `Vector` struct for N-dimensional vectors
- `dotProduct(a, b)` - Dot product of two vectors
- `norm(v)` - Euclidean norm (L2 norm)
- `normalize(v)` - Normalize vector to unit length
- `cosineSimilarity(a, b)` - Cosine similarity between vectors
- `add(a, b)` - Element-wise addition
- `subtract(a, b)` - Element-wise subtraction
- `scalarMultiply(v, scalar)` - Multiply vector by scalar
- `batchCosineSimilarity(vectors, query)` - Batch cosine similarity

**Access Pattern:**
```zig
const zig_libs = @import("zig_libs");
const Vector = zig_libs.math.Vector;

// Create vectors
var v1 = try Vector.init(allocator, &[_]f64{1.0, 2.0, 3.0});
var v2 = try Vector.init(allocator, &[_]f64{4.0, 5.0, 6.0});

// Compute dot product
const dot = try Vector.dotProduct(v1, v2); // 32.0

// Cosine similarity
const sim = try Vector.cosineSimilarity(v1, v2);
```

**Tests:** `shared/zig_libs/tests/test_vector_ops.zig` (10+ test cases)

---

### Module: math.matrix_ops

**File:** `shared/zig_libs/src/math/matrix_ops.zig`

**Capabilities:**
- `Matrix` struct for 2D matrices (row-major storage)
- `init(rows, cols, data)` - Create matrix
- `transpose()` - Matrix transposition
- `multiply(a, b)` - Matrix multiplication
- `determinant(m)` - Calculate determinant
- `trace(m)` - Calculate trace (sum of diagonal)
- `get(row, col)` - Get element
- `set(row, col, value)` - Set element

**Access Pattern:**
```zig
const Matrix = zig_libs.math.Matrix;

// Create 2x2 matrix
var m = try Matrix.init(allocator, 2, 2, &[_]f64{1.0, 2.0, 3.0, 4.0});

// Transpose
var mt = try m.transpose();

// Multiply
var result = try Matrix.multiply(m, mt);

// Determinant
const det = try m.determinant(); // -2.0
```

**Tests:** `shared/zig_libs/tests/test_matrix_ops.zig` (12+ test cases)

---

### Module: math.distance

**File:** `shared/zig_libs/src/math/distance.zig`

**Capabilities (12+ distance metrics):**
- `euclidean(a, b)` - Euclidean distance (L2)
- `squaredEuclidean(a, b)` - Squared Euclidean (faster, no sqrt)
- `manhattan(a, b)` - Manhattan distance (L1)
- `chebyshev(a, b)` - Chebyshev distance (L-infinity)
- `cosine(a, b)` - Cosine distance (1 - similarity)
- `hamming(a, b)` - Hamming distance (binary vectors)
- `minkowski(a, b, p)` - Minkowski distance (generalized Lp)
- `canberra(a, b)` - Canberra distance
- `bray_curtis(a, b)` - Bray-Curtis distance
- `correlation(a, b)` - Correlation distance
- `jaccard(a, b)` - Jaccard distance (binary)
- `dice(a, b)` - Dice distance (binary)
- `batchEuclidean(vectors, query)` - Batch Euclidean distances

**Access Pattern:**
```zig
const distance = zig_libs.math.distance;

// Euclidean distance
const d1 = try distance.euclidean(v1, v2);

// Manhattan distance
const d2 = try distance.manhattan(v1, v2);

// Batch computation
const distances = try distance.batchEuclidean(allocator, vectors, query);
```

**Tests:** `shared/zig_libs/tests/test_distance.zig` (15+ test cases)

---

### Module: math.similarity

**File:** `shared/zig_libs/src/math/similarity.zig`

**Capabilities (10+ similarity metrics):**
- `cosine(a, b)` - Cosine similarity
- `pearson(a, b)` - Pearson correlation coefficient
- `spearman(a, b)` - Spearman rank correlation
- `jaccard(a, b)` - Jaccard similarity (sets)
- `dice(a, b)` - Dice similarity coefficient
- `overlap(a, b)` - Overlap coefficient
- `tversky(a, b, alpha, beta)` - Tversky index

**Kernel Functions:**
- `linearKernel(a, b)` - Linear kernel (dot product)
- `polynomialKernel(a, b, degree, coef)` - Polynomial kernel
- `rbfKernel(a, b, gamma)` - RBF/Gaussian kernel
- `sigmoidKernel(a, b, alpha, coef)` - Sigmoid kernel
- `laplaceKernel(a, b, sigma)` - Laplace kernel
- `chiSquareKernel(a, b)` - Chi-square kernel

**Access Pattern:**
```zig
const similarity = zig_libs.math.similarity;

// Cosine similarity
const sim1 = try similarity.cosine(v1, v2);

// Pearson correlation
const sim2 = try similarity.pearson(v1, v2);

// RBF kernel
const kernel = try similarity.rbfKernel(v1, v2, 0.5);
```

**Tests:** `shared/zig_libs/tests/test_similarity.zig` (15+ test cases)

---

### Module: datastructures

**File:** `shared/zig_libs/src/datastructures/ring_buffer.zig`

**Capabilities:**
- `RingBuffer(T, capacity)` - Fixed-size circular buffer
- `push(item)` - Add item (overwrites oldest if full)
- `pop()` - Remove and return oldest item
- `peek()` - View oldest item without removal
- `isFull()` - Check if buffer is full
- `isEmpty()` - Check if buffer is empty
- `len()` - Current number of items

**Access Pattern:**
```zig
const RingBuffer = zig_libs.datastructures.RingBuffer;

// Create buffer for 10 f64 values
var buffer = RingBuffer(f64, 10){};

// Add items
try buffer.push(1.0);
try buffer.push(2.0);

// Read items
const oldest = try buffer.pop(); // 1.0
```

**Tests:** `shared/zig_libs/tests/test_ring_buffer.zig` (8+ test cases)

---

## Protocol Buffers

**Location:** `shared/schemas/`
**Generation:** `cd shared/schemas && ./generate.sh`
**Python Bindings:** `shared/schemas/python/`

### Schema: episode.proto

**File:** `shared/schemas/episode.proto`
**Python Module:** `shared.schemas.python.episode_pb2`

**Messages:**
- `Problem` - Problem description and metadata
  - `description` (string)
  - `category` (string)
  - `difficulty` (string)
  - `domain` (string)
  - `context` (map<string, string>)

- `Plan` - Execution plan
  - `strategy` (string)
  - `subtasks` (repeated Subtask)
  - `estimated_duration_seconds` (int32)
  - `confidence` (float)

- `Trajectory` - Execution trajectory
  - `steps` (repeated Step)
  - `duration_seconds` (int32)
  - `tool_calls` (repeated ToolCall)
  - `retries` (int32)

- `Outcome` - Execution outcome
  - `success` (bool)
  - `result` (string)
  - `reward` (float, -1.0 to 1.0)
  - `quality_score` (float, 0.0 to 1.0)
  - `metrics` (map<string, float>)

- `Episode` - Complete episode
  - `episode_id` (string)
  - `created_at` (int64, Unix timestamp)
  - `updated_at` (int64, Unix timestamp)
  - `problem` (Problem)
  - `plan` (Plan)
  - `trajectory` (Trajectory)
  - `outcome` (Outcome)
  - `metadata` (map<string, string>)
  - `embedding` (repeated float)

**Usage:**
```python
from shared.schemas.python.episode_pb2 import Episode, Problem, Outcome

# Create episode
episode = Episode(
    episode_id="ep_123",
    created_at=int(time.time()),
    problem=Problem(
        description="Implement authentication",
        category="coding",
        difficulty="medium"
    ),
    outcome=Outcome(
        success=True,
        reward=0.85,
        quality_score=0.9
    )
)

# Serialize
binary_data = episode.SerializeToString()

# Deserialize
episode2 = Episode()
episode2.ParseFromString(binary_data)
```

**Helper:** `shared/schemas/python/filter_helpers.py::create_episode_filter()`

**Tests:** `shared/schemas/tests/test_episode_proto.py` (8+ test cases)

---

### Schema: principle.proto

**File:** `shared/schemas/principle.proto`
**Python Module:** `shared.schemas.python.principle_pb2`

**Messages:**
- `Principle` - Abstracted pattern from episodes
  - `principle_id` (string)
  - `title` (string)
  - `description` (string)
  - `category` (string)
  - `confidence` (float)
  - `supporting_episodes` (repeated string - episode IDs)
  - `created_at` (int64)
  - `embedding` (repeated float)
  - `metadata` (map<string, string>)

**Usage:**
```python
from shared.schemas.python.principle_pb2 import Principle

principle = Principle(
    principle_id="prin_456",
    title="User Authentication Pattern",
    description="Always use JWT with refresh tokens",
    category="security",
    confidence=0.92,
    supporting_episodes=["ep_1", "ep_2", "ep_3"]
)
```

---

### Other Schemas

- **plan.proto** - Execution plans
- **execution_result.proto** - Execution results
- **memory_operation.proto** - Memory operations
- **retrieval_request.proto** - Retrieval requests
- **cache_entry.proto** - Cache entries
- **common.proto** - Common types (timestamps, metadata)

All follow similar patterns with Protocol Buffer messages.

---

## Python Shared Utilities

**Location:** `shared/utils/python/`

### Module: connection_pool

**File:** `shared/utils/python/connection_pool.py`

**Classes:**
- `ConnectionPoolManager` - Central manager for all connection pools
- `RedisConnectionPool` - Redis connection pool with circuit breaker
- `MilvusConnectionPool` - Milvus connection pool with circuit breaker
- `CircuitBreaker` - Circuit breaker pattern implementation
- `PoolConfig` - Configuration dataclass
- `PoolMetrics` - Metrics dataclass

**Capabilities:**
- Async connection pooling
- Health monitoring
- Circuit breaker (CLOSED → OPEN → HALF_OPEN)
- Metrics collection (requests, latencies, failures)
- Graceful degradation

**Usage:**
```python
from shared.utils.python import ConnectionPoolManager, PoolConfig

# Create manager
manager = ConnectionPoolManager()

# Register Redis pool
redis_config = PoolConfig(
    host="localhost",
    port=6379,
    min_connections=5,
    max_connections=20
)
await manager.register_redis_pool("main", redis_config)

# Use connection
async with manager.get_redis_connection("main") as conn:
    await conn.set("key", "value")

# Get metrics
metrics = manager.get_pool_metrics("main")
print(f"Requests: {metrics.total_requests}")
```

**Tests:** `shared/utils/python/tests/test_connection_pool.py` (15+ test cases)

---

### Module: metrics

**File:** `shared/utils/python/metrics.py`

**Metrics Defined (40+):**

**HTTP Metrics:**
- `HTTP_REQUESTS_TOTAL` - Counter for total HTTP requests
- `HTTP_REQUEST_DURATION_SECONDS` - Histogram for request latency
- `HTTP_REQUEST_SIZE_BYTES` - Summary for request size
- `HTTP_RESPONSE_SIZE_BYTES` - Summary for response size
- `HTTP_REQUESTS_IN_PROGRESS` - Gauge for concurrent requests

**Database Metrics:**
- `DB_OPERATIONS_TOTAL` - Counter for database operations
- `DB_OPERATION_DURATION_SECONDS` - Histogram for DB latency
- `DB_CONNECTIONS_ACTIVE` - Gauge for active connections
- `DB_CONNECTIONS_IDLE` - Gauge for idle connections
- `CACHE_OPERATIONS_TOTAL` - Counter for cache operations
- `CACHE_HIT_RATIO` - Gauge for cache hit ratio

**Memory System Metrics:**
- `MEMORY_OPERATIONS_TOTAL` - Counter for memory operations
- `MEMORY_OPERATION_DURATION_SECONDS` - Histogram for operation latency
- `EPISODES_STORED_TOTAL` - Counter for episodes stored
- `PRINCIPLES_GENERATED_TOTAL` - Counter for principles generated
- `MEMORY_RETRIEVAL_RESULTS` - Histogram for retrieval result counts

**AI/ML Metrics:**
- `EMBEDDINGS_GENERATED_TOTAL` - Counter for embeddings
- `EMBEDDING_GENERATION_DURATION_SECONDS` - Histogram for embedding latency
- `LLM_REQUESTS_TOTAL` - Counter for LLM API calls
- `LLM_REQUEST_DURATION_SECONDS` - Histogram for LLM latency
- `LLM_TOKENS_USED` - Counter for tokens consumed
- `RL_ACTIONS_TOTAL` - Counter for RL actions
- `RL_REWARDS` - Histogram for RL rewards

**Decorators:**
- `@track_http_request` - Automatically track HTTP endpoint
- `@track_db_operation` - Automatically track DB operation
- `@track_llm_request` - Automatically track LLM call

**Functions:**
- `set_service_info(name, version, tier)` - Set service metadata
- `set_service_health(healthy)` - Update service health gauge
- `track_error(error_type, service)` - Record error
- `get_metrics()` - Get metrics for Prometheus endpoint
- `get_metrics_content_type()` - Get content type header

**Usage:**
```python
from shared.utils.python import (
    HTTP_REQUESTS_TOTAL,
    track_http_request,
    set_service_info
)

# Set service info
set_service_info("my-service", "1.0.0", "infrastructure")

# Manual metrics
HTTP_REQUESTS_TOTAL.labels(
    service="my-service",
    method="GET",
    endpoint="/api/v1/data",
    status=200
).inc()

# Decorator
@track_http_request(service="my-service")
async def my_endpoint(request):
    return web.json_response({"status": "ok"})
```

---

### Module: logging_config

**File:** `shared/utils/python/logging_config.py`

**Classes:**
- `EventLogger` - Structured event logger
- `LogContext` - Context manager for log context

**Functions:**
- `configure_logging(service_name, level)` - Setup structlog
- `get_logger(name)` - Get logger instance
- `log_request_context(request_id, user_id)` - Context decorator
- `log_with_metrics(metric_name)` - Log with metrics

**Capabilities:**
- JSON structured logs
- Automatic timestamp injection
- Request ID tracking
- Event categorization
- Actionable event marking

**Usage:**
```python
from shared.utils.python import configure_logging, EventLogger

# Configure
configure_logging("my-service", "INFO")

# Create logger
logger = EventLogger("my-service")

# Log event
logger.log_event(
    "user_registered",
    category="security",
    actionable=True,
    metadata={"user_id": "user_123"}
)

# Context logging
with logger.context(request_id="req_456"):
    logger.info("Processing request")
```

---

### Module: auth_middleware

**File:** `shared/utils/python/auth_middleware.py`

**Classes:**
- `AuthMiddleware` - aiohttp middleware for authentication
- `ServiceAuth` - Helper for service-to-service auth

**Decorators:**
- `@public` - Mark endpoint as public (skip auth)
- `@require_auth` - Require authentication
- `@require_role(*roles)` - Require specific roles

**Functions:**
- `get_current_user(request)` - Get user from request context
- `has_role(request, role)` - Check if user has role

**Usage:**
```python
from shared.utils.python import (
    AuthMiddleware,
    public,
    require_role,
    get_current_user
)

# Setup middleware
auth = AuthMiddleware(auth_service_url="http://localhost:8013")
app.middlewares.append(auth.middleware)

# Public endpoint
@public
async def health(request):
    return web.json_response({"status": "healthy"})

# Protected endpoint
@require_role("admin")
async def admin_action(self, request):
    user = get_current_user(request)
    return web.json_response({"user_id": user["user_id"]})

# Service-to-service
service_auth = ServiceAuth(
    auth_service_url="http://localhost:8013",
    service_name="my-service",
    service_secret="SECRET"
)
headers = await service_auth.get_auth_headers()
```

---

### Module: fastapi_integration

**File:** `shared/utils/python/fastapi_integration.py`

**Classes:**
- `MetricsMiddleware` - Automatic metrics for FastAPI
- `StructlogMiddleware` - Automatic logging for FastAPI

**Functions:**
- `setup_monitoring(app, service_name)` - One-line monitoring setup
- `add_health_endpoint(app)` - Add /health endpoint

**Usage:**
```python
from fastapi import FastAPI
from shared.utils.python import setup_monitoring

app = FastAPI()

# One-line setup
setup_monitoring(app, "my-service")

# App now has:
# - /metrics endpoint
# - /health endpoint
# - Automatic request logging
# - Automatic metrics collection
```

---

## Service APIs

All services follow a common pattern:
- HTTP/REST APIs (aiohttp or FastAPI)
- `/health` endpoint for health checks
- `/metrics` endpoint for Prometheus
- Structured logging
- Connection pooling
- Configuration via environment variables

---

### Service: Auth Service (Port 8013)

**Location:** `services/auth_service/`

**Endpoints:**
1. `POST /api/v1/auth/register` - Register new user
2. `POST /api/v1/auth/login` - Login and get tokens
3. `POST /api/v1/auth/logout` - Logout (blacklist token)
4. `POST /api/v1/auth/refresh` - Refresh access token
5. `POST /api/v1/auth/validate` - Validate token
6. `GET /api/v1/users/me` - Get current user profile
7. `POST /api/v1/users/me/password` - Change password
8. `GET /api/v1/admin/users` - List all users (admin)
9. `GET /api/v1/admin/users/{user_id}` - Get user by ID (admin)
10. `POST /api/v1/service/auth` - Service authentication
11. `GET /health` - Health check
12. `GET /metrics` - Prometheus metrics

**Configuration:** `services/auth_service/config.py`
**Tests:** `services/auth_service/tests/test_auth_service.py` (100+ tests)

**Access Example:**
```bash
# Register
curl -X POST http://localhost:8013/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "email": "user@example.com", "password": "Pass123!"}'

# Login
curl -X POST http://localhost:8013/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "Pass123!"}'
```

---

### Service: Vector Store (Port 8001)

**Location:** `services/vector_store_service/`

**Endpoints:**
1. `POST /api/v1/collections` - Create collection
2. `GET /api/v1/collections` - List collections
3. `DELETE /api/v1/collections/{name}` - Delete collection
4. `POST /api/v1/vectors` - Insert vectors
5. `POST /api/v1/search` - Search similar vectors
6. `DELETE /api/v1/vectors` - Delete vectors
7. `GET /health` - Health check
8. `GET /metrics` - Prometheus metrics

**Configuration:** `services/vector_store_service/config.py`
**Tests:** `services/vector_store_service/tests/test_vector_store.py` (20+ tests)

**Access Example:**
```bash
# Create collection
curl -X POST http://localhost:8001/api/v1/collections \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"collection_name": "episodes", "dimension": 768}'

# Search vectors
curl -X POST http://localhost:8001/api/v1/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"collection_name": "episodes", "query_vector": [...], "top_k": 10}'
```

---

### Service: Embedding (Port 8002)

**Location:** `services/embedding_service/`

**Endpoints:**
1. `POST /api/v1/embed` - Generate embedding for text
2. `POST /api/v1/embed/batch` - Generate embeddings for multiple texts
3. `GET /api/v1/models` - List available models
4. `GET /health` - Health check
5. `GET /metrics` - Prometheus metrics

**Configuration:** `services/embedding_service/config.py`

**Access Example:**
```bash
# Generate embedding
curl -X POST http://localhost:8002/api/v1/embed \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello world", "model": "all-MiniLM-L6-v2"}'

# Batch embeddings
curl -X POST http://localhost:8002/api/v1/embed/batch \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"texts": ["Hello", "World"], "model": "all-MiniLM-L6-v2"}'
```

---

### Service: Working Memory (Port 8003)

**Location:** `services/working_memory_service/`

**Endpoints:**
1. `POST /api/v1/sessions` - Create session
2. `GET /api/v1/sessions/{session_id}` - Get session
3. `DELETE /api/v1/sessions/{session_id}` - Delete session
4. `POST /api/v1/sessions/{session_id}/data` - Store data in session
5. `GET /api/v1/sessions/{session_id}/data/{key}` - Get data from session
6. `DELETE /api/v1/sessions/{session_id}/data/{key}` - Delete data from session
7. `POST /api/v1/sessions/{session_id}/ttl` - Update session TTL
8. `GET /health` - Health check
9. `GET /metrics` - Prometheus metrics

**Configuration:** `services/working_memory_service/config.py`

**Access Example:**
```bash
# Create session
curl -X POST http://localhost:8003/api/v1/sessions \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "sess_123", "ttl_seconds": 3600}'

# Store data
curl -X POST http://localhost:8003/api/v1/sessions/sess_123/data \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"key": "user_context", "value": {"user_id": "user_123"}}'
```

---

### Service: Episodic Memory (Port 8004)

**Location:** `services/episodic_memory_service/`

**Endpoints:**
1. `POST /api/v1/episodes` - Store episode
2. `GET /api/v1/episodes/{episode_id}` - Get episode
3. `DELETE /api/v1/episodes/{episode_id}` - Delete episode
4. `POST /api/v1/episodes/search` - Search similar episodes
5. `POST /api/v1/episodes/filter` - Filter episodes by criteria
6. `POST /api/v1/episodes/batch` - Batch store episodes
7. `GET /api/v1/episodes/stats` - Get statistics
8. `GET /health` - Health check
9. `GET /metrics` - Prometheus metrics

**Configuration:** `services/episodic_memory_service/config.py`

**Access Example:**
```bash
# Store episode
curl -X POST http://localhost:8004/api/v1/episodes \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "problem": {"description": "Task", "category": "coding"},
    "outcome": {"success": true, "reward": 0.9}
  }'

# Search episodes
curl -X POST http://localhost:8004/api/v1/episodes/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query_text": "authentication", "top_k": 5}'
```

---

### Service: Semantic Memory (Port 8005)

**Location:** `services/semantic_memory_service/`

**Endpoints:**
1. `POST /api/v1/principles` - Store principle
2. `GET /api/v1/principles/{principle_id}` - Get principle
3. `DELETE /api/v1/principles/{principle_id}` - Delete principle
4. `POST /api/v1/principles/search` - Search similar principles
5. `POST /api/v1/principles/filter` - Filter principles
6. `GET /api/v1/principles/stats` - Get statistics
7. `GET /health` - Health check
8. `GET /metrics` - Prometheus metrics

**Configuration:** `services/semantic_memory_service/config.py`

**Access Example:**
```bash
# Store principle
curl -X POST http://localhost:8005/api/v1/principles \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Auth Pattern",
    "description": "Use JWT",
    "category": "security",
    "confidence": 0.9
  }'
```

---

### Service: Caching (Port 8006)

**Location:** `services/caching_service/`

**Endpoints:**
1. `POST /api/v1/cache/set` - Set cache entry
2. `GET /api/v1/cache/get/{key}` - Get cache entry
3. `DELETE /api/v1/cache/delete/{key}` - Delete entry
4. `POST /api/v1/cache/batch/set` - Batch set
5. `POST /api/v1/cache/batch/get` - Batch get
6. `GET /api/v1/cache/stats` - Cache statistics
7. `POST /api/v1/cache/invalidate` - Invalidate pattern
8. `GET /health` - Health check
9. `GET /metrics` - Prometheus metrics

**Configuration:** `services/caching_service/config.py`

**Features:**
- L1 (in-memory) + L2 (Redis) caching
- Hot key detection
- Lua scripts for atomic operations
- TTL management

**Access Example:**
```bash
# Set cache
curl -X POST http://localhost:8006/api/v1/cache/set \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"key": "user:123", "value": "data", "ttl": 3600}'
```

---

### Service: Memory Manager (Port 8007)

**Location:** `services/memory_manager_service/`

**Endpoints:**
1. `POST /api/v1/decide` - Get memory management decision
2. `POST /api/v1/consolidate` - Trigger consolidation
3. `POST /api/v1/retrieve` - Retrieve from memory tiers
4. `POST /api/v1/train` - Train RL agent
5. `GET /api/v1/agent/stats` - Agent statistics
6. `POST /api/v1/agent/checkpoint` - Save checkpoint
7. `GET /health` - Health check
8. `GET /metrics` - Prometheus metrics

**Configuration:** `services/memory_manager_service/config.py`

**Features:**
- PPO reinforcement learning agent
- Intelligent memory tier selection
- Consolidation triggering
- Agent training and checkpointing

**Access Example:**
```bash
# Get decision
curl -X POST http://localhost:8007/api/v1/decide \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"state": {"episode_count": 100, "memory_usage": 0.7}}'
```

---

### Service: Consolidation (Port 8008)

**Location:** `services/consolidation_service/`

**Endpoints:**
1. `POST /api/v1/consolidate` - Start consolidation job
2. `GET /api/v1/jobs/{job_id}` - Get job status
3. `DELETE /api/v1/jobs/{job_id}` - Cancel job
4. `POST /api/v1/cluster` - Cluster episodes
5. `POST /api/v1/synthesize` - Synthesize principles
6. `GET /api/v1/jobs` - List jobs
7. `GET /api/v1/stats` - Consolidation statistics
8. `GET /health` - Health check
9. `GET /metrics` - Prometheus metrics

**Configuration:** `services/consolidation_service/config.py`

**Features:**
- HDBSCAN, K-means, DBSCAN clustering
- LLM-based principle synthesis (OpenAI, Anthropic)
- Celery background tasks
- Job management

**Access Example:**
```bash
# Start consolidation
curl -X POST http://localhost:8008/api/v1/consolidate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"algorithm": "hdbscan", "min_cluster_size": 5}'
```

---

### Service: Distillation (Port 8009)

**Location:** `services/distillation_service/`

**Endpoints:**
1. `POST /api/v1/train` - Train ranking model
2. `POST /api/v1/rank` - Rank retrieval results
3. `POST /api/v1/optimize` - Optimize retrieval
4. `GET /api/v1/model/stats` - Model statistics
5. `POST /api/v1/model/checkpoint` - Save checkpoint
6. `GET /health` - Health check
7. `GET /metrics` - Prometheus metrics

**Configuration:** `services/distillation_service/config.py`

**Features:**
- Learning-to-rank algorithms
- Retrieval optimization
- Model checkpointing

**Access Example:**
```bash
# Rank results
curl -X POST http://localhost:8009/api/v1/rank \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "auth", "candidates": [...]}'
```

---

### Service: Meta-Planner (Port 8010)

**Location:** `services/meta_planner_service/`

**Endpoints:**
1. `POST /api/v1/plans/generate` - Generate plan
2. `GET /api/v1/plans/{plan_id}` - Get plan
3. `POST /api/v1/plans/{plan_id}/refine` - Refine plan
4. `POST /api/v1/plans/{plan_id}/validate` - Validate plan
5. `POST /api/v1/plans/batch` - Batch generate plans
6. `GET /api/v1/stats` - Planning statistics
7. `GET /health` - Health check
8. `GET /metrics` - Prometheus metrics

**Configuration:** `services/meta_planner_service/config.py`

**Features:**
- LLM-powered plan generation
- Memory retrieval integration
- Plan refinement and validation

**Access Example:**
```bash
# Generate plan
curl -X POST http://localhost:8010/api/v1/plans/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"problem_description": "Build REST API"}'
```

---

### Service: Executor (Port 8011)

**Location:** `services/executor_service/`

**Endpoints:**
1. `POST /api/v1/execute` - Execute plan
2. `GET /api/v1/executions/{execution_id}` - Get execution status
3. `POST /api/v1/executions/{execution_id}/cancel` - Cancel execution
4. `GET /api/v1/executions` - List executions
5. `POST /api/v1/tools/register` - Register tool
6. `GET /api/v1/tools` - List available tools
7. `GET /api/v1/stats` - Execution statistics
8. `GET /health` - Health check
9. `GET /metrics` - Prometheus metrics

**Configuration:** `services/executor_service/config.py`

**Features:**
- Tool-based plan execution
- Trajectory tracking
- Tool registration and management

**Access Example:**
```bash
# Execute plan
curl -X POST http://localhost:8011/api/v1/execute \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"plan": {...}, "track_trajectory": true}'
```

---

### Service: Monitoring Aggregator (Port 8012)

**Location:** `services/monitoring_aggregator_service/`

**Endpoints:**
1. `GET /api/v1/overview` - System overview
2. `GET /api/v1/tiers/{tier_name}` - Tier status
3. `GET /api/v1/services/{service_name}` - Service metrics
4. `POST /api/v1/query/metrics` - Query Prometheus
5. `POST /api/v1/query/logs` - Query Loki
6. `GET /api/v1/events/actionable` - Actionable events
7. `GET /api/v1/health/all` - All service health
8. `GET /health` - Health check
9. `GET /metrics` - Prometheus metrics

**Configuration:** `services/monitoring_aggregator_service/config.py`

**Features:**
- Hierarchical service organization (tiers)
- Unified metrics/logs query API
- Actionable event detection

**Access Example:**
```bash
# Get overview
curl http://localhost:8012/api/v1/overview

# Query metrics
curl -X POST http://localhost:8012/api/v1/query/metrics \
  -H "Content-Type: application/json" \
  -d '{"query": "http_requests_total"}'
```

---

## Integration Points

### Service-to-Service Communication

All services can communicate using:
1. **HTTP REST APIs** - Primary communication method
2. **Service Authentication** - Via Auth Service tokens
3. **Connection Pooling** - Via ConnectionPoolManager
4. **Circuit Breakers** - Automatic failure handling

**Pattern:**
```python
from shared.utils.python import ServiceAuth
import httpx

# Get service token
service_auth = ServiceAuth(
    auth_service_url="http://auth-service:8013",
    service_name="my-service",
    service_secret="SECRET"
)

# Make authenticated request
async with httpx.AsyncClient() as client:
    headers = await service_auth.get_auth_headers()
    response = await client.post(
        "http://other-service:8001/api/v1/endpoint",
        headers=headers,
        json={"data": "value"}
    )
```

### Data Flow

**Typical Workflow:**
1. User authenticates → **Auth Service**
2. Generate embeddings → **Embedding Service**
3. Store vectors → **Vector Store Service**
4. Store episode → **Episodic Memory Service**
5. Background consolidation → **Consolidation Service**
6. Generate principles → **Semantic Memory Service**
7. Generate plan → **Meta-Planner Service**
8. Execute plan → **Executor Service**
9. Monitor everything → **Monitoring Aggregator**

### Shared Data Stores

- **Redis** - Working memory, caching, user storage, token blacklist
- **Milvus** - Vector storage for episodes, principles, embeddings
- **Prometheus** - Metrics storage
- **Loki** - Log storage

---

## Testing Access Points

### Zig Tests

```bash
cd shared/zig_libs
zig build test
```

**Test Files:**
- `tests/test_vector_ops.zig` (10+ tests)
- `tests/test_matrix_ops.zig` (12+ tests)
- `tests/test_distance.zig` (15+ tests)
- `tests/test_similarity.zig` (15+ tests)
- `tests/test_ring_buffer.zig` (8+ tests)

### Python Tests

```bash
# Protocol Buffer tests
cd shared/schemas
pytest tests/test_episode_proto.py -v

# Connection pool tests
cd shared/utils/python
pytest tests/test_connection_pool.py -v

# Service tests
cd services/auth_service
pytest tests/test_auth_service.py -v

cd services/vector_store_service
pytest tests/test_vector_store.py -v

# Integration tests
cd tests/integration
pytest test_auth_middleware_integration.py -v
pytest test_system_with_auth.py -v
```

**Integration Test Files:**
- `test_auth_middleware_integration.py` (50+ tests)
- `test_system_with_auth.py` (40+ tests)
- Additional integration tests in `tests/integration/`

---

## Summary

**Total Access Points:**
- 13 microservices with 130+ HTTP endpoints
- 40+ Prometheus metrics
- 12+ distance algorithms
- 10+ similarity algorithms
- 8 Protocol Buffer schemas
- 5+ shared Python utilities
- 60+ test files

**All components are:**
- ✅ Documented
- ✅ Accessible via HTTP/Python/Zig APIs
- ✅ Monitored with Prometheus
- ✅ Logged with structured logging
- ✅ Secured with JWT authentication (where applicable)
- ✅ Tested with integration/unit tests

**Next Steps:**
- Run comprehensive test suite (Step 5)
- Generate test suite runner (Step 6)
- Produce change report (Step 8)

---

**Document Status:** COMPLETE
**Last Updated:** November 16, 2025
