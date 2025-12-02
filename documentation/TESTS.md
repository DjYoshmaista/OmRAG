The build system automatically runs tests from the `tests/` directory, including:
- `test_vector_ops.zig` - Vector operations
- `test_matrix_ops.zig` - Matrix operations
- `test_distance.zig` - Distance metrics
- `test_similarity.zig` - Similarity algorithms
- `test_ring_buffer.zig` - Ring buffer data structurev### Protocol Buffers

Located in `shared/schemas/`:

```bash
# Generate Python, Go, C++, and Java bindings from .proto files
cd shared/schemas
./generate.sh
```

This generates code in `python/`, `go/`, `cpp/`, and `java/` subdirectories from the following schemas:
- `episode.proto` - Complete task execution episodes
- `principle.proto` - Abstracted patterns from episodes
- `memory_operation.proto` - Memory operations
- `retrieval_request.proto` - Retrieval requests
- `plan.proto` - Execution plans
- `execution_result.proto` - Execution results
- `cache_entry.proto` - Cache entries
- `common.proto` - Common types


### Python Tests

```bash
# Run tests for connection pool utilities
cd shared/utils/python
pytest tests/test_connection_pool.py -v

# Run tests for Protocol Buffer schemas
cd shared/schemas
pytest tests/test_episode_proto.py -v

# Run tests for Vector Store Service
cd services/vector_store_service
pytest tests/test_vector_store.py -v
```

### Key Modules

#### Zig Math Library (`shared/zig_libs/src/`)

Entry point: `root.zig` exports namespaced modules:
- `math.vector_ops` - Vector struct and operations
- `math.matrix_ops` - Matrix struct and operations
- `math.distance` - 12+ distance algorithms with batch operations
- `math.similarity` - 10+ similarity algorithms with kernels
- `datastructures` - Ring buffer and other data structures

Access pattern:
```zig
const zig_libs = @import("zig_libs");
const Vector = zig_libs.math.Vector;
const distance = zig_libs.math.distance;
```

#### Connection Pool Manager (`shared/utils/python/connection_pool.py`)

Production-grade connection pooling with:
- Async/await support for Redis and Milvus
- Circuit breaker pattern for fault tolerance
- Health monitoring with periodic checks
- Metrics collection (request counts, latencies, failure rates)
- Graceful degradation on connection failures

Key classes: `ConnectionPoolManager`, `RedisConnectionPool`, `MilvusConnectionPool`, `CircuitBreaker`

#### Episode Schema (`shared/schemas/episode.proto`)

Represents complete task execution trajectories in episodic memory:
- **Episode**: ID, timestamps, problem, plan, trajectory, outcome, metadata, embedding
- **Problem**: Description, category, difficulty, domain, context
- **Plan**: Strategy, subtasks, estimated duration, confidence
- **Trajectory**: Execution steps, duration, tool calls, retries
- **Outcome**: Success, result, reward (-1.0 to 1.0), quality score, metrics

Operations: store, get, search with similarity, batch operations, statistics

#### Filter Helpers (`shared/schemas/python/filter_helpers.py`)

Simplifies creating Protocol Buffer filter messages with proper optional field handling:
```python
create_episode_filter(
    success_only=True,
    categories=["coding", "debugging"],
    min_reward=0.5,
    created_after=datetime.now() - timedelta(days=7)
)
```


