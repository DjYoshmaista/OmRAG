# INTEGRATION_GUIDE.md

**Last Updated**: November 23, 2025
**Project**: Omega-RAG (O-RAG)
**Purpose**: Commands, configurations, and deployment procedures

---

## Document Purpose

This document provides **comprehensive command documentation** for building, testing, deploying, and operating the O-RAG system. All commands are tested and verified.

**Parent Document**: [PROJECT_STATE.md](./PROJECT_STATE.md) (Master Project State)

---

## Quick Command Index

- [Build Commands](#build-commands) - Zig, Protocol Buffers, Docker
- [Test Commands](#test-commands) - Unit, integration, specific services
- [Docker Operations](#docker-operations) - Start, stop, rebuild, logs
- [Monitoring Commands](#monitoring-commands) - Prometheus, Grafana, Loki queries
- [Service Health Checks](#service-health-checks) - Verify service status
- [Development Workflow](#development-workflow) - Common development patterns
- [Troubleshooting](#troubleshooting) - Debug common issues
- [Configuration](#configuration) - Environment variables and config files

---

## Build Commands

### Zig Libraries

**Location**: `shared/zig_libs/`

```bash
# Build and test Zig libraries
cd shared/zig_libs
zig build test

# Build without running tests
zig build

# Run demo executable
zig build run

# Clean build artifacts
rm -rf zig-cache zig-out

# Check Zig version
zig version
```

**Expected Output**:
```
All 6 test suites passed!
- test_vector_ops.zig: PASSED
- test_matrix_ops.zig: PASSED
- test_distance.zig: PASSED
- test_similarity.zig: PASSED
- test_ring_buffer.zig: PASSED
- test_benchmarks.zig: PASSED
```

---

### Protocol Buffers

**Location**: `shared/schemas/`

```bash
# Generate all language bindings (Python, Go, C++, Java)
cd shared/schemas
./generate.sh

# Generate Python only
cd shared/schemas
protoc --python_out=python/ \
       --pyi_out=python/ \
       --grpc_python_out=python/ \
       *.proto

# Verify generated files
ls -la python/*_pb2.py
```

**Generated Files**:
- `python/episode_pb2.py` (Episode schema)
- `python/principle_pb2.py` (Principle schema)
- `python/omrag_common_pb2.py` (Common types)
- `python/*_pb2.pyi` (Type stubs)
- `python/*_pb2_grpc.py` (gRPC services)

**Verify Generation**:
```bash
# Test imports
python -c "from shared.schemas.python import episode_pb2, principle_pb2"
```

---

### API Gateway (Zig)

**Location**: `services/api_gateway/`

```bash
# Build API Gateway
cd services/api_gateway
zig build

# Run tests
zig build test

# Run gateway (standalone)
zig build run

# Clean build
rm -rf zig-cache zig-out
```

---

### Docker Images

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build semantic-memory-service

# Build with no cache (force rebuild)
docker-compose build --no-cache semantic-memory-service

# Build specific services
docker-compose build \
    vector-store-service \
    embedding-service \
    semantic-memory-service

# View build logs
docker-compose build semantic-memory-service --progress=plain
```

---

## Test Commands

### Full Test Suite

```bash
# Run comprehensive test suite (all categories)
/home/yosh/miniconda3/envs/OmRAG/bin/python tests/run_test_suite.py

# Run with verbose output
/home/yosh/miniconda3/envs/OmRAG/bin/python tests/run_test_suite.py --verbose

# Save test reports
/home/yosh/miniconda3/envs/OmRAG/bin/python tests/run_test_suite.py
# Reports saved to: test_reports/report_*.json
```

**Test Suite Categories**:
1. Zig tests (6 files)
2. Protocol Buffer tests (1 file)
3. Shared utils tests (1 file)
4. Service unit tests (14 files)
5. Integration tests (7 files)

---

### Zig Tests

```bash
# All Zig tests
cd shared/zig_libs && zig build test

# Verbose output
cd shared/zig_libs && zig build test --summary all
```

---

### Protocol Buffer Tests

```bash
# All protobuf tests
cd shared/schemas
pytest tests/test_episode_proto.py -v

# Specific test
pytest tests/test_episode_proto.py::test_episode_creation -v

# With coverage
pytest tests/test_episode_proto.py --cov=python --cov-report=html
```

---

### Shared Utilities Tests

```bash
# Connection pool tests
cd shared/utils/python
pytest tests/test_connection_pool.py -v

# Specific test class
pytest tests/test_connection_pool.py::TestCircuitBreakerPattern -v

# With markers
pytest tests/test_connection_pool.py -m asyncio -v
```

---

### Service Unit Tests

```bash
# All service unit tests
pytest services/*/tests/test_*_service.py -v

# Specific service
pytest services/auth_service/tests/test_auth_service.py -v
pytest services/executor_service/tests/test_executor_service.py -v

# Verify test collection (no execution)
pytest --co -q services/executor_service/tests/

# Run with specific markers
pytest services/auth_service/tests/ -m "not slow" -v

# Parallel execution (faster)
pytest services/*/tests/ -n auto
```

**Service Test Files**:
- `services/auth_service/tests/test_auth_service.py` (28 tests)
- `services/caching_service/tests/test_caching_service.py`
- `services/consolidation_service/tests/test_consolidation_service.py`
- `services/distillation_service/tests/test_distillation_service.py`
- `services/embedding_service/tests/test_embedding_service.py`
- `services/episodic_memory_service/tests/test_episodic_memory_service.py`
- `services/executor_service/tests/test_executor_service.py` (28 tests)
- `services/memory_manager_service/tests/test_memory_manager_service.py`
- `services/meta_planner_service/tests/test_meta_planner_service.py`
- `services/monitoring_aggregator_service/tests/test_monitoring_aggregator.py`
- `services/semantic_memory_service/tests/test_semantic_memory_service.py`
- `services/vector_store_service/tests/test_vector_store.py`
- `services/vector_store_service/tests/test_vector_store_service.py`
- `services/working_memory_service/tests/test_working_memory_service.py`

---

### Integration Tests

```bash
# All integration tests
pytest tests/integration/ -v

# Specific test file
pytest tests/integration/test_memory_workflow.py -v
pytest tests/integration/test_auth_middleware_integration.py -v
pytest tests/integration/test_monitoring_stack.py -v

# Specific test
pytest tests/integration/test_memory_workflow.py::test_working_memory_basic_operations -v

# With detailed output
pytest tests/integration/ -v --tb=short

# With logs
pytest tests/integration/ -v --log-cli-level=DEBUG

# Skip slow tests
pytest tests/integration/ -v -m "not slow"
```

**Integration Test Files**:
- `test_caching_integration.py` (8 tests)
- `test_memory_workflow.py` (9 tests)
- `test_meta_planner.py` (12 tests)
- `test_executor.py` (16 tests)
- `test_monitoring_stack.py` (24 tests)
- `test_auth_middleware_integration.py` (14 tests)
- `test_system_with_auth.py` (15 tests)

---

## Docker Operations

### Starting Services

```bash
# Start all services in background
docker-compose up -d

# Start all services with logs (foreground)
docker-compose up

# Start specific services
docker-compose up -d semantic-memory-service episodic-memory-service

# Start with rebuild
docker-compose up -d --build

# Start monitoring stack only
docker-compose up -d prometheus grafana loki promtail
```

---

### Stopping Services

```bash
# Stop all services
docker-compose stop

# Stop specific service
docker-compose stop semantic-memory-service

# Stop and remove containers
docker-compose down

# Stop and remove containers, volumes, and networks
docker-compose down -v

# Stop and remove everything including images
docker-compose down -v --rmi all
```

---

### Restarting Services

```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart semantic-memory-service

# Rebuild and restart specific service
docker-compose build semantic-memory-service && \
docker-compose up -d semantic-memory-service

# Rebuild and restart multiple services
docker-compose build episodic-memory-service semantic-memory-service && \
docker-compose up -d episodic-memory-service semantic-memory-service
```

---

### Viewing Logs

```bash
# Tail logs from all services
docker-compose logs -f

# Tail logs from specific service
docker logs orag-semantic-memory -f

# Last 50 lines
docker logs orag-semantic-memory --tail 50

# Last 100 lines with timestamps
docker logs orag-semantic-memory --tail 100 -t

# Grep for errors
docker logs orag-semantic-memory --tail 200 | grep -i error

# View logs from multiple services
docker-compose logs -f semantic-memory episodic-memory

# Save logs to file
docker logs orag-semantic-memory > semantic-memory-logs.txt
```

**Service Container Names**:
- `orag-vector-store`
- `orag-embedding`
- `orag-working-memory`
- `orag-episodic-memory`
- `orag-semantic-memory`
- `orag-caching`
- `orag-memory-manager`
- `orag-consolidation`
- `orag-distillation`
- `orag-meta-planner`
- `orag-executor`
- `orag-monitoring-aggregator`
- `orag-auth`

---

### Checking Service Status

```bash
# List all containers
docker ps

# List with specific format
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# List specific service
docker ps --filter "name=semantic-memory"

# Check if service is running
docker ps --filter "name=semantic-memory" --filter "status=running"

# View resource usage
docker stats orag-semantic-memory

# View resource usage for all services
docker stats $(docker ps --format '{{.Names}}' | grep orag)
```

---

### Inspecting Services

```bash
# Inspect service configuration
docker inspect orag-semantic-memory

# Get IP address
docker inspect orag-semantic-memory | grep IPAddress

# Get environment variables
docker inspect orag-semantic-memory | grep -A 50 Env

# View docker-compose config
docker-compose config

# Validate docker-compose.yml
docker-compose config --quiet
```

---

### Executing Commands in Containers

```bash
# Execute bash in running container
docker exec -it orag-semantic-memory /bin/bash

# Run Python command
docker exec orag-semantic-memory python -c "print('Hello')"

# Check Python packages
docker exec orag-semantic-memory pip list

# Test service imports
docker exec orag-semantic-memory python -c "from semantic_memory import SemanticMemory"

# View service files
docker exec orag-semantic-memory ls -la /app
```

---

## Service Health Checks

### Individual Service Health

```bash
# Vector Store Service (8001)
curl http://localhost:8001/health | python -m json.tool

# Embedding Service (8002)
curl http://localhost:8002/health | python -m json.tool

# Working Memory Service (8003)
curl http://localhost:8003/health | python -m json.tool

# Episodic Memory Service (8004)
curl http://localhost:8004/health | python -m json.tool

# Semantic Memory Service (8005)
curl http://localhost:8005/health | python -m json.tool

# Caching Service (8006)
curl http://localhost:8006/health | python -m json.tool

# Memory Manager Service (8007)
curl http://localhost:8007/health | python -m json.tool

# Consolidation Service (8008)
curl http://localhost:8008/health | python -m json.tool

# Distillation Service (8009)
curl http://localhost:8009/health | python -m json.tool

# Meta-Planner Service (8010)
curl http://localhost:8010/health | python -m json.tool

# Executor Service (8011)
curl http://localhost:8011/health | python -m json.tool

# Monitoring Aggregator Service (8012)
curl http://localhost:8012/health | python -m json.tool

# Auth Service (8013)
curl http://localhost:8013/health | python -m json.tool
```

---

### Batch Health Check

```bash
#!/bin/bash
# Check all services
for port in 8001 8002 8003 8004 8005 8006 8007 8008 8009 8010 8011 8012 8013; do
    echo "=== Port $port ==="
    curl -s http://localhost:$port/health | python -m json.tool || echo "❌ FAILED"
done
```

---

### Service Metrics Endpoints

```bash
# Get Prometheus metrics from service
curl http://localhost:8005/metrics

# Get specific metric
curl -s http://localhost:8005/metrics | grep omrag_semantic_memory

# Count metrics
curl -s http://localhost:8005/metrics | grep "^omrag_" | wc -l
```

---

## Monitoring Commands

### Prometheus

**URL**: http://localhost:9090

```bash
# Check Prometheus health
curl http://localhost:9090/-/healthy

# Check ready status
curl http://localhost:9090/-/ready

# View targets
curl http://localhost:9090/api/v1/targets | python -m json.tool

# Check specific target
curl http://localhost:9090/api/v1/targets | \
    python -m json.tool | grep semantic-memory -A 5

# Query metric
curl 'http://localhost:9090/api/v1/query?query=up' | python -m json.tool

# Query service-specific metric
curl 'http://localhost:9090/api/v1/query?query=omrag_http_requests_total{service="semantic-memory"}' | \
    python -m json.tool

# Query range (last hour)
curl 'http://localhost:9090/api/v1/query_range?query=up&start=2025-11-23T00:00:00Z&end=2025-11-23T01:00:00Z&step=60s' | \
    python -m json.tool

# List all metrics
curl http://localhost:9090/api/v1/label/__name__/values | python -m json.tool
```

---

### Grafana

**URL**: http://localhost:3000
**Login**: admin / admin

```bash
# Check Grafana health
curl http://localhost:3000/api/health

# List datasources
curl -u admin:admin http://localhost:3000/api/datasources | python -m json.tool

# List dashboards
curl -u admin:admin http://localhost:3000/api/search | python -m json.tool

# Get specific dashboard
curl -u admin:admin http://localhost:3000/api/dashboards/uid/omrag-system | \
    python -m json.tool
```

---

### Loki

**URL**: http://localhost:3100

```bash
# Check Loki health
curl http://localhost:3100/ready

# Query logs for specific service
curl -G -s 'http://localhost:3100/loki/api/v1/query' \
    --data-urlencode 'query={service="semantic-memory"}' | python -m json.tool

# Query logs with time range
curl -G -s 'http://localhost:3100/loki/api/v1/query_range' \
    --data-urlencode 'query={service="semantic-memory"}' \
    --data-urlencode 'start=1700000000000000000' \
    --data-urlencode 'end=1700100000000000000' | python -m json.tool

# List available labels
curl -s http://localhost:3100/loki/api/v1/labels | python -m json.tool

# Get label values
curl -s http://localhost:3100/loki/api/v1/label/service/values | python -m json.tool
```

---

### Monitoring Aggregator Service

**Port**: 8012

```bash
# Get aggregated metrics for specific service
curl http://localhost:8012/api/metrics/service/semantic-memory | python -m json.tool

# Get tier-level metrics
curl http://localhost:8012/api/metrics/tier/memory | python -m json.tool

# Get system-wide metrics
curl http://localhost:8012/api/metrics/system | python -m json.tool

# Get actionable events
curl http://localhost:8012/api/events/actionable | python -m json.tool

# Get tier health
curl http://localhost:8012/api/health/tier/memory | python -m json.tool

# Get service health
curl http://localhost:8012/api/health/service/semantic-memory | python -m json.tool
```

---

## Development Workflow

### Common Development Patterns

#### 1. Fix and Test Single Service

```bash
# 1. Make code changes to service
vim services/semantic_memory_service/main.py

# 2. Rebuild service
docker-compose build semantic-memory-service

# 3. Restart service
docker-compose up -d semantic-memory-service

# 4. Check logs
docker logs orag-semantic-memory --tail 50 -f

# 5. Test service health
curl http://localhost:8005/health | python -m json.tool

# 6. Run service tests
pytest services/semantic_memory_service/tests/ -v

# 7. Run integration tests
pytest tests/integration/test_memory_workflow.py -v
```

#### 2. Update Protocol Buffers

```bash
# 1. Modify .proto file
vim shared/schemas/principle.proto

# 2. Regenerate bindings
cd shared/schemas && ./generate.sh

# 3. Rebuild affected services
docker-compose build semantic-memory-service episodic-memory-service

# 4. Restart affected services
docker-compose up -d semantic-memory-service episodic-memory-service

# 5. Test protobuf schemas
pytest shared/schemas/tests/test_episode_proto.py -v
```

#### 3. Update Zig Libraries

```bash
# 1. Make changes to Zig code
vim shared/zig_libs/src/math/vector_ops.zig

# 2. Test Zig changes
cd shared/zig_libs && zig build test

# 3. Rebuild API Gateway (uses Zig)
cd services/api_gateway && zig build

# 4. Test API Gateway
cd services/api_gateway && zig build test

# 5. Rebuild Python services that use Zig (if bindings updated)
docker-compose build vector-store-service embedding-service
```

#### 4. Fix Integration Test Failures

```bash
# 1. Run failing test with verbose output
pytest tests/integration/test_memory_workflow.py::test_semantic_memory_principle_storage -vv

# 2. Check service logs
docker logs orag-semantic-memory --tail 100

# 3. Manually test endpoint
curl -X POST http://localhost:8005/store \
    -H "Content-Type: application/json" \
    -d '{"id": "test", "title": "Test"}'

# 4. Fix code
vim services/semantic_memory_service/main.py

# 5. Rebuild and retest
docker-compose build semantic-memory-service && \
docker-compose up -d semantic-memory-service && \
pytest tests/integration/test_memory_workflow.py::test_semantic_memory_principle_storage -vv
```

---

## Troubleshooting

### Service Won't Start

```bash
# 1. Check container status
docker ps -a --filter "name=semantic-memory"

# 2. View full logs
docker logs orag-semantic-memory

# 3. Check for port conflicts
sudo lsof -i :8005

# 4. Inspect container
docker inspect orag-semantic-memory | grep -A 20 State

# 5. Try running service manually
docker run -it --rm orag-semantic-memory bash
python main.py
```

---

### Import Errors

```bash
# 1. Check Python environment
docker exec orag-semantic-memory python --version

# 2. Check installed packages
docker exec orag-semantic-memory pip list

# 3. Test imports
docker exec orag-semantic-memory python -c "from semantic_memory import SemanticMemory"

# 4. Check sys.path
docker exec orag-semantic-memory python -c "import sys; print('\n'.join(sys.path))"

# 5. Rebuild with no cache
docker-compose build --no-cache semantic-memory-service
```

---

### Connection Errors

```bash
# 1. Check if target service is running
docker ps --filter "name=semantic-memory"

# 2. Test network connectivity
docker exec orag-executor ping semantic-memory

# 3. Test port accessibility
docker exec orag-executor curl http://semantic-memory:8005/health

# 4. Check Docker network
docker network inspect orag-network

# 5. View service environment variables
docker exec orag-executor env | grep SEMANTIC
```

---

### Database Connection Issues

```bash
# Milvus
docker exec orag-semantic-memory python -c \
    "from pymilvus import connections; connections.connect('default', host='milvus', port='19530')"

# Redis
docker exec orag-auth redis-cli -h redis ping
```

---

## Configuration

### Environment Variables

**Location**: `docker-compose.yml`, individual `config.py` files

**Common Variables**:
```bash
# Service configuration
SERVICE_NAME=semantic-memory
SERVICE_PORT=8005
LOG_LEVEL=INFO

# Milvus configuration
MILVUS_HOST=milvus
MILVUS_PORT=19530

# Redis configuration
REDIS_HOST=redis
REDIS_PORT=6379

# Monitoring
PROMETHEUS_PORT=9090
GRAFANA_PORT=3000
LOKI_PORT=3100
```

---

### Service-Specific Configuration

See individual `services/*/config.py` files for detailed configuration options.

**Auth Service** (`services/auth_service/config.py`):
```python
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7
```

**Semantic Memory Service** (`services/semantic_memory_service/config.py`):
```python
MILVUS_HOST = os.getenv("MILVUS_HOST", "localhost")
MILVUS_PORT = int(os.getenv("MILVUS_PORT", "19530"))
COLLECTION_NAME = "principles"
EMBEDDING_DIM = 768
```

---

## Summary

This guide covers the essential commands for working with the O-RAG system. For more detailed information:

- **Architecture**: [documentation/ARCHITECTURE.md](./documentation/ARCHITECTURE.md)
- **API Reference**: [documentation/COMPREHENSIVE_REFERENCE.md](./documentation/COMPREHENSIVE_REFERENCE.md)
- **Error Fixes**: [CRITICAL_ERRORS.md](./CRITICAL_ERRORS.md)
- **Current Status**: [CURRENT_STATE.md](./CURRENT_STATE.md)

---

**Navigation**:
- **Parent**: [PROJECT_STATE.md](./PROJECT_STATE.md) (Master Project State)
- **System Status**: [CURRENT_STATE.md](./CURRENT_STATE.md) (Test results, service health)
- **Error Fixes**: [CRITICAL_ERRORS.md](./CRITICAL_ERRORS.md) (Priority-ordered errors)
- **Roadmap**: [DEVELOPMENT_ROADMAP.md](./DEVELOPMENT_ROADMAP.md) (Future plans)
