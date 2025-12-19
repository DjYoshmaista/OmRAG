"""
Shared Python utilities for O-RAG services.

Exports:
- ConnectionPoolManager, RedisConnectionPool, MilvusConnectionPool (from connection_pool)
- Prometheus metrics and decorators (from metrics)
- Structured logging configuration (from logging_config)
"""
import os

# Prefer pure-Python protobuf to avoid upb import crashes during tests
os.environ.setdefault("PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION", "python")

from .connection_pool import (
    ConnectionPoolManager,
    RedisConnectionPool,
    MilvusConnectionPool,
    ConnectionStatus,
    PoolConfig,
    PoolMetrics,
    CircuitBreaker,
)
from .circuit_breaker import AsyncCircuitBreaker, CircuitOpenError

from .metrics import (
    # HTTP Metrics
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUEST_SIZE_BYTES,
    HTTP_RESPONSE_SIZE_BYTES,
    HTTP_REQUESTS_IN_PROGRESS,

    # Database Metrics
    DB_OPERATIONS_TOTAL,
    DB_OPERATION_DURATION_SECONDS,
    DB_CONNECTIONS_ACTIVE,
    DB_CONNECTIONS_IDLE,
    CACHE_OPERATIONS_TOTAL,
    CACHE_HIT_RATIO,

    # Memory System Metrics
    MEMORY_OPERATIONS_TOTAL,
    MEMORY_OPERATION_DURATION_SECONDS,
    EPISODES_STORED_TOTAL,
    PRINCIPLES_GENERATED_TOTAL,
    MEMORY_RETRIEVAL_RESULTS,

    # AI/ML Metrics
    EMBEDDINGS_GENERATED_TOTAL,
    EMBEDDING_GENERATION_DURATION_SECONDS,
    LLM_REQUESTS_TOTAL,
    LLM_REQUEST_DURATION_SECONDS,
    LLM_TOKENS_USED,
    RL_ACTIONS_TOTAL,
    RL_REWARDS,

    # Plan Execution Metrics
    PLANS_CREATED_TOTAL,
    PLANS_EXECUTED_TOTAL,
    PLAN_EXECUTION_DURATION_SECONDS,
    PLAN_SUBTASKS_EXECUTED,
    TOOL_EXECUTIONS_TOTAL,
    TOOL_EXECUTION_DURATION_SECONDS,

    # Consolidation Metrics
    CONSOLIDATION_JOBS_TOTAL,
    CONSOLIDATION_DURATION_SECONDS,
    EPISODES_CLUSTERED,

    # System Metrics
    SERVICE_INFO,
    SERVICE_UP,
    ERROR_TOTAL,

    # Decorators and helpers
    track_http_request,
    track_db_operation,
    track_llm_request,
    set_service_info,
    set_service_health,
    track_error,
    get_metrics,
    get_metrics_content_type,
)

from .logging_config import (
    configure_logging,
    get_logger,
    EventLogger,
    LogContext,
    log_request_context,
    log_with_metrics,
)

from .fastapi_integration import (
    MetricsMiddleware,
    StructlogMiddleware,
    setup_monitoring,
    add_health_endpoint,
)

from .auth_middleware import (
    AuthMiddleware,
    public,
    require_auth,
    require_role,
    get_current_user,
    has_role,
    ServiceAuth,
)

from .api_key_middleware import (
    APIKeyAuth,
    require_api_key,
    require_api_key_or_jwt,
    require_scope,
)

from .rate_limit_middleware import (
    RateLimitMiddleware,
    require_rate_limit,
)

__all__ = [
    # Connection Pool
    "ConnectionPoolManager",
    "RedisConnectionPool",
    "MilvusConnectionPool",
    "ConnectionStatus",
    "PoolConfig",
    "PoolMetrics",
    "CircuitBreaker",
    "AsyncCircuitBreaker",
    "CircuitOpenError",

    # HTTP Metrics
    "HTTP_REQUESTS_TOTAL",
    "HTTP_REQUEST_DURATION_SECONDS",
    "HTTP_REQUEST_SIZE_BYTES",
    "HTTP_RESPONSE_SIZE_BYTES",
    "HTTP_REQUESTS_IN_PROGRESS",

    # Database Metrics
    "DB_OPERATIONS_TOTAL",
    "DB_OPERATION_DURATION_SECONDS",
    "DB_CONNECTIONS_ACTIVE",
    "DB_CONNECTIONS_IDLE",
    "CACHE_OPERATIONS_TOTAL",
    "CACHE_HIT_RATIO",

    # Memory System Metrics
    "MEMORY_OPERATIONS_TOTAL",
    "MEMORY_OPERATION_DURATION_SECONDS",
    "EPISODES_STORED_TOTAL",
    "PRINCIPLES_GENERATED_TOTAL",
    "MEMORY_RETRIEVAL_RESULTS",

    # AI/ML Metrics
    "EMBEDDINGS_GENERATED_TOTAL",
    "EMBEDDING_GENERATION_DURATION_SECONDS",
    "LLM_REQUESTS_TOTAL",
    "LLM_REQUEST_DURATION_SECONDS",
    "LLM_TOKENS_USED",
    "RL_ACTIONS_TOTAL",
    "RL_REWARDS",

    # Plan Execution Metrics
    "PLANS_CREATED_TOTAL",
    "PLANS_EXECUTED_TOTAL",
    "PLAN_EXECUTION_DURATION_SECONDS",
    "PLAN_SUBTASKS_EXECUTED",
    "TOOL_EXECUTIONS_TOTAL",
    "TOOL_EXECUTION_DURATION_SECONDS",

    # Consolidation Metrics
    "CONSOLIDATION_JOBS_TOTAL",
    "CONSOLIDATION_DURATION_SECONDS",
    "EPISODES_CLUSTERED",

    # System Metrics
    "SERVICE_INFO",
    "SERVICE_UP",
    "ERROR_TOTAL",

    # Decorators and helpers
    "track_http_request",
    "track_db_operation",
    "track_llm_request",
    "set_service_info",
    "set_service_health",
    "track_error",
    "get_metrics",
    "get_metrics_content_type",

    # Logging
    "configure_logging",
    "get_logger",
    "EventLogger",
    "LogContext",
    "log_request_context",
    "log_with_metrics",

    # FastAPI Integration
    "MetricsMiddleware",
    "StructlogMiddleware",
    "setup_monitoring",
    "add_health_endpoint",

    # Authentication
    "AuthMiddleware",
    "public",
    "require_auth",
    "require_role",
    "get_current_user",
    "has_role",
    "ServiceAuth",

    # API Keys
    "APIKeyAuth",
    "require_api_key",
    "require_api_key_or_jwt",
    "require_scope",

    # Rate Limiting
    "RateLimitMiddleware",
    "require_rate_limit",
]
