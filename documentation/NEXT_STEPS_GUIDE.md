# O-RAG Next Steps Implementation Guide

**Comprehensive guide for implementing monitoring, testing, and security.**

This document provides detailed implementation plans for the next critical enhancements to the Omega-RAG system.

---

## Table of Contents

1. [Prometheus & Grafana Integration](#1-prometheus--grafana-integration)
2. [Enhanced Integration Testing](#2-enhanced-integration-testing)
3. [API Authentication & Security](#3-api-authentication--security)
4. [Implementation Timeline](#4-implementation-timeline)

---

## 1. Prometheus & Grafana Integration

### Overview

Implement comprehensive monitoring and observability using Prometheus for metrics collection and Grafana for visualization.

### Architecture

```
Services → Prometheus Client → Prometheus Server → Grafana Dashboards
                                     ↓
                               AlertManager
```

### 1.1 Prometheus Setup

#### Step 1: Add Prometheus Client to Services

**Install Dependencies** (add to each service's `requirements.txt`):
```txt
prometheus-client==0.19.0
```

**Create Metrics Module** (`shared/utils/python/metrics.py`):

```python
"""
Prometheus metrics utilities for O-RAG services.
"""

from prometheus_client import Counter, Histogram, Gauge, Info
from functools import wraps
import time


# Service info
SERVICE_INFO = Info('service', 'Service information')

# Request metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['method', 'endpoint'],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)
)

# Database metrics
DB_OPERATION_COUNT = Counter(
    'db_operations_total',
    'Total database operations',
    ['operation', 'collection', 'status']
)

DB_OPERATION_LATENCY = Histogram(
    'db_operation_duration_seconds',
    'Database operation latency',
    ['operation', 'collection'],
    buckets=(0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0)
)

# Memory service metrics
EPISODES_STORED = Counter(
    'episodes_stored_total',
    'Total episodes stored'
)

PRINCIPLES_GENERATED = Counter(
    'principles_generated_total',
    'Total principles generated'
)

CACHE_HITS = Counter(
    'cache_hits_total',
    'Total cache hits',
    ['cache_layer']
)

CACHE_MISSES = Counter(
    'cache_misses_total',
    'Total cache misses',
    ['cache_layer']
)

# RL Agent metrics
RL_DECISIONS = Counter(
    'rl_decisions_total',
    'Total RL agent decisions',
    ['action']
)

RL_REWARD = Histogram(
    'rl_reward',
    'RL agent reward distribution',
    buckets=(-1.0, -0.5, 0.0, 0.25, 0.5, 0.75, 0.9, 1.0)
)

# Plan generation metrics
PLANS_GENERATED = Counter(
    'plans_generated_total',
    'Total plans generated'
)

PLAN_CONFIDENCE = Histogram(
    'plan_confidence',
    'Plan confidence distribution',
    buckets=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
)

PLAN_SUBTASKS = Histogram(
    'plan_subtasks_count',
    'Number of subtasks per plan',
    buckets=(1, 2, 3, 5, 7, 10, 15, 20)
)

# Active connections
ACTIVE_CONNECTIONS = Gauge(
    'active_connections',
    'Number of active connections',
    ['service', 'connection_type']
)


def track_request(func):
    """Decorator to track HTTP request metrics."""
    @wraps(func)
    async def wrapper(request, *args, **kwargs):
        method = request.method
        endpoint = request.path

        start_time = time.time()

        try:
            response = await func(request, *args, **kwargs)
            status = response.status

            REQUEST_COUNT.labels(
                method=method,
                endpoint=endpoint,
                status=status
            ).inc()

            return response

        except Exception as e:
            REQUEST_COUNT.labels(
                method=method,
                endpoint=endpoint,
                status=500
            ).inc()
            raise

        finally:
            duration = time.time() - start_time
            REQUEST_LATENCY.labels(
                method=method,
                endpoint=endpoint
            ).observe(duration)

    return wrapper


def track_db_operation(operation: str, collection: str):
    """Decorator to track database operation metrics."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()

            try:
                result = await func(*args, **kwargs)

                DB_OPERATION_COUNT.labels(
                    operation=operation,
                    collection=collection,
                    status='success'
                ).inc()

                return result

            except Exception as e:
                DB_OPERATION_COUNT.labels(
                    operation=operation,
                    collection=collection,
                    status='error'
                ).inc()
                raise

            finally:
                duration = time.time() - start_time
                DB_OPERATION_LATENCY.labels(
                    operation=operation,
                    collection=collection
                ).observe(duration)

        return wrapper
    return decorator
```

#### Step 2: Add Metrics Endpoint to Services

**Update each service's `main.py`**:

```python
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from metrics import SERVICE_INFO, track_request

# In service initialization
SERVICE_INFO.info({
    'name': 'episodic-memory',
    'version': '0.1.0'
})

# Add metrics endpoint
async def metrics_endpoint(request: web.Request) -> web.Response:
    """Prometheus metrics endpoint."""
    return web.Response(
        body=generate_latest(),
        content_type=CONTENT_TYPE_LATEST
    )

# Add to routes
self.app.router.add_get("/metrics", metrics_endpoint)

# Wrap existing endpoints with @track_request decorator
@track_request
async def create_episode(self, request: web.Request) -> web.Response:
    # ... existing code ...
```

#### Step 3: Deploy Prometheus Server

**Create `monitoring/prometheus/prometheus.yml`**:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s
  external_labels:
    cluster: 'orag'
    environment: 'production'

# Scrape configurations
scrape_configs:
  # Prometheus self-monitoring
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  # O-RAG Services
  - job_name: 'embedding-service'
    static_configs:
      - targets: ['embedding-service:8001']
    metrics_path: '/metrics'

  - job_name: 'vector-store-service'
    static_configs:
      - targets: ['vector-store-service:8002']
    metrics_path: '/metrics'

  - job_name: 'working-memory-service'
    static_configs:
      - targets: ['working-memory-service:8003']
    metrics_path: '/metrics'

  - job_name: 'episodic-memory-service'
    static_configs:
      - targets: ['episodic-memory-service:8004']
    metrics_path: '/metrics'

  - job_name: 'semantic-memory-service'
    static_configs:
      - targets: ['semantic-memory-service:8005']
    metrics_path: '/metrics'

  - job_name: 'caching-service'
    static_configs:
      - targets: ['caching-service:8006']
    metrics_path: '/metrics'

  - job_name: 'memory-manager-service'
    static_configs:
      - targets: ['memory-manager-service:8007']
    metrics_path: '/metrics'

  - job_name: 'consolidation-service'
    static_configs:
      - targets: ['consolidation-service:8008']
    metrics_path: '/metrics'

  - job_name: 'distillation-service'
    static_configs:
      - targets: ['distillation-service:8009']
    metrics_path: '/metrics'

  - job_name: 'meta-planner-service'
    static_configs:
      - targets: ['meta-planner-service:8010']
    metrics_path: '/metrics'

  # Infrastructure
  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']
    metrics_path: '/metrics'

# Alerting rules
rule_files:
  - 'alerts/*.yml'

# AlertManager configuration
alerting:
  alertmanagers:
    - static_configs:
        - targets: ['alertmanager:9093']
```

**Create `monitoring/prometheus/alerts/service_alerts.yml`**:

```yaml
groups:
  - name: service_health
    interval: 30s
    rules:
      # Service down alert
      - alert: ServiceDown
        expr: up{job=~".*-service"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Service {{ $labels.job }} is down"
          description: "{{ $labels.job }} has been down for more than 1 minute"

      # High error rate
      - alert: HighErrorRate
        expr: |
          rate(http_requests_total{status=~"5.."}[5m]) /
          rate(http_requests_total[5m]) > 0.05
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High error rate on {{ $labels.job }}"
          description: "Error rate is {{ $value | humanizePercentage }} on {{ $labels.endpoint }}"

      # High latency
      - alert: HighLatency
        expr: |
          histogram_quantile(0.95,
            rate(http_request_duration_seconds_bucket[5m])
          ) > 2.0
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "High latency on {{ $labels.job }}"
          description: "P95 latency is {{ $value }}s on {{ $labels.endpoint }}"

  - name: memory_services
    interval: 1m
    rules:
      # Low cache hit rate
      - alert: LowCacheHitRate
        expr: |
          rate(cache_hits_total[5m]) /
          (rate(cache_hits_total[5m]) + rate(cache_misses_total[5m])) < 0.5
        for: 15m
        labels:
          severity: warning
        annotations:
          summary: "Low cache hit rate"
          description: "Cache hit rate is {{ $value | humanizePercentage }}"

      # RL agent low rewards
      - alert: LowRLReward
        expr: |
          histogram_quantile(0.50, rate(rl_reward_bucket[30m])) < 0.0
        for: 1h
        labels:
          severity: info
        annotations:
          summary: "RL agent performance degraded"
          description: "Median reward is {{ $value }}"

  - name: infrastructure
    interval: 30s
    rules:
      # High connection count
      - alert: HighConnections
        expr: active_connections > 1000
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High connection count on {{ $labels.service }}"
          description: "{{ $value }} active connections"
```

#### Step 4: Add Prometheus to docker-compose.yml

```yaml
  prometheus:
    image: prom/prometheus:v2.48.0
    container_name: orag-prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--storage.tsdb.retention.time=30d'
      - '--web.console.libraries=/usr/share/prometheus/console_libraries'
      - '--web.console.templates=/usr/share/prometheus/consoles'
    volumes:
      - ./monitoring/prometheus:/etc/prometheus
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"
    networks:
      - orag-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "wget", "--quiet", "--tries=1", "--spider", "http://localhost:9090/-/healthy"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  prometheus_data:
```

### 1.2 Grafana Setup

#### Step 1: Create Grafana Configuration

**Create `monitoring/grafana/provisioning/datasources/prometheus.yml`**:

```yaml
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    editable: false
```

#### Step 2: Create Dashboard Definitions

**Create `monitoring/grafana/dashboards/orag-overview.json`** (abbreviated):

```json
{
  "dashboard": {
    "title": "O-RAG System Overview",
    "panels": [
      {
        "title": "Service Health",
        "type": "stat",
        "targets": [
          {
            "expr": "up{job=~\".*-service\"}",
            "legendFormat": "{{ job }}"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                {"value": 0, "color": "red"},
                {"value": 1, "color": "green"}
              ]
            }
          }
        }
      },
      {
        "title": "Request Rate (req/s)",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "{{ job }}"
          }
        ]
      },
      {
        "title": "P95 Latency",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "{{ job }} - {{ endpoint }}"
          }
        ]
      },
      {
        "title": "Error Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total{status=~\"5..\"}[5m])",
            "legendFormat": "{{ job }}"
          }
        ]
      },
      {
        "title": "Episodes Stored",
        "type": "stat",
        "targets": [
          {
            "expr": "episodes_stored_total"
          }
        ]
      },
      {
        "title": "Cache Hit Rate",
        "type": "gauge",
        "targets": [
          {
            "expr": "rate(cache_hits_total[5m]) / (rate(cache_hits_total[5m]) + rate(cache_misses_total[5m]))"
          }
        ]
      }
    ]
  }
}
```

**Create `monitoring/grafana/provisioning/dashboards/dashboard.yml`**:

```yaml
apiVersion: 1

