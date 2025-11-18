# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Omega-RAG (O-RAG)** is a production-grade Retrieval-Augmented Generation (RAG) system with a hybrid architecture combining Zig for performance-critical operations and Python for ML/AI integration. The project implements a three-tiered memory system (Working, Episodic, Semantic) with reinforcement learning-powered memory management.

Key differentiators:
- High-performance Zig libraries for vector operations, distance metrics, and similarity search
- Protocol Buffers for cross-language communication
- Microservices architecture designed for Kubernetes deployment
- RL-powered intelligent memory consolidation

## Essential Build Commands

### Zig Libraries

Located in `shared/zig_libs/`:

```bash
# Build the Zig libraries
cd shared/zig_libs
zig build

# Run all tests
zig build test

# Run the demo executable
zig build run
```

The build system automatically runs tests from the `tests/` directory, including:
- `test_vector_ops.zig` - Vector operations
- `test_matrix_ops.zig` - Matrix operations
- `test_distance.zig` - Distance metrics
- `test_similarity.zig` - Similarity algorithms
- `test_ring_buffer.zig` - Ring buffer data structure

### Protocol Buffers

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

### Services

```bash
# Build and test API Gateway
cd services/api_gateway
zig build test

# Run API Gateway
zig build run

# Run Vector Store Service (requires Milvus running)
cd services/vector_store_service
python main.py

# Run Embedding Service
cd services/embedding_service
python main.py
```

## Architecture

### Hybrid Language Strategy

**Zig** (`shared/zig_libs/src/`):
- Mathematical operations requiring maximum performance
- Vector operations: dot product, norms, cosine similarity, batch operations
- Distance metrics: Euclidean, Manhattan, Cosine, Hamming, and 8+ more
- Similarity metrics: Cosine, Pearson, Jaccard, Dice, and 6+ kernel functions
- Matrix operations: multiplication, transpose, determinant, trace
- Data structures: RingBuffer for efficient buffering

**Python** (`shared/utils/python/`, `shared/schemas/python/`):
- ML/AI integration (PyTorch, transformers)
- Service orchestration and API endpoints
- Connection pooling with circuit breaker pattern
- Protocol Buffer helper utilities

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

## Memory Architecture

Three-tiered system inspired by cognitive psychology:

1. **Working Memory**: Short-term session state (Redis-backed, ephemeral)
2. **Episodic Memory**: Complete task execution trajectories (Milvus vector storage)
3. **Semantic Memory**: Abstracted patterns and principles (generated via consolidation)

Background consolidation process clusters similar episodes using Zig-optimized similarity search, then synthesizes patterns via LLM.

## Technology Stack

- **Languages**: Zig (performance), Python 3.11+ (ML/orchestration)
- **Vector DB**: Milvus for embeddings and similarity search
- **Cache**: Redis for working memory and caching
- **Serialization**: Protocol Buffers (cross-language)
- **ML Framework**: PyTorch, Transformers, ONNX Runtime
- **Orchestration**: Kubernetes, Docker, Terraform, Helm
- **Monitoring**: Prometheus, Grafana, Jaeger, Loki

## Development Workflow

### Adding New Zig Functionality

1. Implement in appropriate module under `shared/zig_libs/src/`
2. Export from `root.zig` if part of public API
3. Add tests to `shared/zig_libs/tests/test_*.zig`
4. Update `build.zig` if adding new test files
5. Run `zig build test` to verify

### Adding Protocol Buffer Schemas

1. Create or modify `.proto` files in `shared/schemas/`
2. Run `./generate.sh` to generate bindings
3. Update `python/__init__.py` to export new types
4. Add tests to verify serialization/deserialization

### Adding Python Utilities

1. Implement in `shared/utils/python/`
2. Add async/await support where appropriate
3. Integrate with connection pool manager if accessing datastores
4. Add comprehensive tests with pytest
5. Document key functions and classes

### Creating New Services with Monitoring

All new services must include monitoring from the start. Follow this workflow:

1. **Copy the service template**:
   ```bash
   cp shared/templates/service_monitoring_template.py services/my_new_service/main.py
   ```

2. **Replace placeholders**:
   - `{{SERVICE_NAME}}` → Service name (e.g., `"my-new-service"`)
   - `{{SERVICE_NAME_UPPER}}` → Uppercase (e.g., `"MY_NEW_SERVICE"`)
   - `{{SERVICE_CLASS_NAME}}` → Class name (e.g., `"MyNewService"`)
   - `{{SERVICE_PORT}}` → Port number (e.g., `"8013"`)
   - `{{SERVICE_TIER}}` → Tier (e.g., `"orchestration"`)

3. **Create configuration** (`config.py`), `requirements.txt`, and `Dockerfile`

