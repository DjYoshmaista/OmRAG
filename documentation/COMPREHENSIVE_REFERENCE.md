# Omega-RAG (O-RAG) Comprehensive Reference

**Version**: 1.0
**Last Updated**: 2025-11-13
**Status**: Phase 3 Complete, Phase 4 In Progress

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Shared Libraries](#shared-libraries)
4. [Protocol Buffers](#protocol-buffers)
5. [Services](#services)
6. [Infrastructure](#infrastructure)
7. [Testing](#testing)
8. [Deployment](#deployment)
9. [Development Workflow](#development-workflow)

---

## System Overview

### Purpose

Omega-RAG (O-RAG) is a production-grade Retrieval-Augmented Generation (RAG) system implementing a cognitive-inspired three-tiered memory architecture with reinforcement learning-powered memory management.

### Key Features

- **High-Performance Computing**: Zig libraries for performance-critical vector/matrix operations
- **Machine Learning Integration**: Python for ML/AI orchestration and model serving
- **Three-Tiered Memory**: Working Memory (session), Episodic Memory (experiences), Semantic Memory (knowledge)
- **Reinforcement Learning**: PPO agent for intelligent memory management decisions
- **Microservices Architecture**: 12 independent services with HTTP APIs
- **Vector Similarity Search**: Milvus for embedding-based retrieval
- **Multi-Layer Caching**: L1 (in-memory) + L2 (Redis) with intelligent promotion
- **Background Processing**: Celery for async consolidation and maintenance
- **Cross-Language Communication**: Protocol Buffers for type-safe serialization

### Design Philosophy

1. **Right Tool for the Job**: Zig for performance, Python for ML/orchestration
2. **Fault Tolerance**: Circuit breakers, health checks, graceful degradation
3. **Scalability**: Independent service scaling, connection pooling, async processing
4. **Observability**: Structured logging, metrics, distributed tracing
5. **Developer Experience**: Comprehensive docs, testing infrastructure, local dev setup

---

## Architecture

### High-Level Structure

```
┌─────────────────────────────────────────────────────────────┐
│                        API Gateway                          │
│                   (Zig - Port 8000)                        │
│  Routing • Rate Limiting • Auth • Request Validation      │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼─────────┐      ┌───────▼─────────┐
│ Infrastructure  │      │ Memory Tiers    │
│   Services      │      │   Services      │
├─────────────────┤      ├─────────────────┤
│ • Vector Store  │      │ • Working Mem   │
│ • Embedding     │      │ • Episodic Mem  │
│ • Caching       │      │ • Semantic Mem  │
└─────────────────┘      └─────────────────┘
        │                         │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  Intelligence Layer     │
        ├─────────────────────────┤
        │ • Memory Manager (RL)   │
        │ • Consolidation         │
        │ • Distillation          │
        └─────────────────────────┘
```

### Data Flow

**Storage Flow**:
```
User Input → Embedding Service → Vector Store Service → Milvus
                                                       → Caching Service → Redis
```

**Retrieval Flow**:
```
Query → Embedding Service → Vector Store Service → Milvus
                         → Caching Service (check) → Redis
      → Ranking/Reranking → Results
```

**Memory Management Flow**:
```
Memory Services → Metrics → Memory Manager (RL Agent)
                         → Action Prediction
                         → Execute Action (consolidate/cleanup/cache)
```

**Consolidation Flow**:
```
Episodic Memory → Consolidation Service → Clustering (HDBSCAN)
                                       → LLM Synthesis
                                       → Semantic Memory
```

### Technology Stack

| Layer | Technologies |
|-------|-------------|
| **Performance** | Zig 0.11+, SIMD operations, manual memory management |
| **ML/AI** | Python 3.11+, PyTorch, Transformers, ONNX Runtime |
| **Vector DB** | Milvus 2.3+, etcd, MinIO |
| **Caching** | Redis 7+, Lua scripts |
| **Message Queue** | Celery + Redis broker |
| **Serialization** | Protocol Buffers 3 |
| **Web Framework** | aiohttp (Python), Zig HTTP (custom) |
| **Orchestration** | Docker, Docker Compose, Kubernetes (planned) |
| **Monitoring** | Prometheus, Grafana, Jaeger, Loki (planned) |

---

## Shared Libraries

### Zig Math Library (`shared/zig_libs/`)

The Zig library provides high-performance mathematical operations used across all services.

#### Structure

```
shared/zig_libs/
├── src/
│   ├── root.zig              # Library entry point, exports all modules
│   ├── math/
│   │   ├── vector_ops.zig    # Vector operations
│   │   ├── matrix_ops.zig    # Matrix operations
│   │   ├── distance.zig      # Distance metrics
│   │   └── similarity.zig    # Similarity algorithms
│   └── datastructures/
│       └── ring_buffer.zig   # Ring buffer implementation
├── tests/                     # Test files
└── build.zig                 # Build configuration
```

#### Vector Operations (`math/vector_ops.zig`)

**Purpose**: High-performance vector arithmetic and operations.

**Key Types**:
```zig
pub const Vector = struct {
    data: []f32,
    allocator: std.mem.Allocator,

    pub fn init(allocator: std.mem.Allocator, size: usize) !Vector
    pub fn deinit(self: *Vector) void
    pub fn clone(self: Vector) !Vector
}
```

**Key Functions**:

| Function | Signature | Purpose | Example |
|----------|-----------|---------|---------|
| `dotProduct` | `(a: []const f32, b: []const f32) f32` | Compute dot product | `const dot = dotProduct(v1, v2);` |
| `norm` | `(vec: []const f32) f32` | Compute L2 norm | `const magnitude = norm(vec);` |
| `normalize` | `(vec: []f32) void` | Normalize vector in-place | `normalize(vec);` |
| `cosineSimilarity` | `(a: []const f32, b: []const f32) f32` | Cosine similarity (optimized) | `const sim = cosineSimilarity(v1, v2);` |
| `add` | `(a: []const f32, b: []const f32, result: []f32) void` | Element-wise addition | `add(v1, v2, result);` |
| `scale` | `(vec: []f32, scalar: f32) void` | Scalar multiplication | `scale(vec, 2.0);` |
| `batchDotProduct` | `(vectors: [][]const f32, query: []const f32, results: []f32) void` | Batch dot products | `batchDotProduct(batch, query, results);` |

**Usage Example**:
```zig
const zig_libs = @import("zig_libs");
const Vector = zig_libs.math.Vector;

var vec = try Vector.init(allocator, 128);
defer vec.deinit();

// Compute similarity
const similarity = zig_libs.math.cosineSimilarity(vec1.data, vec2.data);
```

#### Distance Metrics (`math/distance.zig`)

**Purpose**: 12+ distance algorithms for similarity computation.

**Supported Distances**:

| Distance | Formula | Use Case | Range |
|----------|---------|----------|-------|
| **Euclidean** | √(Σ(a-b)²) | General similarity | [0, ∞) |
| **Manhattan** | Σ\|a-b\| | Grid-based, robust to outliers | [0, ∞) |
| **Cosine** | 1 - (a·b)/(‖a‖‖b‖) | Angle-based, magnitude-invariant | [0, 2] |
| **Hamming** | Σ(a≠b) | Binary/categorical data | [0, n] |
| **Minkowski** | (Σ\|a-b\|^p)^(1/p) | Generalized distance | [0, ∞) |
| **Chebyshev** | max(\|a-b\|) | Maximum difference | [0, ∞) |
| **Canberra** | Σ\|a-b\|/(\|a\|+\|b\|) | Weighted by magnitude | [0, n] |
| **Bray-Curtis** | Σ\|a-b\|/Σ(a+b) | Ecology, proportions | [0, 1] |
| **Correlation** | 1 - pearson(a,b) | Linear relationship | [0, 2] |
| **Chi-Squared** | Σ(a-b)²/(a+b) | Histograms, distributions | [0, ∞) |
| **Kullback-Leibler** | Σa·log(a/b) | Information divergence | [0, ∞) |
| **Jensen-Shannon** | ½(KL(a‖m) + KL(b‖m)) | Symmetric divergence | [0, 1] |

**Key Functions**:
```zig
pub fn euclideanDistance(a: []const f32, b: []const f32) f32
pub fn euclideanDistanceSquared(a: []const f32, b: []const f32) f32  // Faster
pub fn manhattanDistance(a: []const f32, b: []const f32) f32
pub fn cosineDistance(a: []const f32, b: []const f32) f32
pub fn hammingDistance(a: []const f32, b: []const f32) usize

// Batch operations (optimized)
pub fn batchEuclideanDistance(
    vectors: [][]const f32,
    query: []const f32,
    results: []f32
) void
```

**Usage Example**:
```zig
const distance = @import("zig_libs").math.distance;

const dist = distance.euclideanDistance(embedding1, embedding2);
const cos_dist = distance.cosineDistance(embedding1, embedding2);

// Batch computation for efficiency
var results: [100]f32 = undefined;
distance.batchEuclideanDistance(embeddings, query, &results);
```

#### Similarity Algorithms (`math/similarity.zig`)

**Purpose**: Similarity metrics and kernel functions.

**Similarity Metrics**:

| Metric | Formula | Range | Use Case |
|--------|---------|-------|----------|
| **Cosine** | (a·b)/(‖a‖‖b‖) | [-1, 1] | Text embeddings |
| **Pearson** | cov(a,b)/(σ_a·σ_b) | [-1, 1] | Linear correlation |
| **Jaccard** | \|A∩B\|/\|A∪B\| | [0, 1] | Set similarity |
| **Dice** | 2\|A∩B\|/(\|A\|+\|B\|) | [0, 1] | Image segmentation |
| **Overlap** | \|A∩B\|/min(\|A\|,\|B\|) | [0, 1] | Subset detection |

**Kernel Functions**:

| Kernel | Formula | Use Case |
|--------|---------|----------|
| **Linear** | a·b | SVM, linear models |
| **Polynomial** | (γ·a·b + c)^d | Non-linear SVM |
| **RBF (Gaussian)** | exp(-γ‖a-b‖²) | SVM, clustering |
| **Sigmoid** | tanh(γ·a·b + c) | Neural network kernel |
| **Laplacian** | exp(-γ‖a-b‖₁) | Robust to outliers |

**Key Functions**:
```zig
pub fn cosineSimilarity(a: []const f32, b: []const f32) f32
pub fn pearsonCorrelation(a: []const f32, b: []const f32) f32
pub fn jaccardSimilarity(a: []const f32, b: []const f32) f32

// Kernel functions
pub fn linearKernel(a: []const f32, b: []const f32) f32
pub fn rbfKernel(a: []const f32, b: []const f32, gamma: f32) f32
pub fn polynomialKernel(a: []const f32, b: []const f32, degree: u32, coef: f32) f32

// Batch operations
pub fn batchCosineSimilarity(
    vectors: [][]const f32,
    query: []const f32,
    results: []f32
) void
```

#### Matrix Operations (`math/matrix_ops.zig`)

**Purpose**: Matrix arithmetic and linear algebra.

**Key Types**:
```zig
pub const Matrix = struct {
    data: []f32,
    rows: usize,
    cols: usize,
    allocator: std.mem.Allocator,

    pub fn init(allocator: std.mem.Allocator, rows: usize, cols: usize) !Matrix
    pub fn deinit(self: *Matrix) void
    pub fn get(self: Matrix, row: usize, col: usize) f32
    pub fn set(self: *Matrix, row: usize, col: usize, value: f32) void
}
```

**Key Functions**:

| Function | Signature | Purpose |
|----------|-----------|---------|
| `multiply` | `(a: Matrix, b: Matrix, result: *Matrix)` | Matrix multiplication |
| `transpose` | `(matrix: Matrix, result: *Matrix)` | Matrix transpose |
| `add` | `(a: Matrix, b: Matrix, result: *Matrix)` | Element-wise addition |
| `scale` | `(matrix: *Matrix, scalar: f32)` | Scalar multiplication |
| `trace` | `(matrix: Matrix) f32` | Sum of diagonal |
| `determinant` | `(matrix: Matrix) f32` | Determinant (2x2, 3x3) |

**Usage Example**:
```zig
const Matrix = @import("zig_libs").math.Matrix;

var mat_a = try Matrix.init(allocator, 100, 128);
var mat_b = try Matrix.init(allocator, 128, 64);
var result = try Matrix.init(allocator, 100, 64);
defer mat_a.deinit();
defer mat_b.deinit();
defer result.deinit();

try Matrix.multiply(mat_a, mat_b, &result);
```

#### Data Structures (`datastructures/ring_buffer.zig`)

**Purpose**: Circular buffer for efficient fixed-size queues.

**Key Type**:
```zig
pub fn RingBuffer(comptime T: type) type {
    return struct {
        buffer: []T,
        head: usize,
        tail: usize,
        size: usize,
        capacity: usize,

        pub fn init(allocator: std.mem.Allocator, capacity: usize) !RingBuffer(T)
        pub fn deinit(self: *RingBuffer(T)) void
        pub fn push(self: *RingBuffer(T), item: T) !void
        pub fn pop(self: *RingBuffer(T)) ?T
        pub fn peek(self: *RingBuffer(T)) ?T
        pub fn isFull(self: RingBuffer(T)) bool
        pub fn isEmpty(self: RingBuffer(T)) bool
        pub fn clear(self: *RingBuffer(T)) void
    };
}
```

**Usage Example**:
```zig
const RingBuffer = @import("zig_libs").datastructures.RingBuffer;

var buffer = try RingBuffer(f32).init(allocator, 1000);
defer buffer.deinit();

try buffer.push(3.14);
const value = buffer.pop(); // returns ?f32
```

#### Building and Testing

**Build Commands**:
```bash
cd shared/zig_libs

# Build library
zig build

# Run tests
zig build test

# Run demo
zig build run
```

**Test Files**:
- `tests/test_vector_ops.zig` - Vector operations (20+ tests)
- `tests/test_matrix_ops.zig` - Matrix operations (15+ tests)
- `tests/test_distance.zig` - Distance metrics (30+ tests)
- `tests/test_similarity.zig` - Similarity algorithms (25+ tests)
- `tests/test_ring_buffer.zig` - Ring buffer (12+ tests)

### Python Utilities (`shared/utils/python/`)

#### Connection Pool Manager (`connection_pool.py`)

**Purpose**: Production-grade connection pooling with circuit breaker pattern.

**Key Classes**:

##### `ConnectionPoolManager`

**Purpose**: Centralized management of all connection pools.

**Methods**:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `__init__` | `(max_pools: int = 10)` | Initialize manager |
| `create_redis_pool` | `(name: str, **config)` | Create Redis pool |
| `create_milvus_pool` | `(name: str, **config)` | Create Milvus pool |
| `get_redis_connection` | `(pool_name: str)` | Get Redis connection (context manager) |
| `get_milvus_connection` | `(pool_name: str)` | Get Milvus connection (context manager) |
| `close_pool` | `(pool_name: str)` | Close specific pool |
| `close_all` | `()` | Close all pools |
| `get_metrics` | `(pool_name: str)` | Get pool metrics |

**Usage Example**:
```python
from shared.utils.python.connection_pool import get_pool_manager

manager = get_pool_manager()

# Create pools
await manager.create_redis_pool(
    "cache",
    host="localhost",
    port=6379,
    db=0,
    max_connections=50
)

# Use connection
async with manager.get_redis_connection("cache") as conn:
    await conn.set("key", "value")
    value = await conn.get("key")

# Cleanup
await manager.close_all()
```

##### `RedisConnectionPool`

**Purpose**: Async Redis connection pool with health checks.

**Configuration**:
```python
{
    "host": "localhost",
    "port": 6379,
    "db": 0,
    "max_connections": 50,
    "min_connections": 5,
    "connection_timeout": 10.0,
    "health_check_interval": 60.0
}
```

**Methods**:

| Method | Purpose |
|--------|---------|
| `acquire()` | Get connection from pool |
| `release(conn)` | Return connection to pool |
| `execute(command, *args)` | Execute Redis command |
| `health_check()` | Verify pool health |
| `get_metrics()` | Pool statistics |

##### `MilvusConnectionPool`

**Purpose**: Async Milvus connection pool with health checks.

**Configuration**:
```python
{
    "host": "localhost",
    "port": 19530,
    "max_connections": 20,
    "min_connections": 2,
    "connection_timeout": 30.0,
    "health_check_interval": 120.0
}
```

##### `CircuitBreaker`

**Purpose**: Prevent cascade failures with automatic circuit breaking.

**States**:
- **CLOSED**: Normal operation, all requests pass through
- **OPEN**: Failure threshold exceeded, all requests fail fast
- **HALF_OPEN**: Testing if system recovered, limited requests pass

**Configuration**:
```python
{
    "failure_threshold": 5,     # Failures before opening
    "recovery_timeout": 60.0,   # Seconds before half-open
    "success_threshold": 3,     # Successes to close from half-open
    "timeout": 10.0             # Request timeout
}
```

**Methods**:

| Method | Purpose |
|--------|---------|
| `call(func, *args, **kwargs)` | Execute function with circuit breaker |
| `is_open()` | Check if circuit is open |
| `reset()` | Manually reset circuit |
| `get_state()` | Get current state |

**Usage Example**:
```python
from shared.utils.python.connection_pool import CircuitBreaker

breaker = CircuitBreaker(failure_threshold=5, recovery_timeout=60.0)

try:
    result = await breaker.call(risky_operation, arg1, arg2)
except CircuitBreakerOpen:
    # Circuit is open, fail fast
    return cached_fallback()
```

**Metrics**:
```python
metrics = pool.get_metrics()
# {
#     "total_requests": 1500,
#     "successful_requests": 1450,
#     "failed_requests": 50,
#     "avg_latency_ms": 12.5,
#     "p95_latency_ms": 25.0,
#     "p99_latency_ms": 45.0,
#     "circuit_state": "CLOSED",
#     "active_connections": 15,
#     "idle_connections": 35
# }
```

---

## Protocol Buffers

### Overview

Protocol Buffers provide type-safe, cross-language serialization for all service communication and data storage.

### Schema Location

```
shared/schemas/
├── *.proto           # Schema definitions
├── generate.sh       # Code generation script
├── python/           # Generated Python bindings
├── go/               # Generated Go bindings
├── cpp/              # Generated C++ bindings
└── java/             # Generated Java bindings
```

### Generation

```bash
cd shared/schemas
./generate.sh
```

This generates bindings for all languages from the `.proto` files.

### Schemas

#### 1. Common Types (`common.proto`)

**Purpose**: Shared types used across multiple schemas.

**Key Messages**:

```protobuf
message Timestamp {
  int64 seconds = 1;
  int32 nanos = 2;
}

message Embedding {
  repeated float values = 1;
  int32 dimension = 2;
  string model = 3;
}

message Metadata {
  map<string, string> tags = 1;
  map<string, float> scores = 2;
  map<string, int64> counters = 3;
}
```

**Usage**:
```python
from shared.schemas.python import common_pb2

embedding = common_pb2.Embedding(
    values=[0.1, 0.2, 0.3],
    dimension=3,
    model="text-embedding-ada-002"
)

metadata = common_pb2.Metadata(
    tags={"category": "coding", "domain": "python"},
    scores={"confidence": 0.95},
    counters={"usage_count": 10}
)
```

#### 2. Episode Schema (`episode.proto`)

**Purpose**: Complete task execution trajectories for episodic memory.

**Key Messages**:

```protobuf
message Episode {
  string id = 1;
  Timestamp created_at = 2;
  Timestamp updated_at = 3;
  Problem problem = 4;
  Plan plan = 5;
  Trajectory trajectory = 6;
  Outcome outcome = 7;
  Metadata metadata = 8;
  Embedding embedding = 9;
}

message Problem {
  string description = 1;
  string category = 2;        // e.g., "coding", "debugging", "research"
  string difficulty = 3;      // e.g., "easy", "medium", "hard"
  string domain = 4;          // e.g., "python", "web", "data"
  map<string, string> context = 5;
}

message Plan {
  string strategy = 1;
  repeated string subtasks = 2;
  int64 estimated_duration_ms = 3;
  float confidence = 4;
}

message Trajectory {
  repeated ExecutionStep steps = 1;
  int64 total_duration_ms = 2;
  repeated ToolCall tool_calls = 3;
  int32 retry_count = 4;
}

message ExecutionStep {
  string action = 1;
  string observation = 2;
  string thought = 3;
  int64 timestamp_ms = 4;
  bool success = 5;
}

message ToolCall {
  string tool_name = 1;
  string input = 2;
  string output = 3;
  int64 duration_ms = 4;
  bool success = 5;
}

message Outcome {
  bool success = 1;
  string result = 2;
  float reward = 3;           // -1.0 to 1.0
  float quality_score = 4;    // 0.0 to 1.0
  map<string, float> metrics = 5;
}
```

**Usage Example**:
```python
from shared.schemas.python import episode_pb2, common_pb2
from datetime import datetime

episode = episode_pb2.Episode(
    id="episode_12345",
    created_at=common_pb2.Timestamp(
        seconds=int(datetime.now().timestamp())
    ),
    problem=episode_pb2.Problem(
        description="Fix Python import error",
        category="debugging",
        difficulty="medium",
        domain="python"
    ),
    plan=episode_pb2.Plan(
        strategy="Analyze import paths and resolve circular dependencies",
        subtasks=["Identify circular imports", "Refactor modules", "Test"],
        confidence=0.8
    ),
    outcome=episode_pb2.Outcome(
        success=True,
        result="Fixed circular import by refactoring module structure",
        reward=0.9,
        quality_score=0.85
    )
)

# Serialize
serialized = episode.SerializeToString()

# Deserialize
parsed = episode_pb2.Episode()
parsed.ParseFromString(serialized)
```

**Filter Helpers**:
```python
from shared.schemas.python.filter_helpers import create_episode_filter
from datetime import datetime, timedelta

# Create filter for successful coding episodes from last week
filter_msg = create_episode_filter(
    success_only=True,
    categories=["coding", "debugging"],
    min_reward=0.5,
    min_quality=0.6,
    created_after=datetime.now() - timedelta(days=7)
)
```

#### 3. Principle Schema (`principle.proto`)

**Purpose**: Abstracted patterns and knowledge for semantic memory.

**Key Messages**:

```protobuf
message Principle {
  string id = 1;
  Timestamp created_at = 2;
  Timestamp updated_at = 3;
  string name = 4;
  string description = 5;
  string category = 6;
  string domain = 7;
  repeated string applicable_conditions = 8;
  repeated string implementation_steps = 9;
  repeated string source_episode_ids = 10;
  float confidence = 11;
  int32 usage_count = 12;
  int32 success_count = 13;
  Embedding embedding = 14;
  Metadata metadata = 15;
}
```

**Usage Example**:
```python
from shared.schemas.python import principle_pb2

principle = principle_pb2.Principle(
    id="principle_67890",
    name="Circular Import Resolution",
    description="Pattern for resolving circular imports in Python",
    category="debugging",
    domain="python",
    applicable_conditions=[
        "ImportError with circular dependency",
        "Python modules importing each other"
    ],
    implementation_steps=[
        "Identify circular import chain",
        "Move shared code to separate module",
        "Use import within function if needed",
        "Refactor module structure"
    ],
    source_episode_ids=["episode_1", "episode_2", "episode_3"],
    confidence=0.85,
    usage_count=5,
    success_count=4
)
```

#### 4. Memory Operation Schema (`memory_operation.proto`)

**Purpose**: Operations for memory tier interactions.

**Key Messages**:

```protobuf
message MemoryOperation {
  enum OperationType {
    STORE = 0;
    RETRIEVE = 1;
    UPDATE = 2;
    DELETE = 3;
    CONSOLIDATE = 4;
    CLEANUP = 5;
  }

  OperationType type = 1;
  string target_memory = 2;    // "working", "episodic", "semantic"
  bytes payload = 3;
  map<string, string> parameters = 4;
  Timestamp timestamp = 5;
}
```

#### 5. Retrieval Request Schema (`retrieval_request.proto`)

**Purpose**: Structured retrieval queries with filters and ranking.

**Key Messages**:

```protobuf
message RetrievalRequest {
  string query = 1;
  Embedding query_embedding = 2;
  int32 top_k = 3;
  Filter filter = 4;
  RankingConfig ranking = 5;
}

message Filter {
  repeated string categories = 1;
  repeated string domains = 2;
  optional float min_score = 3;
  optional Timestamp created_after = 4;
  optional Timestamp created_before = 5;
}

message RankingConfig {
  string algorithm = 1;        // "cosine", "bm25", "hybrid"
  map<string, float> weights = 2;
  bool rerank = 3;
}
```

#### 6. Plan Schema (`plan.proto`)

**Purpose**: Execution plans and task decomposition.

```protobuf
message Plan {
  string id = 1;
  string goal = 2;
  repeated Task tasks = 3;
  repeated Dependency dependencies = 4;
  EstimatedCost cost = 5;
}

message Task {
  string id = 1;
  string description = 2;
  string type = 3;
  repeated string prerequisites = 4;
  int64 estimated_duration_ms = 5;
}
```

#### 7. Execution Result Schema (`execution_result.proto`)

**Purpose**: Results from plan execution.

```protobuf
message ExecutionResult {
  string plan_id = 1;
  bool success = 2;
  repeated TaskResult task_results = 3;
  int64 total_duration_ms = 4;
  map<string, float> metrics = 5;
}

message TaskResult {
  string task_id = 1;
  bool success = 2;
  string output = 3;
  string error = 4;
  int64 duration_ms = 5;
}
```

#### 8. Cache Entry Schema (`cache_entry.proto`)

**Purpose**: Cache metadata and entries.

```protobuf
message CacheEntry {
  string key = 1;
  bytes value = 2;
  Timestamp created_at = 3;
  Timestamp expires_at = 4;
  int32 access_count = 5;
  int64 size_bytes = 6;
  CacheTier tier = 7;
}

enum CacheTier {
  L1_MEMORY = 0;
  L2_REDIS = 1;
}
```

### Helper Utilities

#### Filter Helpers (`python/filter_helpers.py`)

**Purpose**: Simplify creating Protocol Buffer filter messages.

**Functions**:

```python
def create_episode_filter(
    success_only: Optional[bool] = None,
    categories: Optional[List[str]] = None,
    domains: Optional[List[str]] = None,
    min_reward: Optional[float] = None,
    max_reward: Optional[float] = None,
    min_quality: Optional[float] = None,
    created_after: Optional[datetime] = None,
    created_before: Optional[datetime] = None
) -> episode_pb2.EpisodeFilter:
    """Create episode filter with proper optional field handling."""
    # ...

def create_retrieval_request(
    query: str,
    query_embedding: Optional[List[float]] = None,
    top_k: int = 10,
    filter_dict: Optional[Dict] = None,
    ranking_algorithm: str = "cosine"
) -> retrieval_request_pb2.RetrievalRequest:
    """Create retrieval request message."""
    # ...
```

---

## Services

### 1. API Gateway (`services/api_gateway/`)

**Language**: Zig
**Port**: 8000
**Purpose**: HTTP gateway with routing, rate limiting, authentication, and request validation.

#### Architecture

```
src/
├── main.zig          # Entry point, HTTP server
├── router.zig        # Route matching and dispatching
├── rate_limiter.zig  # Token bucket rate limiting
├── middleware.zig    # Request/response middleware
└── config.zig        # Configuration management
```

#### Key Components

##### Main Server (`main.zig`)

**Purpose**: HTTP server initialization and request handling.

**Key Functions**:

| Function | Purpose |
|----------|---------|
| `main()` | Initialize server and start listening |
| `handleRequest()` | Main request handler with middleware chain |
| `handleConnection()` | Per-connection handler |
| `shutdown()` | Graceful shutdown |

**Initialization**:
```zig
pub fn main() !void {
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer _ = gpa.deinit();
    const allocator = gpa.allocator();

    // Load configuration
    const config = try Config.load(allocator);
    defer config.deinit();

    // Initialize router
    var router = try Router.init(allocator);
    defer router.deinit();

    // Register routes
    try router.addRoute("GET", "/health", handleHealth);
    try router.addRoute("POST", "/embed", handleEmbed);
    // ...

    // Start server
    const address = try std.net.Address.parseIp(config.host, config.port);
    const server = try std.net.StreamServer.init(.{});
    try server.listen(address);

    std.log.info("API Gateway listening on {s}:{d}", .{config.host, config.port});

    // Accept connections
    while (true) {
        const connection = try server.accept();
        _ = try std.Thread.spawn(.{}, handleConnection, .{connection, &router});
    }
}
```

##### Router (`router.zig`)

**Purpose**: Route matching and request dispatching.

**Key Types**:
```zig
pub const Route = struct {
    method: []const u8,    // "GET", "POST", etc.
    path: []const u8,
    handler: *const fn(*Request, *Response) anyerror!void,
};

pub const Router = struct {
    routes: std.ArrayList(Route),
    allocator: std.mem.Allocator,

    pub fn init(allocator: std.mem.Allocator) !Router
    pub fn deinit(self: *Router) void
    pub fn addRoute(self: *Router, method: []const u8, path: []const u8, handler: anytype) !void
    pub fn match(self: *Router, method: []const u8, path: []const u8) ?*const Route
};
```

**Route Matching**:
- Exact path matching
- Path parameter extraction (`/users/:id`)
- Wildcard matching (`/static/*`)
- Priority-based matching (exact > params > wildcard)

##### Rate Limiter (`rate_limiter.zig`)

**Purpose**: Token bucket rate limiting per client.

**Key Types**:
```zig
pub const TokenBucket = struct {
    tokens: f64,
    capacity: f64,
    refill_rate: f64,      // tokens per second
    last_refill: i64,       // timestamp

    pub fn init(capacity: f64, refill_rate: f64) TokenBucket
    pub fn consume(self: *TokenBucket, count: f64) bool
    pub fn refill(self: *TokenBucket) void
};

pub const RateLimiter = struct {
    buckets: std.StringHashMap(*TokenBucket),
    allocator: std.mem.Allocator,
    default_capacity: f64,
    default_refill_rate: f64,

    pub fn init(allocator: std.mem.Allocator, capacity: f64, refill_rate: f64) !RateLimiter
    pub fn checkLimit(self: *RateLimiter, client_id: []const u8) !bool
    pub fn cleanup(self: *RateLimiter) void
};
```

**Configuration**:
```bash
# Environment variables
API_GATEWAY_RATE_LIMIT_CAPACITY=100
API_GATEWAY_RATE_LIMIT_REFILL_RATE=10  # tokens per second
```

**Usage**:
```zig
var rate_limiter = try RateLimiter.init(allocator, 100, 10);
defer rate_limiter.deinit();

const client_id = request.headers.get("X-Client-ID") orelse request.remote_address;

if (!try rate_limiter.checkLimit(client_id)) {
    response.status = 429;  // Too Many Requests
    try response.write("Rate limit exceeded");
    return;
}
```

##### Middleware (`middleware.zig`)

**Purpose**: Request/response processing pipeline.

**Middleware Chain**:
1. **Logging**: Log request details
2. **CORS**: Add CORS headers
3. **Auth**: Validate API keys
4. **Validation**: Validate request body
5. **Rate Limiting**: Check rate limits
6. **Compression**: Compress responses

**Key Types**:
```zig
pub const MiddlewareFunc = *const fn(*Request, *Response, *MiddlewareChain) anyerror!void;

pub const MiddlewareChain = struct {
    middlewares: std.ArrayList(MiddlewareFunc),
    index: usize,

    pub fn next(self: *MiddlewareChain, request: *Request, response: *Response) !void
};
```

**Example Middleware**:
```zig
pub fn loggingMiddleware(request: *Request, response: *Response, chain: *MiddlewareChain) !void {
    const start = std.time.milliTimestamp();

    // Continue chain
    try chain.next(request, response);

    const duration = std.time.milliTimestamp() - start;
    std.log.info("{s} {s} - {} - {}ms", .{
        request.method,
        request.path,
        response.status,
        duration
    });
}

pub fn corsMiddleware(request: *Request, response: *Response, chain: *MiddlewareChain) !void {
    try response.headers.put("Access-Control-Allow-Origin", "*");
    try response.headers.put("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE");
    try response.headers.put("Access-Control-Allow-Headers", "Content-Type, Authorization");

    if (std.mem.eql(u8, request.method, "OPTIONS")) {
        response.status = 204;
        return;
    }

    try chain.next(request, response);
}
```

#### Routes

| Method | Path | Handler | Purpose |
|--------|------|---------|---------|
| GET | `/health` | `handleHealth` | Health check |
| POST | `/embed` | `handleEmbed` | Generate embeddings (proxies to Embedding Service) |
| POST | `/store` | `handleStore` | Store vectors (proxies to Vector Store) |
| POST | `/search` | `handleSearch` | Search vectors (proxies to Vector Store) |
| POST | `/memory/working` | `handleWorkingMemory` | Working memory operations |
| POST | `/memory/episodic` | `handleEpisodicMemory` | Episodic memory operations |
| POST | `/memory/semantic` | `handleSemanticMemory` | Semantic memory operations |

#### Configuration

```zig
pub const Config = struct {
    host: []const u8,
    port: u16,
    max_connections: u32,
    rate_limit_capacity: f64,
    rate_limit_refill_rate: f64,
    enable_cors: bool,
    enable_auth: bool,
    log_level: LogLevel,
};
```

**Environment Variables**:
```bash
API_GATEWAY_HOST=0.0.0.0
API_GATEWAY_PORT=8000
API_GATEWAY_MAX_CONNECTIONS=1000
API_GATEWAY_RATE_LIMIT_CAPACITY=100
API_GATEWAY_RATE_LIMIT_REFILL_RATE=10
API_GATEWAY_ENABLE_CORS=true
API_GATEWAY_ENABLE_AUTH=false
API_GATEWAY_LOG_LEVEL=info
```

#### Building and Running

```bash
cd services/api_gateway

# Build
zig build

# Run
zig build run

# Test
zig build test
```

---

### 2. Vector Store Service (`services/vector_store_service/`)

**Language**: Python
**Port**: 8002
**Purpose**: Vector storage and similarity search using Milvus.

#### Architecture

```
services/vector_store_service/
├── vector_store.py    # Core Milvus integration
├── main.py            # HTTP service
├── config.py          # Configuration
├── requirements.txt   # Dependencies
└── tests/
    └── test_vector_store.py
```

#### Key Components

##### Vector Store (`vector_store.py`)

**Purpose**: Milvus collection management and vector operations.

**Key Class**:
```python
class VectorStore:
    def __init__(self, config: VectorStoreConfig):
        self.config = config
        self.connections = connections  # Milvus connections object

    async def connect(self):
        """Connect to Milvus server."""
        connections.connect(
            alias="default",
            host=self.config.host,
            port=self.config.port
        )

    async def create_collection(
        self,
        name: str,
        dimension: int,
        index_type: str = "IVF_FLAT",
        metric_type: str = "COSINE"
    ):
        """Create a new collection with specified schema."""
        # ...

    async def insert_vectors(
        self,
        collection_name: str,
        vectors: List[List[float]],
        ids: Optional[List[str]] = None,
        metadata: Optional[List[Dict]] = None
    ) -> List[str]:
        """Insert vectors into collection."""
        # ...

    async def search(
        self,
        collection_name: str,
        query_vectors: List[List[float]],
        top_k: int = 10,
        filter_expr: Optional[str] = None,
        output_fields: Optional[List[str]] = None
    ) -> List[SearchResult]:
        """Search for similar vectors."""
        # ...

    async def delete_vectors(
        self,
        collection_name: str,
        ids: List[str]
    ) -> int:
        """Delete vectors by IDs."""
        # ...

    async def get_collection_stats(
        self,
        collection_name: str
    ) -> Dict[str, Any]:
        """Get collection statistics."""
        # ...
```

**Supported Index Types**:
- **IVF_FLAT**: Inverted file, good for large datasets
- **IVF_SQ8**: IVF with scalar quantization (memory efficient)
- **IVF_PQ**: IVF with product quantization (fastest)
- **HNSW**: Hierarchical navigable small world (best accuracy)
- **ANNOY**: Approximate nearest neighbors (fast)

**Metric Types**:
- **COSINE**: Cosine similarity (best for embeddings)
- **L2**: Euclidean distance
- **IP**: Inner product

**Usage Example**:
```python
from vector_store import VectorStore, VectorStoreConfig

config = VectorStoreConfig(
    host="localhost",
    port=19530,
    default_collection="embeddings"
)

store = VectorStore(config)
await store.connect()

# Create collection
await store.create_collection(
    name="documents",
    dimension=1536,
    index_type="HNSW",
    metric_type="COSINE"
)

# Insert vectors
ids = await store.insert_vectors(
    collection_name="documents",
    vectors=[[0.1, 0.2, ...], [0.3, 0.4, ...]],
    metadata=[{"title": "Doc 1"}, {"title": "Doc 2"}]
)

# Search
results = await store.search(
    collection_name="documents",
    query_vectors=[[0.15, 0.25, ...]],
    top_k=5,
    filter_expr='metadata["category"] == "tech"'
)
```

##### HTTP Service (`main.py`)

**Purpose**: HTTP API for vector operations.

**Endpoints**:

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| GET | `/health` | Health check | - | `{"status": "healthy", "milvus_connected": true}` |
| POST | `/collections/create` | Create collection | `{"name": str, "dimension": int, "index_type": str, "metric_type": str}` | `{"success": true, "name": str}` |
| POST | `/collections/{name}/insert` | Insert vectors | `{"vectors": [[float]], "ids": [str], "metadata": [{}]}` | `{"ids": [str], "count": int}` |
| POST | `/collections/{name}/search` | Search vectors | `{"query_vectors": [[float]], "top_k": int, "filter_expr": str}` | `{"results": [{"id": str, "score": float, "metadata": {}}]}` |
| DELETE | `/collections/{name}/vectors` | Delete vectors | `{"ids": [str]}` | `{"deleted_count": int}` |
| GET | `/collections/{name}/stats` | Collection stats | - | `{"entity_count": int, "dimension": int, "index_type": str}` |
| POST | `/batch/insert` | Batch insert | `{"operations": [{"collection": str, "vectors": [[float]], ...}]}` | `{"results": [{"collection": str, "ids": [str]}]}` |
| POST | `/batch/search` | Batch search | `{"operations": [{"collection": str, "query_vectors": [[float]], ...}]}` | `{"results": [{"collection": str, "matches": [...]}]}` |

**Example Request**:
```bash
# Create collection
curl -X POST http://localhost:8002/collections/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "documents",
    "dimension": 1536,
    "index_type": "HNSW",
    "metric_type": "COSINE"
  }'

# Insert vectors
curl -X POST http://localhost:8002/collections/documents/insert \
  -H "Content-Type: application/json" \
  -d '{
    "vectors": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
    "metadata": [{"title": "Doc 1"}, {"title": "Doc 2"}]
  }'

# Search
curl -X POST http://localhost:8002/collections/documents/search \
  -H "Content-Type: application/json" \
  -d '{
    "query_vectors": [[0.15, 0.25, ...]],
    "top_k": 5,
    "filter_expr": "metadata[\"category\"] == \"tech\""
  }'
```

#### Configuration

```python
class VectorStoreConfig(BaseSettings):
    host: str = Field(default="localhost")
    port: int = Field(default=19530)
    default_collection: str = Field(default="embeddings")
    default_index_type: str = Field(default="HNSW")
    default_metric_type: str = Field(default="COSINE")
    connection_timeout: int = Field(default=30)

    class Config:
        env_prefix = "VECTOR_STORE_"
```

**Environment Variables**:
```bash
VECTOR_STORE_HOST=localhost
VECTOR_STORE_PORT=19530
VECTOR_STORE_DEFAULT_COLLECTION=embeddings
VECTOR_STORE_DEFAULT_INDEX_TYPE=HNSW
VECTOR_STORE_DEFAULT_METRIC_TYPE=COSINE
```

#### Running

```bash
cd services/vector_store_service

# Install dependencies
pip install -r requirements.txt

# Run service
python main.py

# Run tests
pytest tests/ -v
```

---

### 3. Embedding Service (`services/embedding_service/`)

**Language**: Python
**Port**: 8001
**Purpose**: Text embedding generation using transformer models.

#### Architecture

```
services/embedding_service/
├── embedder.py        # Core embedding logic
├── main.py            # HTTP service
├── config.py          # Configuration
├── requirements.txt   # Dependencies
└── models/            # Downloaded models
```

#### Key Components

##### Embedder (`embedder.py`)

**Purpose**: Generate embeddings using transformer models.

**Key Class**:
```python
class Embedder:
    def __init__(self, config: EmbedderConfig):
        self.config = config
        self.model_name = config.model_name
        self.device = config.device
        self.tokenizer = None
        self.model = None

    async def load_model(self):
        """Load transformer model and tokenizer."""
        from transformers import AutoTokenizer, AutoModel

        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModel.from_pretrained(self.model_name)
        self.model.to(self.device)
        self.model.eval()

    async def embed_text(
        self,
        text: str,
        normalize: bool = True
    ) -> List[float]:
        """Generate embedding for single text."""
        # ...

    async def embed_batch(
        self,
        texts: List[str],
        batch_size: int = 32,
        normalize: bool = True
    ) -> List[List[float]]:
        """Generate embeddings for batch of texts."""
        # ...

    async def embed_query(
        self,
        query: str,
        normalize: bool = True
    ) -> List[float]:
        """Generate embedding for search query (may use special handling)."""
        # ...
```

**Supported Models**:
- **sentence-transformers/all-MiniLM-L6-v2** (default, 384 dim)
- **sentence-transformers/all-mpnet-base-v2** (768 dim)
- **sentence-transformers/multi-qa-MiniLM-L6-cos-v1** (384 dim, QA-optimized)
- **BAAI/bge-small-en-v1.5** (384 dim, good general purpose)
- **BAAI/bge-base-en-v1.5** (768 dim)
- **intfloat/e5-small-v2** (384 dim)
- **intfloat/e5-base-v2** (768 dim)
- **text-embedding-ada-002** (OpenAI API, 1536 dim)

**Usage Example**:
```python
from embedder import Embedder, EmbedderConfig

config = EmbedderConfig(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    device="cuda" if torch.cuda.is_available() else "cpu",
    max_seq_length=512
)

embedder = Embedder(config)
await embedder.load_model()

# Single text
embedding = await embedder.embed_text("Hello, world!")

# Batch
embeddings = await embedder.embed_batch([
    "First document",
    "Second document",
    "Third document"
], batch_size=32)
```

##### HTTP Service (`main.py`)

**Purpose**: HTTP API for embedding generation.

**Endpoints**:

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| GET | `/health` | Health check | - | `{"status": "healthy", "model_loaded": true}` |
| POST | `/embed` | Single text | `{"text": str, "normalize": bool}` | `{"embedding": [float], "dimension": int}` |
| POST | `/embed/batch` | Batch texts | `{"texts": [str], "batch_size": int, "normalize": bool}` | `{"embeddings": [[float]], "dimension": int, "count": int}` |
| POST | `/embed/query` | Query embedding | `{"query": str, "normalize": bool}` | `{"embedding": [float], "dimension": int}` |
| GET | `/model/info` | Model info | - | `{"model_name": str, "dimension": int, "device": str}` |

**Example Request**:
```bash
# Single embedding
curl -X POST http://localhost:8001/embed \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, world!", "normalize": true}'

# Response
{
  "embedding": [0.123, -0.456, ...],
  "dimension": 384
}

# Batch embeddings
curl -X POST http://localhost:8001/embed/batch \
  -H "Content-Type: application/json" \
  -d '{
    "texts": ["First doc", "Second doc"],
    "batch_size": 32,
    "normalize": true
  }'

# Response
{
  "embeddings": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
  "dimension": 384,
  "count": 2
}
```

#### Configuration

```python
class EmbedderConfig(BaseSettings):
    model_name: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
    device: str = Field(default="cpu")
    max_seq_length: int = Field(default=512)
    batch_size: int = Field(default=32)
    normalize: bool = Field(default=True)

    class Config:
        env_prefix = "EMBEDDING_"
```

**Environment Variables**:
```bash
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DEVICE=cuda  # or cpu
EMBEDDING_MAX_SEQ_LENGTH=512
EMBEDDING_BATCH_SIZE=32
```

#### Running

```bash
cd services/embedding_service

# Install dependencies
pip install -r requirements.txt

# Download model (first run)
python -c "from transformers import AutoModel, AutoTokenizer; \
  AutoModel.from_pretrained('sentence-transformers/all-MiniLM-L6-v2'); \
  AutoTokenizer.from_pretrained('sentence-transformers/all-MiniLM-L6-v2')"

# Run service
python main.py

# Run with GPU
EMBEDDING_DEVICE=cuda python main.py
```

---

### 4. Working Memory Service (`services/working_memory_service/`)

**Language**: Python
**Port**: 8003
**Purpose**: Short-term session state storage using Redis.

#### Architecture

```
services/working_memory_service/
├── working_memory.py  # Core Redis integration
├── main.py            # HTTP service
├── config.py          # Configuration
└── requirements.txt   # Dependencies
```

#### Key Components

##### Working Memory (`working_memory.py`)

**Purpose**: Session-scoped memory with automatic expiration.

**Key Class**:
```python
class WorkingMemory:
    def __init__(self, config: WorkingMemoryConfig):
        self.config = config
        self.redis = None

    async def connect(self):
        """Connect to Redis."""
        self.redis = await aioredis.from_url(
            f"redis://{self.config.host}:{self.config.port}/{self.config.db}",
            decode_responses=True
        )

    async def store(
        self,
        session_id: str,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ):
        """Store value in session."""
        redis_key = f"session:{session_id}:{key}"
        ttl = ttl or self.config.default_ttl

        await self.redis.setex(
            redis_key,
            ttl,
            json.dumps(value)
        )

    async def retrieve(
        self,
        session_id: str,
        key: str
    ) -> Optional[Any]:
        """Retrieve value from session."""
        redis_key = f"session:{session_id}:{key}"
        value = await self.redis.get(redis_key)

        if value:
            return json.loads(value)
        return None

    async def delete(
        self,
        session_id: str,
        key: str
    ):
        """Delete value from session."""
        redis_key = f"session:{session_id}:{key}"
        await self.redis.delete(redis_key)

    async def clear_session(
        self,
        session_id: str
    ):
        """Clear entire session."""
        pattern = f"session:{session_id}:*"
        keys = await self.redis.keys(pattern)
        if keys:
            await self.redis.delete(*keys)

    async def extend_ttl(
        self,
        session_id: str,
        key: str,
        ttl: int
    ):
        """Extend TTL of session key."""
        redis_key = f"session:{session_id}:{key}"
        await self.redis.expire(redis_key, ttl)
```

**Usage Example**:
```python
from working_memory import WorkingMemory, WorkingMemoryConfig

config = WorkingMemoryConfig(
    host="localhost",
    port=6379,
    db=0,
    default_ttl=300  # 5 minutes
)

memory = WorkingMemory(config)
await memory.connect()

# Store session data
await memory.store(
    session_id="user_123",
    key="current_task",
    value={"task": "coding", "context": {"file": "main.py"}},
    ttl=600
)

# Retrieve
task = await memory.retrieve("user_123", "current_task")

# Clear session
await memory.clear_session("user_123")
```

##### HTTP Service (`main.py`)

**Purpose**: HTTP API for working memory operations.

**Endpoints**:

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| GET | `/health` | Health check | - | `{"status": "healthy", "redis_connected": true}` |
| POST | `/sessions/{session_id}/store` | Store value | `{"key": str, "value": any, "ttl": int}` | `{"success": true}` |
| GET | `/sessions/{session_id}/retrieve/{key}` | Retrieve value | - | `{"value": any}` |
| DELETE | `/sessions/{session_id}/keys/{key}` | Delete key | - | `{"success": true}` |
| DELETE | `/sessions/{session_id}` | Clear session | - | `{"success": true, "keys_deleted": int}` |
| POST | `/sessions/{session_id}/extend` | Extend TTL | `{"key": str, "ttl": int}` | `{"success": true}` |
| GET | `/sessions/{session_id}/keys` | List keys | - | `{"keys": [str]}` |
| GET | `/metrics` | Memory metrics | - | `{"sessions": int, "total_keys": int, "memory_usage_mb": float}` |

**Example Request**:
```bash
# Store session data
curl -X POST http://localhost:8003/sessions/user_123/store \
  -H "Content-Type: application/json" \
  -d '{
    "key": "current_task",
    "value": {"task": "coding", "file": "main.py"},
    "ttl": 600
  }'

# Retrieve
curl http://localhost:8003/sessions/user_123/retrieve/current_task

# Clear session
curl -X DELETE http://localhost:8003/sessions/user_123
```

#### Configuration

```python
class WorkingMemoryConfig(BaseSettings):
    host: str = Field(default="localhost")
    port: int = Field(default=6379)
    db: int = Field(default=0)
    default_ttl: int = Field(default=300)  # 5 minutes
    max_session_keys: int = Field(default=1000)

    class Config:
        env_prefix = "WORKING_MEMORY_"
```

**Environment Variables**:
```bash
WORKING_MEMORY_HOST=localhost
WORKING_MEMORY_PORT=6379
WORKING_MEMORY_DB=0
WORKING_MEMORY_DEFAULT_TTL=300
```

---

### 5. Episodic Memory Service (`services/episodic_memory_service/`)

**Language**: Python
**Port**: 8004
**Purpose**: Store and retrieve complete task execution episodes.

#### Architecture

```
services/episodic_memory_service/
├── episodic_memory.py # Core episode storage
├── main.py            # HTTP service
├── config.py          # Configuration
└── requirements.txt   # Dependencies
```

#### Key Components

##### Episodic Memory (`episodic_memory.py`)

**Purpose**: Store episodes with vector similarity search.

**Key Class**:
```python
class EpisodicMemory:
    def __init__(self, config: EpisodicMemoryConfig):
        self.config = config
        self.vector_store = None  # Vector store client
        self.collection_name = "episodes"

    async def store_episode(
        self,
        episode: episode_pb2.Episode
    ) -> str:
        """Store episode with embedding."""
        # Serialize episode
        episode_data = episode.SerializeToString()

        # Extract embedding
        embedding = list(episode.embedding.values)

        # Store in vector store
        metadata = {
            "id": episode.id,
            "category": episode.problem.category,
            "domain": episode.problem.domain,
            "success": episode.outcome.success,
            "reward": episode.outcome.reward,
            "created_at": episode.created_at.seconds
        }

        await self.vector_store.insert_vectors(
            collection_name=self.collection_name,
            vectors=[embedding],
            ids=[episode.id],
            metadata=[metadata]
        )

        # Store full episode in Redis/DB for retrieval
        await self._store_full_episode(episode.id, episode_data)

        return episode.id

    async def retrieve_episode(
        self,
        episode_id: str
    ) -> Optional[episode_pb2.Episode]:
        """Retrieve episode by ID."""
        episode_data = await self._get_full_episode(episode_id)
        if episode_data:
            episode = episode_pb2.Episode()
            episode.ParseFromString(episode_data)
            return episode
        return None

    async def search_similar(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_dict: Optional[Dict] = None
    ) -> List[episode_pb2.Episode]:
        """Search for similar episodes."""
        # Build filter expression
        filter_expr = self._build_filter(filter_dict)

        # Search vector store
        results = await self.vector_store.search(
            collection_name=self.collection_name,
            query_vectors=[query_embedding],
            top_k=top_k,
            filter_expr=filter_expr
        )

        # Retrieve full episodes
        episodes = []
        for result in results[0]:
            episode = await self.retrieve_episode(result.id)
            if episode:
                episodes.append(episode)

        return episodes
```

**Usage Example**:
```python
from episodic_memory import EpisodicMemory
from shared.schemas.python import episode_pb2

memory = EpisodicMemory(config)
await memory.connect()

# Create episode
episode = episode_pb2.Episode(
    id="episode_123",
    problem=episode_pb2.Problem(
        description="Fix import error",
        category="debugging",
        domain="python"
    ),
    outcome=episode_pb2.Outcome(
        success=True,
        reward=0.9,
        result="Fixed circular import"
    ),
    embedding=common_pb2.Embedding(values=[0.1, 0.2, ...])
)

# Store
episode_id = await memory.store_episode(episode)

# Retrieve
retrieved = await memory.retrieve_episode(episode_id)

# Search similar
similar = await memory.search_similar(
    query_embedding=[0.15, 0.25, ...],
    top_k=5,
    filter_dict={"category": "debugging", "success": True}
)
```

##### HTTP Service (`main.py`)

**Endpoints**:

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| GET | `/health` | Health check | - | `{"status": "healthy"}` |
| POST | `/store` | Store episode | Episode protobuf (JSON) | `{"id": str, "success": true}` |
| GET | `/episodes/{id}` | Get episode | - | Episode protobuf (JSON) |
| POST | `/search` | Search similar | `{"query_embedding": [float], "top_k": int, "filter": {}}` | `{"episodes": [...]}` |
| GET | `/list` | List episodes | Query params: limit, created_after, category | `{"episodes": [...], "count": int}` |
| DELETE | `/episodes/{id}` | Delete episode | - | `{"success": true}` |
| GET | `/stats` | Episode stats | - | `{"total_count": int, "avg_reward": float, "success_rate": float}` |

---

### 6. Semantic Memory Service (`services/semantic_memory_service/`)

**Language**: Python
**Port**: 8005
**Purpose**: Store and retrieve abstracted principles and knowledge.

#### Architecture

```
services/semantic_memory_service/
├── semantic_memory.py # Core principle storage
├── main.py            # HTTP service
├── config.py          # Configuration
└── requirements.txt   # Dependencies
```

#### Key Components

##### Semantic Memory (`semantic_memory.py`)

**Purpose**: Store principles with similarity search.

**Key Class**:
```python
class SemanticMemory:
    def __init__(self, config: SemanticMemoryConfig):
        self.config = config
        self.vector_store = None
        self.collection_name = "principles"

    async def store_principle(
        self,
        principle: principle_pb2.Principle
    ) -> str:
        """Store principle with embedding."""
        # Similar to episodic memory but for principles
        # ...

    async def retrieve_principle(
        self,
        principle_id: str
    ) -> Optional[principle_pb2.Principle]:
        """Retrieve principle by ID."""
        # ...

    async def search_applicable(
        self,
        context_embedding: List[float],
        category: Optional[str] = None,
        domain: Optional[str] = None,
        min_confidence: float = 0.5,
        top_k: int = 5
    ) -> List[principle_pb2.Principle]:
        """Search for applicable principles."""
        # ...

    async def update_usage(
        self,
        principle_id: str,
        success: bool
    ):
        """Update principle usage statistics."""
        principle = await self.retrieve_principle(principle_id)
        if principle:
            principle.usage_count += 1
            if success:
                principle.success_count += 1
            await self.store_principle(principle)
```

**Endpoints**: Similar to Episodic Memory but for principles.

---

### 7. Caching Service (`services/caching_service/`)

**Language**: Python
**Port**: 8006
**Purpose**: Multi-layer caching with L1 (memory) and L2 (Redis).

#### Complete documentation in previous comprehensive reference sections.

---

### 8. Memory Manager Service (`services/memory_manager_service/`)

**Language**: Python
**Port**: 8007
**Purpose**: RL-powered intelligent memory management decisions.

#### Complete documentation in previous comprehensive reference sections.

---

### 9. Consolidation Service (`services/consolidation_service/`)

**Language**: Python
**Port**: 8008
**Purpose**: Background episode clustering and principle synthesis.

#### Complete documentation in Consolidation Service README.

---

### 10. Distillation Service (`services/distillation_service/`)

**Language**: Python
**Port**: 8009
**Purpose**: Retrieval ranking and optimization.

#### Complete documentation in Distillation Service README.

---

### 11. Meta-Planner Service (`services/meta_planner_service/`)

**Language**: Python
**Port**: 8010
**Purpose**: LLM-powered plan generation with memory retrieval.

#### Complete documentation in Meta-Planner Service README.

---

### 12. Executor Service (`services/executor_service/`)

**Language**: Python
**Port**: 8011
**Purpose**: Tool-based plan execution with trajectory tracking.

#### Complete documentation in Executor Service README.

---

### 13. Auth Service (`services/auth_service/`)

**Language**: Python
**Port**: 8013
**Purpose**: JWT-based authentication and authorization for all O-RAG services.

#### Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Auth Service (Port 8013)                    │
│                                                          │
│  ┌────────────────┐          ┌────────────────┐        │
│  │   HTTP API     │          │  JWT Manager   │        │
│  │                │◄────────►│                │        │
│  │  - Register    │          │  - Create      │        │
│  │  - Login       │          │  - Verify      │        │
│  │  - Logout      │          │  - Blacklist   │        │
│  │  - Refresh     │          └────────────────┘        │
│  └────────────────┘                                     │
│         │                                                │
│         ▼                                                │
│  ┌────────────────┐          ┌────────────────┐        │
│  │  User Store    │◄────────►│ Password Mgr   │        │
│  │                │          │                │        │
│  │  - CRUD users  │          │  - Hash/verify │        │
│  │  - Roles       │          │  - Strength    │        │
│  │  - Redis       │          │  - Bcrypt      │        │
│  └────────────────┘          └────────────────┘        │
└─────────────┬────────────────────────────────────────────┘
              │
              ▼
        ┌──────────┐
        │  Redis   │
        │  (DB 1)  │
        │          │
        │  Users   │
        │  Tokens  │
        └──────────┘
```

#### Key Components

##### JWT Manager (`jwt_manager.py`)

**Purpose**: Create, verify, and manage JWT tokens.

**Token Types**:
- **Access Token**: Short-lived (30 min), for API access
- **Refresh Token**: Long-lived (7 days), for token renewal
- **Service Token**: For service-to-service auth (24 hours)

**Key Methods**:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `create_access_token()` | user, expires_delta | str | Generate access token |
| `create_refresh_token()` | user, expires_delta | str | Generate refresh token |
| `create_token_pair()` | user | TokenPair | Generate both tokens |
| `verify_token()` | token, expected_type | TokenPayload | Verify and decode token |
| `blacklist_token()` | token | bool | Add token to blacklist |
| `create_service_token()` | service_name | str | Create service token |

**Token Payload Structure**:
```python
{
    "sub": "user_id",           # Subject (user ID)
    "username": "john_doe",     # Username
    "roles": ["user", "admin"], # User roles
    "exp": 1700140800,          # Expiration (Unix timestamp)
    "iat": 1700139000,          # Issued at (Unix timestamp)
    "jti": "uuid-...",          # JWT ID (unique identifier)
    "token_type": "access"      # Token type
}
```

**Example Usage**:
```python
from auth_service.jwt_manager import JWTManager
from auth_service.config import get_config

config = get_config()
jwt_manager = JWTManager(config.jwt, redis_client)

# Create tokens
token_pair = jwt_manager.create_token_pair(user)
print(f"Access token: {token_pair.access_token}")

# Verify token
payload = jwt_manager.verify_token(token, expected_type="access")
if payload:
    print(f"Valid token for user: {payload.username}")

# Blacklist token (logout)
success = jwt_manager.blacklist_token(token)
```

##### Password Manager (`password.py`)

**Purpose**: Secure password hashing and validation.

**Key Methods**:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `hash_password()` | password | str | Hash password with bcrypt |
| `verify_password()` | password, hash | bool | Verify password against hash |
| `validate_password_strength()` | password | (bool, str) | Check password requirements |
| `generate_secure_password()` | length | str | Generate random password |

**Password Requirements** (configurable):
- Minimum length: 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character (`!@#$%^&*(),.?":{}|<>`)
- Bcrypt rounds: 12 (default)

**Example Usage**:
```python
from auth_service.password import PasswordManager
from auth_service.config import PasswordConfig

password_manager = PasswordManager(PasswordConfig())

# Validate password strength
is_valid, error = password_manager.validate_password_strength("WeakPass")
if not is_valid:
    print(f"Password error: {error}")

# Hash password
password_hash = password_manager.hash_password("SecurePass123!")

# Verify password
is_correct = password_manager.verify_password("SecurePass123!", password_hash)
```

##### User Store (`user_store.py`)

**Purpose**: Redis-backed user storage and management.

**Key Methods**:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `create_user()` | UserCreate | User | Create new user |
| `get_user_by_id()` | user_id | User | Get user by ID |
| `get_user_by_username()` | username | User | Get user by username |
| `get_user_by_email()` | email | User | Get user by email |
| `update_user()` | user | bool | Update user data |
| `delete_user()` | user_id | bool | Delete user |
| `update_last_login()` | user_id | bool | Update login timestamp |
| `change_password()` | user_id, old, new | bool | Change user password |
| `assign_roles()` | user_id, roles | bool | Assign user roles |
| `list_users()` | limit, offset | List[UserResponse] | List all users |

**User Model**:
```python
class User(BaseModel):
    user_id: str
    username: str
    email: str
    password_hash: str
    full_name: Optional[str]
    roles: List[str] = ["user"]
    is_active: bool = True
    is_superuser: bool = False
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime]
```

**Example Usage**:
```python
from auth_service.user_store import UserStore
from auth_service.models import UserCreate

user_store = UserStore(redis_client, password_manager)

# Create user
user_create = UserCreate(
    username="john_doe",
    email="john@example.com",
    password="SecurePass123!",
    full_name="John Doe"
)
user = await user_store.create_user(user_create)

# Get user
user = await user_store.get_user_by_username("john_doe")

# Assign roles
await user_store.assign_roles(user.user_id, ["user", "admin"])
```

#### API Endpoints

##### Authentication Endpoints

**POST /api/v1/auth/register** - Register new user
```json
Request:
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "full_name": "John Doe"
}

Response (201):
{
  "user": {
    "user_id": "uuid-...",
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "roles": ["user"],
    "is_active": true,
    "created_at": "2025-11-16T12:00:00Z",
    "last_login": null
  },
  "tokens": {
    "access_token": "eyJhbGci...",
    "refresh_token": "eyJhbGci...",
    "token_type": "bearer",
    "expires_in": 1800
  }
}
```

**POST /api/v1/auth/login** - Authenticate user
```json
Request:
{
  "username": "john_doe",
  "password": "SecurePass123!"
}

Response (200):
{
  "user": {...},
  "tokens": {...}
}
```

**POST /api/v1/auth/logout** - Blacklist token
```
Headers: Authorization: Bearer <access_token>

Response (200):
{
  "message": "Logged out successfully"
}
```

**POST /api/v1/auth/refresh** - Refresh access token
```json
Request:
{
  "refresh_token": "eyJhbGci..."
}

Response (200):
{
  "access_token": "eyJhbGci...",
  "refresh_token": "eyJhbGci...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**POST /api/v1/auth/validate** - Validate token (for other services)
```
Headers: Authorization: Bearer <token>

Response (200):
{
  "valid": true,
  "user_id": "uuid-...",
  "username": "john_doe",
  "roles": ["user"],
  "token_type": "access"
}
```

##### User Management Endpoints

**GET /api/v1/users/me** - Get current user
```
Headers: Authorization: Bearer <access_token>

Response (200):
{
  "user_id": "uuid-...",
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "roles": ["user"],
  "is_active": true,
  "created_at": "2025-11-16T12:00:00Z",
  "last_login": "2025-11-16T13:00:00Z"
}
```

**POST /api/v1/users/me/password** - Change password
```json
Headers: Authorization: Bearer <access_token>

Request:
{
  "current_password": "OldPass123!",
  "new_password": "NewPass456!"
}

Response (200):
{
  "message": "Password changed successfully"
}
```

##### Admin Endpoints

**GET /api/v1/users** - List users (admin only)
```
Headers: Authorization: Bearer <admin_token>
Query: ?limit=100&offset=0

Response (200):
{
  "users": [{...}, {...}],
  "total": 42,
  "limit": 100,
  "offset": 0
}
```

**POST /api/v1/admin/users/{user_id}/roles** - Assign roles (admin only)
```json
Headers: Authorization: Bearer <admin_token>

Request:
{
  "roles": ["user", "admin"]
}

Response (200):
{
  "message": "Roles assigned successfully"
}
```

**DELETE /api/v1/admin/users/{user_id}** - Delete user (admin only)
```
Headers: Authorization: Bearer <admin_token>

Response (200):
{
  "message": "User deleted successfully"
}
```

##### Service-to-Service Auth

**POST /api/v1/service/auth** - Get service token
```json
Request:
{
  "service_name": "episodic-memory",
  "service_secret": "SERVICE_SECRET"
}

Response (200):
{
  "service_token": "eyJhbGci...",
  "token_type": "service",
  "expires_in": 86400
}
```

#### Configuration

Environment variables:

```bash
# Service
AUTH_HOST=0.0.0.0
AUTH_PORT=8013

# JWT
AUTH_JWT__SECRET_KEY=CHANGE_IN_PRODUCTION  # REQUIRED
AUTH_JWT__ALGORITHM=HS256
AUTH_JWT__ACCESS_TOKEN_EXPIRE_MINUTES=30
AUTH_JWT__REFRESH_TOKEN_EXPIRE_DAYS=7

# Redis
AUTH_REDIS__HOST=redis
AUTH_REDIS__PORT=6379
AUTH_REDIS__DB=1

# Password
AUTH_PASSWORD__MIN_LENGTH=8
AUTH_PASSWORD__REQUIRE_UPPERCASE=true
AUTH_PASSWORD__REQUIRE_LOWERCASE=true
AUTH_PASSWORD__REQUIRE_DIGIT=true
AUTH_PASSWORD__REQUIRE_SPECIAL=true
AUTH_PASSWORD__BCRYPT_ROUNDS=12

# Features
AUTH_ENABLE_REGISTRATION=true
AUTH_ENABLE_REFRESH_TOKENS=true

# Rate Limiting
AUTH_RATE_LIMIT__ENABLED=true
AUTH_RATE_LIMIT__LOGIN_ATTEMPTS_PER_MINUTE=5
AUTH_RATE_LIMIT__REGISTRATION_PER_HOUR=3
```

#### Authentication Middleware

The `shared/utils/python/auth_middleware.py` module provides middleware for protecting service endpoints.

##### AuthMiddleware Class

**Purpose**: aiohttp middleware to validate JWT tokens.

**Usage**:
```python
from shared.utils.python import AuthMiddleware

# Initialize
auth_middleware = AuthMiddleware(auth_service_url="http://auth-service:8013")

# Add to app
app = web.Application(middlewares=[auth_middleware.middleware])
```

##### Decorators

**@public** - Mark endpoint as public (no auth required):
```python
from shared.utils.python import public

@public
async def health(request: web.Request):
    return web.json_response({"status": "ok"})
```

**@require_role** - Require specific role(s):
```python
from shared.utils.python import require_role

@require_role("admin")
async def delete_user(request: web.Request):
    return web.json_response({"message": "Deleted"})

@require_role("admin", "moderator")
async def moderate_content(request: web.Request):
    return web.json_response({"message": "Moderated"})
```

##### Helper Functions

**get_current_user** - Get authenticated user from request:
```python
from shared.utils.python import get_current_user

async def my_endpoint(request: web.Request):
    user = get_current_user(request)
    if user:
        print(f"User: {user['username']}, Roles: {user['roles']}")
```

**has_role** - Check if user has specific role:
```python
from shared.utils.python import has_role

async def my_endpoint(request: web.Request):
    if has_role(request, "admin"):
        # Admin-only logic
        pass
```

#### Service-to-Service Authentication

**ServiceAuth Class** - Manage service tokens:
```python
from shared.utils.python import ServiceAuth

# Initialize
service_auth = ServiceAuth(
    service_name="episodic-memory",
    service_secret=os.getenv("SERVICE_SECRET")
)

# Authenticate
await service_auth.authenticate()

# Use in requests
headers = service_auth.get_auth_header()
response = await client.get(
    "http://other-service/api/...",
    headers=headers
)
```

#### Security Considerations

1. **JWT Secret**: Always use a strong, random secret key in production
2. **HTTPS**: Always use HTTPS to protect tokens in transit
3. **Token Expiration**: Short-lived access tokens with longer refresh tokens
4. **Password Hashing**: Bcrypt with 12 rounds (configurable)
5. **Token Blacklist**: Logout invalidates tokens via Redis
6. **Rate Limiting**: Protect against brute force attacks
7. **Service Secrets**: Store service secrets securely

#### Monitoring

The Auth Service includes comprehensive monitoring:

**Metrics**:
- `http_requests_total{service="auth-service",...}` - Request counts
- `http_request_duration_seconds{service="auth-service",...}` - Latency
- `service_up{service="auth-service"}` - Health status

**Structured Logging**:
- All events in JSON format
- Security events (failed logins, password changes)
- Actionable events for critical security issues

**Actionable Events**:
```json
{
  "event": "login_failed",
  "category": "security",
  "actionable": true,
  "severity": "medium",
  "user_id": "...",
  "reason": "invalid_password"
}
```

Retrieve via Monitoring Aggregator:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
```

#### Integration with Services

Other services can protect endpoints by using the authentication middleware:

```python
from aiohttp import web
from shared.utils.python import (
    AuthMiddleware,
    public,
    require_role,
    get_current_user
)

# Initialize middleware
auth_middleware = AuthMiddleware()

# Create app with middleware
app = web.Application(middlewares=[auth_middleware.middleware])

class EpisodicMemoryService:
    def _setup_routes(self):
        # Public endpoint
        self.app.router.add_get('/health', self.health)

        # Protected endpoints (auth required by default)
        self.app.router.add_post('/api/v1/episodes', self.store_episode)
        self.app.router.add_get('/api/v1/episodes/{id}', self.get_episode)

        # Admin-only endpoint
        self.app.router.add_delete('/api/v1/episodes/{id}', self.delete_episode)

    @public
    async def health(self, request):
        return web.json_response({"status": "ok"})

    async def store_episode(self, request):
        # Auth middleware provides user info
        user_id = request['user_id']
        username = request['username']
        roles = request['roles']

        # Store episode with user attribution
        episode = await request.json()
        episode['user_id'] = user_id
        # ...

    @require_role("admin")
    async def delete_episode(self, request):
        # Only admins can delete
        episode_id = request.match_info['id']
        # ...
```

#### Testing

**Unit Tests**: Password hashing, JWT creation/verification, user CRUD
**Integration Tests**: Complete auth flows, token management, role-based access
**System Tests**: Multi-service authentication, concurrent users

See `services/auth_service/tests/` and `tests/integration/test_auth_*.py`.

#### Complete Documentation

See `services/auth_service/README.md` for complete API reference, examples, and troubleshooting.

---

### 14. Monitoring Aggregator Service (`services/monitoring_aggregator_service/`)

**Language**: Python
**Port**: 8012
**Purpose**: Hierarchical monitoring data aggregation and query API.

#### Complete documentation in Monitoring Aggregator Service README.

---

## Infrastructure

### Docker Compose

#### Full Stack (`docker-compose.yml`)

**Services**:
- Redis (port 6379)
- Milvus + dependencies (etcd, minio) (port 19530)
- All 9 application services (ports 8000-8008)

**Usage**:
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all
docker-compose down

# Rebuild specific service
docker-compose build caching_service
docker-compose up -d caching_service
```

#### Development (`docker-compose.dev.yml`)

**Services**: Redis + Milvus only (infrastructure)

**Usage**:
```bash
# Start infrastructure
docker-compose -f docker-compose.dev.yml up -d

# Run services locally
cd services/vector_store_service && python main.py
cd services/embedding_service && python main.py
# ...
```

#### Testing (`docker-compose.test.yml`)

**Services**: Lightweight with tmpfs volumes for CI/CD

**Usage**:
```bash
# Run tests
docker-compose -f docker-compose.test.yml up -d
pytest tests/integration/ -v
docker-compose -f docker-compose.test.yml down
```

---

## Testing

### Unit Tests

Each service has unit tests in `tests/` directory.

```bash
# Zig tests
cd shared/zig_libs && zig build test

# Python tests
cd services/vector_store_service && pytest tests/ -v
cd services/caching_service && pytest tests/ -v
```

### Integration Tests

Located in `tests/integration/`.

```bash
# Start infrastructure
docker-compose -f docker-compose.dev.yml up -d

# Run integration tests
pytest tests/integration/ -v

# Specific test file
pytest tests/integration/test_memory_workflow.py -v
```

**Test Coverage**:
- Service-to-service communication
- End-to-end memory workflows
- Caching integration
- Error handling and retries

---

## Deployment

### Local Development

1. **Start infrastructure**:
```bash
docker-compose -f docker-compose.dev.yml up -d
```

2. **Run services**:
```bash
# Terminal 1: API Gateway
cd services/api_gateway && zig build run

# Terminal 2: Embedding Service
cd services/embedding_service && python main.py

# Terminal 3: Vector Store
cd services/vector_store_service && python main.py

# ... etc for other services
```

### Production (Docker)

```bash
# Build all images
docker-compose build

# Start all services
docker-compose up -d

# Scale specific service
docker-compose up -d --scale caching_service=3
```

### Kubernetes (Planned)

Helm charts and Kubernetes manifests in `deployment/kubernetes/` (upcoming).

---

## Development Workflow

### Adding New Features

1. **Update schemas** (if needed):
```bash
cd shared/schemas
# Edit .proto files
./generate.sh
```

2. **Implement in Zig** (if performance-critical):
```bash
cd shared/zig_libs/src/math
# Add to appropriate module
# Add tests to tests/
zig build test
```

3. **Implement service logic** (Python):
```bash
cd services/your_service
# Implement in main.py, core logic files
# Add tests
pytest tests/ -v
```

4. **Update documentation**:
```bash
# Update service README
# Update COMPREHENSIVE_REFERENCE.md (this file)
# Update CLAUDE.md with new patterns
```

5. **Add integration tests**:
```bash
cd tests/integration
# Add test covering new feature
pytest test_new_feature.py -v
```

6. **Update Docker**:
```bash
# Update Dockerfile if dependencies changed
# Update docker-compose.yml
docker-compose build your_service
```

### Code Standards

- **Zig**: Follow Zig style guide, use `zig fmt`
- **Python**: PEP 8, type hints, docstrings
- **Documentation**: Update all relevant docs
- **Testing**: Unit tests + integration tests
- **Logging**: Structured logging with context
- **Error Handling**: Graceful degradation, circuit breakers

---

## Future Enhancements

### Phase 4 (In Progress)
- ✅ Consolidation Service (complete)
- ⏳ Distillation Service (retrieval ranking optimization)

### Phase 5-6 (Upcoming)
- Orchestration Service (multi-step workflows)
- Evaluation Service (quality assessment)
- Monitoring and observability stack
- Kubernetes deployment
- Load balancing and auto-scaling

---

**Document Version**: 1.0
**Last Updated**: 2025-11-13
**Maintained By**: Development Team
**References**: See ARCHITECTURE.md, individual service READMEs