providers:
  - name: 'O-RAG Dashboards'
    orgId: 1
    folder: ''
    type: file
    disableDeletion: false
    updateIntervalSeconds: 10
    options:
      path: /etc/grafana/dashboards
```

#### Step 3: Add Grafana to docker-compose.yml

```yaml
  grafana:
    image: grafana/grafana:10.2.2
    container_name: orag-grafana
    depends_on:
      - prometheus
    environment:
      - GF_SECURITY_ADMIN_USER=admin
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
      - GF_SERVER_ROOT_URL=http://localhost:3000
    volumes:
      - ./monitoring/grafana/provisioning:/etc/grafana/provisioning
      - ./monitoring/grafana/dashboards:/etc/grafana/dashboards
      - grafana_data:/var/lib/grafana
    ports:
      - "3000:3000"
    networks:
      - orag-network
    restart: unless-stopped

volumes:
  grafana_data:
```

### 1.3 Dashboard Recommendations

**Create these dashboards in Grafana:**

1. **System Overview** (already shown above)
   - Service health status grid
   - Request rates
   - Latency percentiles (p50, p95, p99)
   - Error rates
   - Active connections

2. **Memory Services Dashboard**
   - Episodes stored over time
   - Principles generated
   - Memory retrieval latency
   - Cache hit/miss rates by layer (L1/L2)
   - Consolidation statistics

3. **RL Agent Dashboard**
   - Decision counts by action type
   - Reward distribution histogram
   - Cumulative reward over time
   - Training loss (if tracking)
   - Exploration vs exploitation ratio

4. **Plan Generation Dashboard**
   - Plans generated over time
   - Plan confidence distribution
   - Subtasks count distribution
   - Plan generation latency
   - Episodes/principles retrieved per plan

5. **Infrastructure Dashboard**
   - Redis memory usage
   - Milvus collection sizes
   - Database operation latency
   - Network throughput
   - Container resource usage

---

## 2. Enhanced Integration Testing

### 2.1 Current Test Coverage

**Existing tests** (17 total):
- `test_memory_workflow.py` (9 tests)
- `test_caching_integration.py` (8 tests)
- `test_meta_planner.py` (13 tests - just added)

**Total**: 30 integration tests

### 2.2 Recommended Additional Tests

#### Test Suite 1: End-to-End Workflows

**Create `tests/integration/test_e2e_workflows.py`**:

```python
"""
End-to-end workflow tests covering complete user journeys.
"""