4. **Add to infrastructure**:
   - Add service to `docker-compose.yml`
   - Add scrape config to `monitoring/prometheus/prometheus.yml`
   - Add service to tier config in `services/monitoring_aggregator_service/config.py`

5. **Create documentation**:
   - Service README with monitoring section
   - Update `documentation/COMPREHENSIVE_REFERENCE.md`

6. **Add integration tests**

See `shared/templates/README.md` for complete step-by-step instructions.

## Key Design Decisions

### Why Zig?
- Zero-cost abstractions for hot paths (vector/matrix ops)
- Manual memory control for predictable performance
- C interop for BLAS/LAPACK integration potential
- Compile-time safety without runtime overhead

### Why Protocol Buffers?
- Cross-language support (Python, Zig, Go, C++)
- Schema evolution and version compatibility
- Efficient binary serialization
- Strong typing with code generation

### Microservices Rationale
- Independent scaling of services (planned architecture)
- Technology diversity (right tool per service)
- Fault isolation with circuit breakers
- Parallel development of components

## Project Status

**Current Phase**: Phase 7 - Authentication & Security ✅ **100% COMPLETE**

Phase 1 (Foundation) - ✅ **100% COMPLETE**:
- Zig mathematical libraries (vector, matrix, distance, similarity)
- Protocol Buffer schemas (all 8 schemas created)
- Connection pool manager with circuit breaker pattern
- Build system and test infrastructure

Phase 2 (Infrastructure) - ✅ **100% COMPLETE**:
- ✅ API Gateway (Zig) - Complete with routing, rate limiting, middleware
- ✅ Vector Store Service (Python + Zig) - Complete with Milvus integration
- ✅ Embedding Service (Python + Zig) - Complete with transformer models

Phase 3 (Memory Tiers) - ✅ **100% COMPLETE**:
- ✅ Working Memory Service - Redis-backed session storage
- ✅ Episodic Memory Service - Episode storage with similarity search
- ✅ Semantic Memory Service - Principle storage and consolidation
- ✅ Caching Service - Multi-layer L1/L2 cache with Lua scripts, hot key detection
- ✅ Memory Manager Service - RL-powered decision making with PPO agent

Phase 4 (Intelligence Layer) - ✅ **100% COMPLETE**:
- ✅ Consolidation Service - Episode clustering, LLM synthesis, background tasks
- ✅ Distillation Service - Retrieval ranking optimization
- ✅ Meta-Planner Service - LLM-powered plan generation with memory retrieval
- ✅ Executor Service - Tool-based plan execution with trajectory tracking

Phase 5 (Core Services Integration) - ✅ **100% COMPLETE**:
- ✅ 12/12 core services implemented and containerized
- ✅ Docker Compose orchestration (full stack, dev, test configs)
- ✅ 62 integration tests covering service-to-service communication
- ✅ Complete E2E workflow: Problem → Plan → Execute → Store → Consolidate

Phase 6 (Monitoring & Observability) - ✅ **100% COMPLETE** (Sessions 7-8):
- ✅ Prometheus metrics infrastructure (40+ metrics defined)
- ✅ Grafana dashboards (16-panel system overview)
- ✅ Loki log aggregation with Promtail
- ✅ AlertManager with 16 alert rules
- ✅ Structured logging (structlog) for all services
- ✅ Event-based logging for operational triggers
- ✅ FastAPI/aiohttp integration middleware
- ✅ 24 monitoring integration tests
- ✅ Complete deployment and integration guides
- ✅ **[Session 8]** Automated monitoring integration into all 10 core services
- ✅ **[Session 8]** Hierarchical Monitoring Aggregator Service (Port 8012)
- ✅ **[Session 8]** Service tier organization (storage, ml, memory, infrastructure, orchestration, intelligence)
- ✅ **[Session 8]** Unified query API for metrics, logs, and actionable events
- ✅ **[Session 8]** Service templates for future monitoring integration
- ✅ **[Session 8]** Comprehensive monitoring documentation (500+ lines)
- ✅ **[Session 8]** All service READMEs updated with monitoring sections

Phase 7 (Authentication & Security) - ✅ **100% COMPLETE** (Session 9):
- ✅ **Auth Service** (Port 8013) - Complete JWT-based authentication system
  - JWT token management (access, refresh, service tokens)
  - Bcrypt password hashing with strength validation
  - Redis-backed user storage and token blacklist
  - Role-based access control (RBAC)
  - Service-to-service authentication
  - Complete HTTP API with 11 endpoints
  - Prometheus metrics and structured logging
- ✅ **Authentication Middleware** (`shared/utils/python/auth_middleware.py`)
  - AuthMiddleware for protecting service endpoints
  - Decorators: `@public`, `@require_auth`, `@require_role`
  - Helper functions: `get_current_user`, `has_role`
  - ServiceAuth class for inter-service communication
