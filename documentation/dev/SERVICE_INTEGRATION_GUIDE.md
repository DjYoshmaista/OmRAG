# Service Integration Guide

**Version:** 1.0.0
**Last Updated:** November 18, 2025
**Status:** Complete for Phases 1-7

---

## Table of Contents

1. [Overview](#overview)
2. [Service Architecture](#service-architecture)
3. [Service Tiers](#service-tiers)
4. [Service Dependencies](#service-dependencies)
5. [Communication Patterns](#communication-patterns)
6. [Integration Testing](#integration-testing)
7. [Deployment & Orchestration](#deployment--orchestration)
8. [Monitoring & Observability](#monitoring--observability)
9. [Security & Authentication](#security--authentication)
10. [Troubleshooting](#troubleshooting)

---

## Overview

Omega-RAG (O-RAG) is a microservices-based RAG system with 13 independent services organized into functional tiers. This guide explains how services integrate, communicate, and work together to deliver the complete system functionality.

### System Components

- **13 Microservices**: Independent, scalable services
- **793+ Unit Tests**: Comprehensive test coverage
- **106+ Integration Tests**: Service-to-service validation
- **Full E2E Workflows**: Problem → Plan → Execute → Store → Consolidate

---

## Service Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     API Gateway (Zig)                            │
│               Port 8000 • Rate Limiting • Auth                   │
└───────────────┬─────────────────────────────┬───────────────────┘
                │                             │
    ┌───────────▼──────────┐      ┌──────────▼──────────┐
    │  Meta-Planner (8010) │      │   Executor (8011)    │
    └───────────┬───────────┘      └──────────┬──────────┘
                │                             │
    ┌───────────▼──────────────────────────────▼──────────┐
    │       Memory Manager (RL Agent) - Port 8006          │
    │                 PPO-based Decision Making            │
    └───────────┬──────────────────────────────────────────┘
                │
    ┌───────────▼──────────────────────────────────────────┐
    │               Memory Tier Services                    │
    ├───────────┬───────────┬───────────┬──────────────────┤
    │  Working  │ Episodic  │ Semantic  │     Caching      │
    │  (8003)   │  (8004)   │  (8005)   │     (8007)       │
    └───────────┴───────────┴───────────┴──────────────────┘
                │                │
    ┌───────────▼────────────────▼──────────────────────────┐
    │           Infrastructure Services                       │
    ├────────────┬──────────────┬─────────────┬──────────────┤
    │  Vector    │  Embedding   │  Conso-     │ Distillation │
    │  Store     │  Service     │  lidation   │   (8009)     │
    │  (8001)    │  (8002)      │  (8008)     │              │
    └────────────┴──────────────┴─────────────┴──────────────┘
```

### Service Registry

| Service | Port | Language | Purpose | Tests |
|---------|------|----------|---------|-------|
| **API Gateway** | 8000 | Zig | HTTP routing, rate limiting | 34 |
| **Vector Store** | 8001 | Python | Milvus vector storage | 82 |
| **Embedding** | 8002 | Python | Text embedding generation | 63 |
| **Working Memory** | 8003 | Python | Session state (Redis) | 81 |
| **Episodic Memory** | 8004 | Python | Episode storage | 71 |
| **Semantic Memory** | 8005 | Python | Principle storage | 73 |
| **Memory Manager** | 8006 | Python | RL-powered decisions | 75 |
| **Caching** | 8007 | Python | L1/L2 cache, Lua scripts | 81 |
| **Consolidation** | 8008 | Python | Episode clustering, LLM synthesis | 75 |
| **Distillation** | 8009 | Python | Retrieval ranking | 71 |
| **Meta-Planner** | 8010 | Python | LLM plan generation | 67 |
| **Executor** | 8011 | Python | Tool-based execution | 69 |
| **Monitoring Aggregator** | 8012 | Python | Hierarchical monitoring | 73 |
| **Auth Service** | 8013 | Python | JWT auth, RBAC | 44 |

**Total Tests: 859** (793 unit + 66 existing integration tests)

---

## Service Tiers

Services are organized into functional tiers for easier management and monitoring.

### 1. Storage Tier
**Services:** Vector Store (8001)
**Purpose:** Persistent vector storage
**Dependencies:** Milvus
**Health Check:** `GET http://localhost:8001/health`

```python
# Vector Store Integration Example
import httpx

async with httpx.AsyncClient() as client:
    # Store vectors
    response = await client.post(
        "http://localhost:8001/api/v1/vectors/insert",
        json={
            "collection": "episodes",
            "vectors": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
            "ids": ["ep1", "ep2"],
            "metadata": [{"cat": "coding"}, {"cat": "debug"}]
        }
    )

    # Search similar vectors
    response = await client.post(
        "http://localhost:8001/api/v1/vectors/search",
        json={
            "collection": "episodes",
            "query_vector": [0.15, 0.25, ...],
            "top_k": 5
        }
    )
```

### 2. ML Tier
**Services:** Embedding (8002)
**Purpose:** Generate embeddings from text
**Dependencies:** Transformers models
**Health Check:** `GET http://localhost:8002/health`

```python
# Embedding Service Integration
async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://localhost:8002/api/v1/embed",
        json={
            "texts": ["Hello world", "Machine learning"],
            "model": "sentence-transformers/all-MiniLM-L6-v2"
        }
    )
    embeddings = response.json()["embeddings"]  # List of vectors
```

### 3. Memory Tier
**Services:** Working Memory (8003), Episodic Memory (8004), Semantic Memory (8005)
**Purpose:** Three-tier memory system
**Dependencies:** Redis, Milvus, Embedding Service

#### Working Memory (Session State)
```python
# Store session data
await client.put(
    "http://localhost:8003/api/v1/memory",
    json={
        "session_id": "sess-123",
        "key": "current_plan",
        "value": {"steps": [...], "status": "in_progress"},
        "ttl": 3600
    }
)

# Retrieve session data
response = await client.get(
    "http://localhost:8003/api/v1/memory/sess-123/current_plan"
)
```

#### Episodic Memory (Task Executions)
```python
# Store episode
await client.post(
    "http://localhost:8004/api/v1/episodes",
    json={
        "problem": {"description": "Debug auth error"},
        "plan": {"strategy": "Check logs"},
        "trajectory": {"steps": [...]},
        "outcome": {"success": True, "reward": 0.9}
    }
)

# Search similar episodes
response = await client.post(
    "http://localhost:8004/api/v1/episodes/search",
    json={
        "query": "authentication debugging",
        "top_k": 5,
        "filters": {"category": "debugging", "success": True}
    }
)
```

#### Semantic Memory (Principles)
```python
# Store principle
await client.post(
    "http://localhost:8005/api/v1/principles",
    json={
        "title": "Always check logs first",
        "description": "For debugging, logs provide...",
        "domain": "debugging",
        "source_episodes": ["ep1", "ep2", "ep3"]
    }
)
```

### 4. Infrastructure Tier
**Services:** Caching (8007), Redis, Milvus
**Purpose:** System infrastructure
**Dependencies:** Redis, Milvus

```python
# Caching Service (L1/L2 with hot key detection)
await client.put(
    "http://localhost:8007/api/v1/cache",
    json={
        "key": "frequent_query_result",
        "value": {"data": [...]},
        "ttl": 300,
        "tier": "L1"  # or "L2"
    }
)
```

### 5. Orchestration Tier
**Services:** Memory Manager (8006), Meta-Planner (8010), Executor (8011)
**Purpose:** Coordinate system operations
**Dependencies:** Memory services

#### Memory Manager (RL Agent)
```python
# Request memory operation
await client.post(
    "http://localhost:8006/api/v1/decide",
    json={
        "state": {
            "cache_hit_rate": 0.85,
            "memory_usage": 0.7,
            "query_frequency": 120
        },
        "action_space": ["consolidate", "prefetch", "evict"]
    }
)
# Returns: {"action": "prefetch", "confidence": 0.92}
```

#### Meta-Planner (Plan Generation)
```python
# Generate execution plan
await client.post(
    "http://localhost:8010/api/v1/plan",
    json={
        "problem": {
            "description": "Implement user authentication",
            "category": "feature",
            "context": {...}
        },
        "retrieve_similar": True  # Fetch similar episodes
    }
)
# Returns: {"plan": {"strategy": ..., "subtasks": [...]}}
```

#### Executor (Plan Execution)
```python
# Execute plan
await client.post(
    "http://localhost:8011/api/v1/execute",
    json={
        "plan": {
            "strategy": "Implement OAuth",
            "subtasks": [
                {"action": "install_library", "args": {"lib": "oauth2"}},
                {"action": "create_config", "args": {...}},
                {"action": "implement_routes", "args": {...}}
            ]
        },
        "track_trajectory": True
    }
)
```

### 6. Intelligence Tier
**Services:** Consolidation (8008), Distillation (8009)
**Purpose:** Background intelligence processing
**Dependencies:** Celery, RabbitMQ

#### Consolidation (Episode → Principles)
```python
# Trigger consolidation
await client.post(
    "http://localhost:8008/api/v1/consolidate",
    json={
        "time_range": "last_24h",
        "min_similarity": 0.75,
        "clustering_method": "hdbscan"
    }
)
```

#### Distillation (Retrieval Optimization)
```python
# Train distillation model
await client.post(
    "http://localhost:8009/api/v1/train",
    json={
        "training_data": "recent_episodes",
        "epochs": 10,
        "learning_rate": 0.001
    }
)
```

### 7. Security Tier
**Services:** Auth Service (8013)
**Purpose:** Authentication and authorization
**Dependencies:** Redis (token storage)

```python
# Register user
await client.post(
    "http://localhost:8013/api/v1/auth/register",
    json={
        "username": "john_doe",
        "email": "john@example.com",
        "password": "SecurePass123!",
        "full_name": "John Doe"
    }
)

# Login
response = await client.post(
    "http://localhost:8013/api/v1/auth/login",
    json={
        "username": "john_doe",
        "password": "SecurePass123!"
    }
)
tokens = response.json()["tokens"]  # access_token, refresh_token

# Make authenticated request
headers = {"Authorization": f"Bearer {tokens['access_token']}"}
await client.get("http://localhost:8004/api/v1/episodes", headers=headers)
```

### 8. Monitoring Tier
**Services:** Monitoring Aggregator (8012)
**Purpose:** System-wide monitoring aggregation
**Dependencies:** Prometheus, Loki

```python
# Get system overview
response = await client.get("http://localhost:8012/api/v1/overview")
# Returns hierarchical view of all tiers and services

# Query metrics
await client.post(
    "http://localhost:8012/api/v1/query/metrics",
    json={"query": "rate(http_requests_total[5m])"}
)

# Get actionable events
response = await client.get(
    "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
)
```

---

## Service Dependencies

### Dependency Graph

```
Auth Service (8013) ←─────┐
    │                      │
    │                      │ (Authentication)
    │                      │
    ↓                      │
All Services ──────────────┘

Embedding (8002) ←───── Episodic/Semantic Memory
    ↓
Vector Store (8001) ←─── Episodic/Semantic Memory
    ↓
Milvus (19530)

Working Memory (8003) ←─── All Memory Operations
    ↓
Redis (6379)

Consolidation (8008) ←─── Background Jobs
    ↓
RabbitMQ + Celery

Memory Manager (8006) ←─── Meta-Planner, Executor
    ↓
All Memory Services

Monitoring Aggregator ←─── System Observability
    ↓
Prometheus (9090) + Loki (3100)
```

### Startup Order

For successful deployment, start services in this order:

1. **Infrastructure** (external dependencies):
   ```bash
   docker-compose up -d redis milvus rabbitmq prometheus loki
   ```

2. **Storage Tier**:
   ```bash
   docker-compose up -d vector-store
   ```

3. **ML Tier**:
   ```bash
   docker-compose up -d embedding
   ```

4. **Memory Tier**:
   ```bash
   docker-compose up -d working-memory episodic-memory semantic-memory caching
   ```

5. **Security Tier**:
   ```bash
   docker-compose up -d auth-service
   ```

6. **Orchestration Tier**:
   ```bash
   docker-compose up -d memory-manager meta-planner executor
   ```

7. **Intelligence Tier**:
   ```bash
   docker-compose up -d consolidation distillation
   ```

8. **Monitoring Tier**:
   ```bash
   docker-compose up -d monitoring-aggregator grafana
   ```

9. **Gateway**:
   ```bash
   docker-compose up -d api-gateway
   ```

Or start everything at once (docker-compose handles dependencies):
```bash
docker-compose up -d
```

---

## Communication Patterns

### 1. Synchronous HTTP/REST

Most service-to-service communication uses HTTP/REST:

```python
import httpx

async def call_service(url: str, data: dict) -> dict:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=data)
        response.raise_for_status()
        return response.json()

# Example: Meta-Planner calling Episodic Memory
similar_episodes = await call_service(
    "http://episodic-memory:8004/api/v1/episodes/search",
    {"query": problem_description, "top_k": 5}
)
```

### 2. Asynchronous Tasks (Celery)

Background processing uses Celery with RabbitMQ:

```python
from celery import Celery

celery_app = Celery(
    "consolidation",
    broker="amqp://guest:guest@rabbitmq:5672/",
    backend="redis://redis:6379/1"
)

@celery_app.task
def consolidate_episodes(time_range: str):
    # Fetch episodes
    # Cluster similar ones
    # Generate principles
    # Store in semantic memory
    pass

# Trigger async
consolidate_episodes.delay("last_24h")
```

### 3. Event-Based Communication

Services emit events that are logged and can trigger actions:

```python
from shared.utils.python import EventLogger

event_logger = EventLogger("executor")

# Emit event
event_logger.task_execution_started(
    task_id="task-123",
    plan_id="plan-456"
)

# Events are:
# - Logged to Loki for querying
# - Included in monitoring aggregator's actionable events
# - Can trigger alerts via AlertManager
```

### 4. Service-to-Service Authentication

All inter-service calls use service tokens:

```python
from shared.utils.python import ServiceAuth

service_auth = ServiceAuth(
    auth_service_url="http://auth-service:8013",
    service_name="meta-planner",
    service_secret="SERVICE_SECRET_KEY"
)

# Get auth headers
headers = await service_auth.get_auth_headers()

# Make authenticated call
response = await client.get(
    "http://episodic-memory:8004/api/v1/episodes",
    headers=headers
)
```

---

## Integration Testing

### Test Categories

#### 1. Unit Tests (859 tests)
- Test individual service functionality
- Mock external dependencies
- Fast execution (< 1 second per test)

#### 2. Integration Tests (106+ tests)
- Test service-to-service communication
- Use real dependencies (Redis, Milvus via Docker)
- Validate data flow

#### 3. E2E Tests
- Complete workflows: Problem → Plan → Execute → Store
- All services running
- Real scenarios

### Running Tests

```bash
# Run all unit tests
python tests/run_test_suite.py

# Run specific service tests
pytest services/auth_service/tests/ -v

# Run integration tests
pytest tests/integration/ -v

# Run with coverage
python tests/run_test_suite.py --coverage

# Generate HTML report
python tests/run_test_suite.py --html-report
```

### Test Structure

```python
# tests/integration/test_memory_flow.py

import pytest
import httpx

@pytest.mark.asyncio
async def test_episode_storage_and_retrieval():
    """Test storing episode and retrieving it."""

    # 1. Generate embedding
    async with httpx.AsyncClient() as client:
        embed_response = await client.post(
            "http://localhost:8002/api/v1/embed",
            json={"texts": ["Debug authentication issue"]}
        )
        embedding = embed_response.json()["embeddings"][0]

    # 2. Store episode
    episode_data = {
        "problem": {"description": "Debug authentication issue"},
        "outcome": {"success": True, "reward": 0.9},
        "embedding": embedding
    }

    episode_response = await client.post(
        "http://localhost:8004/api/v1/episodes",
        json=episode_data
    )
    episode_id = episode_response.json()["episode_id"]

    # 3. Retrieve episode
    get_response = await client.get(
        f"http://localhost:8004/api/v1/episodes/{episode_id}"
    )

    assert get_response.status_code == 200
    assert get_response.json()["problem"]["description"] == "Debug authentication issue"
```

---

## Deployment & Orchestration

### Docker Compose Deployment

```yaml
# docker-compose.yml structure
version: '3.8'

services:
  # Infrastructure
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  milvus:
    image: milvusdb/milvus:v2.3.0
    ports: ["19530:19530"]

  # Services
  auth-service:
    build: ./services/auth_service
    ports: ["8013:8013"]
    environment:
      - REDIS_HOST=redis
      - JWT_SECRET=${JWT_SECRET}
    depends_on:
      - redis

  # ... (other services)
```

### Environment Variables

Create `.env` file:

```bash
# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# Milvus
MILVUS_HOST=milvus
MILVUS_PORT=19530

# Authentication
JWT_SECRET=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Monitoring
PROMETHEUS_URL=http://prometheus:9090
LOKI_URL=http://loki:3100

# Services
API_GATEWAY_PORT=8000
VECTOR_STORE_PORT=8001
# ... (other ports)
```

### Health Checks

All services expose `/health` endpoint:

```bash
# Check all services
for port in 8001 8002 8003 8004 8005 8006 8007 8008 8009 8010 8011 8012 8013; do
  echo "Checking port $port:"
  curl -s http://localhost:$port/health | jq .
done
```

---

## Monitoring & Observability

### Metrics (Prometheus)

All services expose `/metrics` endpoint with:

```
# Service health
service_up{service="auth-service"} 1

# HTTP metrics
http_requests_total{service="auth-service",method="POST",endpoint="/api/v1/auth/login",status="200"} 1523
http_request_duration_seconds{service="auth-service"} 0.042

# Service-specific metrics
auth_service_active_users 45
episodic_memory_episodes_total 12847
vector_store_collections{name="episodes"} 1
```

### Logging (Loki)

Structured JSON logs with event tracking:

```json
{
  "timestamp": "2025-11-18T10:30:45.123Z",
  "level": "info",
  "service": "meta-planner",
  "event": "plan_generated",
  "plan_id": "plan-789",
  "problem_category": "feature",
  "subtask_count": 5,
  "confidence": 0.92
}
```

Query logs:
```logql
# All errors in last hour
{service=~".+"} |= "error" | json

# Specific service
{service="auth-service"} |= "login" | json

# Performance issues
{service=~".+"} | json | duration > 1s
```

### Monitoring Aggregator

Hierarchical view of all services:

```bash
# Get system overview
curl http://localhost:8012/api/v1/overview | jq .

# Output:
{
  "timestamp": "2025-11-18T10:30:00Z",
  "tiers": {
    "storage": {
      "services": ["vector-store"],
      "health": "healthy",
      "metrics": {...}
    },
    "ml": {
      "services": ["embedding"],
      "health": "healthy",
      "metrics": {...}
    },
    # ... other tiers
  }
}
```

### Grafana Dashboards

Access Grafana at `http://localhost:3000`:

1. **System Overview**: All services, request rates, errors
2. **Memory Services**: Episode counts, retrieval times
3. **Auth Service**: Login rates, token operations
4. **Infrastructure**: Redis, Milvus, resource usage

---

## Security & Authentication

### Authentication Flow

```
1. User → Auth Service: POST /api/v1/auth/login
2. Auth Service → Redis: Verify credentials
3. Auth Service → User: {access_token, refresh_token}
4. User → Service: GET /api/v1/resource (with Bearer token)
5. Service → Auth Service: Validate token
6. Service → User: Resource data
```

### Protecting Endpoints

```python
from shared.utils.python import AuthMiddleware, require_auth, require_role

# Setup middleware
auth_middleware = AuthMiddleware(auth_service_url="http://localhost:8013")
app.middlewares.append(auth_middleware.middleware)

# Protect endpoint
@require_auth
async def get_episodes(request):
    user_id = request['user_id']  # Available after auth
    # ... fetch user's episodes

# Role-based access
@require_role("admin")
async def delete_all_episodes(request):
    # Only admins can access
    pass
```

### Service-to-Service Auth

Services authenticate using service tokens:

```python
from shared.utils.python import ServiceAuth

service_auth = ServiceAuth(
    auth_service_url="http://auth-service:8013",
    service_name="meta-planner",
    service_secret=os.getenv("META_PLANNER_SERVICE_SECRET")
)

headers = await service_auth.get_auth_headers()
response = await client.get(url, headers=headers)
```

---

## Troubleshooting

### Common Issues

#### 1. Service Won't Start

```bash
# Check dependencies
docker-compose ps

# View logs
docker-compose logs <service-name>

# Common causes:
# - Redis not ready → Wait for redis:6379
# - Milvus not ready → Wait for milvus:19530
# - Port conflict → Change port in docker-compose.yml
```

#### 2. Authentication Failures

```bash
# Check auth service
curl http://localhost:8013/health

# Verify tokens
curl -H "Authorization: Bearer <token>" \
  http://localhost:8013/api/v1/auth/verify

# Check Redis connection
docker-compose exec redis redis-cli PING
```

#### 3. Memory Service Errors

```bash
# Check Milvus
docker-compose logs milvus

# Verify collections
curl http://localhost:8001/api/v1/collections

# Check embedding service
curl http://localhost:8002/health
```

#### 4. Integration Test Failures

```bash
# Ensure all services running
docker-compose ps

# Check service health
./scripts/check_health.sh

# Run tests with verbose output
pytest tests/integration/ -v -s
```

### Debugging Tools

```bash
# Monitor logs in real-time
docker-compose logs -f <service-name>

# Execute commands in container
docker-compose exec <service-name> bash

# Check network connectivity
docker-compose exec <service-name> curl http://other-service:port/health

# View metrics
curl http://localhost:<port>/metrics

# Query Prometheus
curl 'http://localhost:9090/api/v1/query?query=up'

# Query Loki
curl 'http://localhost:3100/loki/api/v1/query?query={service="auth-service"}'
```

---

## Best Practices

### 1. Service Communication

- **Always use service names** in URLs (not `localhost`)
- **Set appropriate timeouts** (default 30s)
- **Implement retry logic** with exponential backoff
- **Use circuit breakers** for fault tolerance

### 2. Error Handling

```python
async def call_service_safely(url: str, data: dict, max_retries: int = 3):
    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=data)
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException:
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(2 ** attempt)  # Exponential backoff
        except httpx.HTTPStatusError as e:
            logger.error(f"Service call failed: {e}")
            raise
```

### 3. Testing

- **Mock external services** in unit tests
- **Use test fixtures** for common data
- **Clean up after tests** (Redis, Milvus)
- **Run integration tests in CI/CD**

### 4. Monitoring

- **Log all service calls** with duration
- **Emit events** for important operations
- **Track error rates** and alert on spikes
- **Monitor resource usage** (CPU, memory)

---

## Quick Reference

### Service URLs

```bash
# API Gateway
http://localhost:8000

# Storage
http://localhost:8001  # Vector Store

# ML
http://localhost:8002  # Embedding

# Memory
http://localhost:8003  # Working
http://localhost:8004  # Episodic
http://localhost:8005  # Semantic

# Orchestration
http://localhost:8006  # Memory Manager
http://localhost:8010  # Meta-Planner
http://localhost:8011  # Executor

# Infrastructure
http://localhost:8007  # Caching

# Intelligence
http://localhost:8008  # Consolidation
http://localhost:8009  # Distillation

# Monitoring
http://localhost:8012  # Monitoring Aggregator
http://localhost:3000  # Grafana
http://localhost:9090  # Prometheus
http://localhost:3100  # Loki

# Security
http://localhost:8013  # Auth Service
```

### Common Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f <service>

# Rebuild service
docker-compose build <service>
docker-compose up -d <service>

# Run tests
python tests/run_test_suite.py

# Check health
curl http://localhost:8001/health | jq .

# View metrics
curl http://localhost:8001/metrics
```

---

## Next Steps

### Phase 9: Kubernetes Deployment

- Create Kubernetes manifests for all services
- Implement Helm charts
- Set up Ingress controllers
- Configure autoscaling (HPA)

### Phase 10+: Advanced Features

- Multi-modal support
- Real-time streaming
- Federated learning
- Enhanced RL training

---

**Document Maintainer:** O-RAG Development Team
**Last Review:** November 18, 2025
**Next Review:** After Phase 9 completion