@pytest.mark.asyncio
async def test_complete_task_execution_flow():
    """
    Test complete flow: problem → plan → execute → store → consolidate.
    """
    # 1. Submit problem to Meta-Planner
    # 2. Validate plan
    # 3. Execute plan (mock Executor)
    # 4. Store episode in Episodic Memory
    # 5. Trigger consolidation
    # 6. Verify principle created
    # 7. Use principle in next plan

@pytest.mark.asyncio
async def test_learning_improvement_cycle():
    """
    Test that system improves over time with more episodes.
    """
    # 1. Create plan for problem A (low confidence expected)
    # 2. Execute and store 5 successful episodes for similar problems
    # 3. Create new plan for problem A again
    # 4. Verify confidence improved
    # 5. Verify subtasks are more specific

@pytest.mark.asyncio
async def test_retrieval_ranking_pipeline():
    """
    Test full retrieval pipeline with distillation.
    """
    # 1. Store 20 episodes with varying relevance
    # 2. Query for similar episodes
    # 3. Rank with BM25
    # 4. Rank with cosine
    # 5. Rank with hybrid
    # 6. Rerank with cross-encoder
    # 7. Verify quality improves at each stage
```

#### Test Suite 2: Cross-Service Integration

**Create `tests/integration/test_cross_service.py`**:

```python
"""
Tests for interactions between multiple services.
"""