- ✅ **Integration Tests** - 252+ total tests across all services
  - 100+ Auth Service unit tests
  - 50+ Authentication middleware integration tests
  - 40+ System-wide authentication tests
  - End-to-end authentication flows
  - Concurrent user scenarios (20+ concurrent users)
  - Security event logging validation
- ✅ **Infrastructure Updates**
  - Docker Compose configuration for Auth Service
  - Prometheus scraping for auth-service metrics
  - "security" tier added to Monitoring Aggregator
- ✅ **Documentation**
  - Auth Service README (500+ lines)
  - COMPREHENSIVE_REFERENCE.md updated with Auth Service
  - Middleware usage examples and security best practices

**System Status**: Production-ready microservices with comprehensive authentication and security. All 13 services deployed with monitoring, logging, and JWT-based authentication. 252+ integration tests ensure system reliability.

See `documentation/ARCHITECTURE.md` for comprehensive 22-phase roadmap (45 weeks, 1-2 developers).
See `documentation/COMPREHENSIVE_REFERENCE.md` for complete system documentation.
See `documentation/MONITORING_GUIDE.md` for complete monitoring system documentation.
See `documentation/MONITORING_QUICK_REFERENCE.md` for quick monitoring commands and queries.
See `documentation/MONITORING_INTEGRATION_SUMMARY.md` for Session 8 integration summary.

## Common Patterns

### Zig Error Handling
All fallible operations return error unions. Always handle or propagate errors:
```zig
const result = try operation_that_might_fail();
```

### Vector Operations
Caller owns memory for vectors. Use arena allocator for batches:
```zig
var arena = std.heap.ArenaAllocator.init(allocator);
defer arena.deinit();
const vectors = try allocate_vectors(arena.allocator());
```

### Protocol Buffer Optional Fields
Use helper functions to handle proto3 optional field pattern:
```python
from shared.schemas.python.filter_helpers import create_episode_filter
filter = create_episode_filter(min_reward=0.5)  # Only sets fields provided
```

### Connection Pool Usage
Always use async context manager:
```python
manager = get_pool_manager()
async with manager.get_redis_connection("pool_name") as conn:
    await conn.set("key", "value")
```

### Authentication with Middleware
Protect service endpoints using AuthMiddleware:
```python
from shared.utils.python import AuthMiddleware, public, require_role

# Setup middleware
auth_middleware = AuthMiddleware(auth_service_url="http://localhost:8013")
app.middlewares.append(auth_middleware.middleware)

# Mark public endpoints
@public
async def health_check(request):
    return web.json_response({"status": "healthy"})

# Require authentication
@require_role("admin")
async def admin_endpoint(self, request):
    user_id = request['user_id']  # Available in request context
    return web.json_response({"admin_action": "completed"})
```

### Service-to-Service Authentication
Use ServiceAuth helper for inter-service calls:
```python
from shared.utils.python import ServiceAuth

service_auth = ServiceAuth(
    auth_service_url="http://localhost:8013",
    service_name="my-service",
    service_secret="CHANGE_THIS_SERVICE_SECRET"
)

async with httpx.AsyncClient() as client:
    headers = await service_auth.get_auth_headers()
    response = await client.get(
        "http://other-service:8001/api/endpoint",
        headers=headers
    )
```

## File Organization

```
shared/
├── zig_libs/           # Zig performance libraries
│   ├── src/
│   │   ├── root.zig    # Library entry point
│   │   ├── math/       # Vector, matrix, distance, similarity
│   │   └── datastructures/  # Ring buffer, etc.
│   └── tests/          # Comprehensive test suite
├── schemas/            # Protocol Buffer definitions
│   ├── *.proto         # Schema definitions (8 total)
│   ├── generate.sh     # Code generation script
│   └── python/         # Generated Python bindings
└── utils/              # Shared utilities
    └── python/
        ├── connection_pool.py
        └── tests/

services/
├── api_gateway/              # Zig-based API gateway
│   ├── src/                  # Source files (main, router, rate_limiter, middleware, config)
│   ├── build.zig             # Build configuration
│   └── build.zig.zon         # Package dependencies
├── vector_store_service/     # Python + Zig vector storage
│   ├── vector_store.py       # Milvus integration
│   ├── main.py               # HTTP service
│   ├── config.py             # Configuration
│   └── tests/                # Unit tests
├── embedding_service/        # Python + Zig embedding generation
│   ├── embedder.py           # Core embedding logic
│   ├── main.py               # HTTP service
│   ├── config.py             # Configuration
│   └── README.md
└── [9 more services pending]
```

## Performance Considerations

- Vector operations are optimized for batch processing - prefer `batchCosineSimilarity` over loops
- Distance computation uses squared distances where possible to avoid sqrt
- Matrix operations use row-major storage for cache efficiency
- Connection pools maintain minimum connections for latency reduction
- Circuit breakers prevent cascade failures under load

## Service Documentation

Each service has its own README with detailed API documentation:

- `services/api_gateway/README.md` - HTTP gateway with routing and rate limiting
- `services/vector_store_service/README.md` - Milvus vector storage API
- `services/embedding_service/README.md` - Text embedding generation API
- `services/auth_service/README.md` - JWT-based authentication and authorization API
- `services/monitoring_aggregator_service/README.md` - Hierarchical monitoring aggregation API

## Documentation System

### Core Documentation Files

The project maintains a comprehensive, layered documentation system:

1. **`documentation/COMPREHENSIVE_REFERENCE.md`** - **PRIMARY REFERENCE**
   - Complete system documentation covering all components
   - Detailed API documentation for all services
   - Function/method/class references with usage examples
   - Architecture diagrams and data flow explanations
   - Code patterns and best practices
   - **Update this file when**:
     - Adding new services or major features
     - Changing APIs or interfaces
     - Adding new Zig libraries or Protocol Buffer schemas
     - Modifying architectural patterns

2. **`documentation/ARCHITECTURE.md`**
   - High-level system architecture
   - 22-phase development roadmap
   - Technology stack decisions
   - Deployment strategies

3. **`services/*/README.md`**
   - Service-specific documentation
   - API endpoint details
   - Configuration options
   - Usage examples and troubleshooting

4. **`GEMINI.md`**
   - Session-by-session development changelog
   - Tracks what was built, when, and why
   - Historical context for decisions

5. **`CLAUDE.md`** (this file)
   - Quick reference for Claude Code sessions
   - Common commands and patterns
   - Project status and priorities

### Documentation Workflow Rules

**IMPORTANT: Follow these rules during all development sessions:**

#### 1. When Adding New Features

After implementing a new feature (service, library, schema, etc.):

1. **Update `COMPREHENSIVE_REFERENCE.md`** with:
   - Component purpose and architecture
   - All public APIs, functions, methods, classes
   - Usage examples with code snippets
   - Configuration options
   - Integration points with other services

2. **Update service README** (`services/*/README.md`) with:
   - Detailed endpoint documentation
   - Request/response examples
   - Configuration environment variables
   - Running instructions

3. **Update `CLAUDE.md`**:
   - Add to "Project Status" section
   - Update "Common Patterns" if introducing new patterns
   - Add to "Service Documentation" references

4. **Update `GEMINI.md`**:
   - Append development session notes
   - Document key decisions and rationale

#### 2. When Modifying Existing Features

When changing APIs, refactoring, or updating implementations:

1. **Update `COMPREHENSIVE_REFERENCE.md`**:
   - Revise affected sections
   - Update code examples if APIs changed
   - Add migration notes if breaking changes

2. **Update service README**:
   - Revise endpoint documentation
   - Update examples
   - Add deprecation notices if needed

3. **Add to `GEMINI.md`**:
   - Document what changed and why
   - Note any breaking changes

#### 3. Documentation Verification

Before completing a development session:

- [ ] All new code has corresponding documentation
- [ ] `COMPREHENSIVE_REFERENCE.md` is updated with new APIs
- [ ] Service READMEs are current
- [ ] Examples in documentation are tested and work
- [ ] `CLAUDE.md` project status reflects current state

#### 4. Documentation Standards

**Code Examples**:
- Must be complete and runnable
- Include imports and initialization
- Show realistic use cases
- Include error handling where relevant

**API Documentation**:
- Document all parameters with types
- Specify return types
- List possible errors/exceptions
- Include usage examples

**Service Documentation**:
- List all endpoints with HTTP methods
- Provide curl examples
- Document all configuration options
- Include troubleshooting section

### Quick Documentation Commands

```bash
# View comprehensive reference
cat documentation/COMPREHENSIVE_REFERENCE.md

# Find specific API documentation
grep -A 20 "class YourClass" documentation/COMPREHENSIVE_REFERENCE.md

# List all service READMEs
find services -name "README.md"

# Check project status
head -50 CLAUDE.md | grep -A 30 "Project Status"
```

## References

- **Complete system documentation**: `documentation/COMPREHENSIVE_REFERENCE.md` ⭐ **PRIMARY REFERENCE**
- **Architecture and roadmap**: `documentation/ARCHITECTURE.md`
- **Development history**: `GEMINI.md` (tracks session-by-session changes)
- **Service-specific docs**: `services/*/README.md` for individual services
- **Quick reference**: `CLAUDE.md` (this file) for common patterns and commands