@pytest.mark.asyncio
async def test_memory_manager_coordinates_services():
    """
    Test Memory Manager orchestrates Working/Episodic/Semantic Memory.
    """
    # Verify RL agent correctly decides:
    # - When to consolidate
    # - When to warm cache
    # - When to prefetch

@pytest.mark.asyncio
async def test_consolidation_creates_principles():
    """
    Test Consolidation Service creates principles from episodes.
    """
    # 1. Store 10 similar successful episodes
    # 2. Trigger consolidation
    # 3. Verify principle created in Semantic Memory
    # 4. Verify principle content quality

@pytest.mark.asyncio
async def test_distillation_improves_retrieval():
    """
    Test Distillation Service improves retrieval quality.
    """
    # 1. Store episodes with varying relevance
    # 2. Retrieve without distillation
    # 3. Retrieve with distillation
    # 4. Verify distillation returns better results
```

#### Test Suite 3: Failure Scenarios

**Create `tests/integration/test_failure_handling.py`**:

```python
"""
Tests for failure scenarios and error handling.
"""

@pytest.mark.asyncio
async def test_service_unavailable_graceful_degradation():
    """
    Test system continues functioning when one service is down.
    """
    # 1. Stop Distillation Service
    # 2. Create plan (should still work without ranking)
    # 3. Verify plan created with lower confidence

@pytest.mark.asyncio
async def test_plan_refinement_after_execution_failure():
    """
    Test plan refinement when execution fails.
    """
    # 1. Create plan
    # 2. Simulate execution failure
    # 3. Refine plan with feedback
    # 4. Verify refinement addressed failure

@pytest.mark.asyncio
async def test_circuit_breaker_activation():
    """
    Test circuit breaker pattern activates on repeated failures.
    """
    # 1. Simulate Milvus connection failures
    # 2. Verify circuit breaker opens
    # 3. Verify fallback behavior
    # 4. Wait for recovery
    # 5. Verify circuit breaker closes
```

#### Test Suite 4: Performance Tests

**Create `tests/integration/test_performance.py`**:

```python
"""
Performance and load tests.
"""

@pytest.mark.asyncio
async def test_batch_operations_performance():
    """
    Test batch operations are faster than individual operations.
    """
    # Compare batch insert vs sequential insert

@pytest.mark.asyncio
async def test_cache_improves_latency():
    """
    Test caching improves response times.
    """
    # 1. Measure cold query latency
    # 2. Warm cache
    # 3. Measure hot query latency
    # 4. Verify improvement

@pytest.mark.asyncio
async def test_concurrent_requests():
    """
    Test system handles concurrent requests.
    """
    # Send 100 concurrent requests
    # Verify all complete successfully
```

### 2.3 Test Organization

**Recommended structure**:

```
tests/
├── integration/
│   ├── conftest.py (existing)
│   ├── test_memory_workflow.py (existing - 9 tests)
│   ├── test_caching_integration.py (existing - 8 tests)
│   ├── test_meta_planner.py (new - 13 tests)
│   ├── test_e2e_workflows.py (NEW - 10 tests)
│   ├── test_cross_service.py (NEW - 8 tests)
│   ├── test_failure_handling.py (NEW - 7 tests)
│   └── test_performance.py (NEW - 5 tests)
├── unit/
│   ├── test_vector_ops.py (Zig tests)
│   ├── test_distance.py (Zig tests)
│   └── test_similarity.py (Zig tests)
└── e2e/
    └── test_full_system.py (Future)
```

**Total recommended tests**: 60+ integration tests

---

## 3. API Authentication & Security

### 3.1 Authentication Architecture

**Recommended approach**: JWT (JSON Web Tokens) with API Keys

```
User → API Gateway (JWT validation) → Services (API Key)
```

### 3.2 Implementation Steps

#### Step 1: Add Authentication Service

**Create `services/auth_service/`**:

```python
"""
Authentication Service

Handles user authentication, JWT generation, and API key management.
"""

# auth_service/models.py
from pydantic import BaseModel
from typing import Optional
import secrets
import hashlib
from datetime import datetime, timedelta
import jwt

class User(BaseModel):
    user_id: str
    username: str
    email: str
    password_hash: str
    api_key_hash: Optional[str] = None
    created_at: datetime
    is_active: bool = True

class APIKey(BaseModel):
    key_id: str
    user_id: str
    key_hash: str
    name: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    is_active: bool = True

class JWTToken(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

# auth_service/auth.py
class AuthManager:
    """Manages authentication and authorization."""

    SECRET_KEY = "your-secret-key-here"  # Load from env
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    REFRESH_TOKEN_EXPIRE_DAYS = 7

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt."""
        import bcrypt
        return bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verify password against hash."""
        import bcrypt
        return bcrypt.checkpw(
            password.encode('utf-8'),
            password_hash.encode('utf-8')
        )

    @staticmethod
    def generate_api_key() -> str:
        """Generate secure API key."""
        return f"orag_{secrets.token_urlsafe(32)}"

    @staticmethod
    def hash_api_key(api_key: str) -> str:
        """Hash API key for storage."""
        return hashlib.sha256(api_key.encode()).hexdigest()

    @staticmethod
    def create_access_token(user_id: str, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token."""
        to_encode = {"sub": user_id, "type": "access"}

        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=AuthManager.ACCESS_TOKEN_EXPIRE_MINUTES
            )

        to_encode.update({"exp": expire})

        return jwt.encode(
            to_encode,
            AuthManager.SECRET_KEY,
            algorithm=AuthManager.ALGORITHM
        )

    @staticmethod
    def verify_token(token: str) -> dict:
        """Verify and decode JWT token."""
        try:
            payload = jwt.decode(
                token,
                AuthManager.SECRET_KEY,
                algorithms=[AuthManager.ALGORITHM]
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("Token has expired")
        except jwt.JWTError:
            raise ValueError("Invalid token")

# auth_service/main.py
from aiohttp import web
import structlog

logger = structlog.get_logger()

class AuthService:
    """Authentication HTTP service."""

    def __init__(self):
        self.auth_manager = AuthManager()
        self.app = web.Application()
        self._setup_routes()

    def _setup_routes(self):
        self.app.router.add_post("/auth/register", self.register)
        self.app.router.add_post("/auth/login", self.login)
        self.app.router.add_post("/auth/refresh", self.refresh_token)
        self.app.router.add_post("/auth/api-key", self.create_api_key)
        self.app.router.add_get("/auth/verify", self.verify_token)

    async def register(self, request: web.Request) -> web.Response:
        """Register new user."""
        data = await request.json()

        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        # Validate input
        if not all([username, email, password]):
            return web.json_response(
                {"error": "Missing required fields"},
                status=400
            )

        # Hash password
        password_hash = self.auth_manager.hash_password(password)

        # Create user (store in database)
        user_id = str(uuid.uuid4())
        user = User(
            user_id=user_id,
            username=username,
            email=email,
            password_hash=password_hash,
            created_at=datetime.utcnow()
        )

        # Store user...

        return web.json_response({
            "user_id": user_id,
            "username": username,
            "email": email
        }, status=201)

    async def login(self, request: web.Request) -> web.Response:
        """User login."""
        data = await request.json()

        username = data.get("username")
        password = data.get("password")

        # Fetch user from database
        user = ...  # Lookup user

        # Verify password
        if not self.auth_manager.verify_password(password, user.password_hash):
            return web.json_response(
                {"error": "Invalid credentials"},
                status=401
            )

        # Generate tokens
        access_token = self.auth_manager.create_access_token(user.user_id)
        refresh_token = self.auth_manager.create_access_token(
            user.user_id,
            expires_delta=timedelta(days=7)
        )

        return web.json_response({
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 1800
        })

    async def create_api_key(self, request: web.Request) -> web.Response:
        """Create API key for user."""
        # Verify JWT token first
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return web.json_response(
                {"error": "Missing authorization"},
                status=401
            )

        token = auth_header.split(" ")[1]

        try:
            payload = self.auth_manager.verify_token(token)
            user_id = payload["sub"]
        except ValueError as e:
            return web.json_response(
                {"error": str(e)},
                status=401
            )

        # Generate API key
        api_key = self.auth_manager.generate_api_key()
        api_key_hash = self.auth_manager.hash_api_key(api_key)

        # Store API key (database)
        key_entry = APIKey(
            key_id=str(uuid.uuid4()),
            user_id=user_id,
            key_hash=api_key_hash,
            name=request.json().get("name", "Default"),
            created_at=datetime.utcnow()
        )

        # Store...

        return web.json_response({
            "api_key": api_key,  # Show only once!
            "key_id": key_entry.key_id,
            "created_at": key_entry.created_at.isoformat()
        })
```

#### Step 2: Add Authentication Middleware to API Gateway

**Update `services/api_gateway/src/middleware.zig`**:

```zig
// Add JWT validation middleware
pub fn authMiddleware(
    allocator: std.mem.Allocator,
    auth_service_url: []const u8
) !Middleware {
    return Middleware{
        .handler = struct {
            fn handle(req: *Request, res: *Response, next: NextFn) !void {
                // Get Authorization header
                const auth_header = req.getHeader("Authorization") orelse {
                    res.status = .unauthorized;
                    try res.json(.{ .error = "Missing authorization" });
                    return;
                };

                // Verify Bearer token format
                if (!std.mem.startsWith(u8, auth_header, "Bearer ")) {
                    res.status = .unauthorized;
                    try res.json(.{ .error = "Invalid authorization format" });
                    return;
                }

                const token = auth_header[7..]; // Skip "Bearer "

                // Verify token with Auth Service
                const verified = try verifyToken(allocator, auth_service_url, token);

                if (!verified) {
                    res.status = .unauthorized;
                    try res.json(.{ .error = "Invalid token" });
                    return;
                }

                // Continue to next middleware
                try next(req, res);
            }
        }.handle
    };
}
```

#### Step 3: Add API Key Validation to Services

**Add to each service's middleware**:

```python
# middleware.py
async def api_key_middleware(app, handler):
    """Validate API key for service-to-service communication."""

    async def middleware(request):
        # Public endpoints (no auth required)
        if request.path in ["/health", "/metrics"]:
            return await handler(request)

        # Get API key from header
        api_key = request.headers.get("X-API-Key")

        if not api_key:
            return web.json_response(
                {"error": "Missing API key"},
                status=401
            )

        # Verify API key with Auth Service
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{AUTH_SERVICE_URL}/auth/verify",
                    headers={"X-API-Key": api_key}
                )

                if response.status_code != 200:
                    return web.json_response(
                        {"error": "Invalid API key"},
                        status=401
                    )

            except Exception as e:
                logger.error("auth_verification_failed", error=str(e))
                return web.json_response(
                    {"error": "Authentication service unavailable"},
                    status=503
                )

        # Continue to handler
        return await handler(request)

    return middleware

# Add to app
app.middlewares.append(api_key_middleware)
```

### 3.3 Rate Limiting per User

**Update rate limiter to track by user**:

```python
# Modify existing rate_limiter.py
class RateLimiter:
    def __init__(self, redis_client):
        self.redis = redis_client

    async def check_limit(self, user_id: str, limit: int = 1000, window: int = 3600) -> bool:
        """
        Check if user is within rate limit.

        Args:
            user_id: User identifier from JWT
            limit: Max requests per window
            window: Time window in seconds
        """
        key = f"ratelimit:{user_id}"

        current = await self.redis.incr(key)

        if current == 1:
            await self.redis.expire(key, window)

        return current <= limit
```

### 3.4 Security Best Practices

1. **HTTPS Only** in production
2. **Rotate secrets** regularly
3. **Hash API keys** before storage
4. **Short-lived JWT tokens** (30 min access, 7 day refresh)
5. **Rate limiting** per user
6. **Audit logging** for auth events
7. **API key scopes** (read/write permissions)
8. **IP whitelisting** for sensitive operations

---

## 4. Implementation Timeline

### Week 1-2: Prometheus & Grafana

- **Week 1**:
  - Add metrics module to shared utilities
  - Update all services with `/metrics` endpoint
  - Deploy Prometheus server
  - Create basic alerts

- **Week 2**:
  - Deploy Grafana
  - Create 5 core dashboards
  - Set up AlertManager
  - Test end-to-end monitoring

### Week 3-4: Enhanced Testing

- **Week 3**:
  - Implement E2E workflow tests (10 tests)
  - Implement cross-service tests (8 tests)
  - Implement failure handling tests (7 tests)

- **Week 4**:
  - Implement performance tests (5 tests)
  - Achieve 60+ total integration tests
  - Set up CI/CD test automation
  - Document testing strategy

### Week 5-6: Authentication & Security

- **Week 5**:
  - Implement Auth Service
  - Add JWT validation to API Gateway
  - Add API key validation to services
  - Create user management endpoints

- **Week 6**:
  - Implement rate limiting per user
  - Add audit logging
  - Security testing and hardening
  - Documentation and deployment

---

## 5. Quick Start Commands

### Start Monitoring Stack

```bash
# Add to docker-compose.yml
docker-compose up prometheus grafana alertmanager

# Access Grafana
open http://localhost:3000
# Login: admin/admin

# Access Prometheus
open http://localhost:9090
```

### Run Integration Tests

```bash
# Run all integration tests
pytest tests/integration/ -v

# Run specific test suite
pytest tests/integration/test_e2e_workflows.py -v

# Run with coverage
pytest tests/integration/ --cov=services --cov-report=html
```

### Enable Authentication

```bash
# Start Auth Service
cd services/auth_service
python main.py

# Register user
curl -X POST http://localhost:8011/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "email": "test@example.com", "password": "secret"}'

# Login
curl -X POST http://localhost:8011/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "password": "secret"}'

# Use token
curl -H "Authorization: Bearer <token>" \
  http://localhost:8010/plan \
  -d '{"problem": "test"}'
```

---

**Document Version**: 1.0.0
**Created**: 2025-11-15
**Status**: Implementation Ready
