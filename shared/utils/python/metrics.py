"""
Shared Prometheus metrics infrastructure for all O-RAG services.

This module provides a centralized metrics collection system with standardized
metric definitions and helper functions for tracking service performance,
resource usage, and business logic metrics.
"""

from prometheus_client import Counter, Histogram, Gauge, Summary, Info
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from typing import Dict, Any, Optional, Callable
from functools import wraps
import time
import structlog

logger = structlog.get_logger(__name__)


# ============================================================================
# HTTP Metrics
# ============================================================================

HTTP_REQUESTS_TOTAL = Counter(
    'http_requests_total',
    'Total HTTP requests by method, endpoint, and status',
    ['service', 'method', 'endpoint', 'status']
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency in seconds',
    ['service', 'method', 'endpoint'],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1.0, 2.5, 5.0, 7.5, 10.0)
)

HTTP_REQUEST_SIZE_BYTES = Summary(
    'http_request_size_bytes',
    'HTTP request size in bytes',
    ['service', 'method', 'endpoint']
)

HTTP_RESPONSE_SIZE_BYTES = Summary(
    'http_response_size_bytes',
    'HTTP response size in bytes',
    ['service', 'method', 'endpoint']
)

HTTP_REQUESTS_IN_PROGRESS = Gauge(
    'http_requests_in_progress',
    'Current number of HTTP requests being processed',
    ['service', 'method', 'endpoint']
)


# ============================================================================
# Database/Storage Metrics
# ============================================================================

DB_OPERATIONS_TOTAL = Counter(
    'db_operations_total',
    'Total database operations',
    ['service', 'operation', 'collection', 'status']
)

DB_OPERATION_DURATION_SECONDS = Histogram(
    'db_operation_duration_seconds',
    'Database operation latency in seconds',
    ['service', 'operation', 'collection'],
    buckets=(0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0)
)

DB_CONNECTIONS_ACTIVE = Gauge(
    'db_connections_active',
    'Current active database connections',
    ['service', 'pool_name']
)

DB_CONNECTIONS_IDLE = Gauge(
    'db_connections_idle',
    'Current idle database connections',
    ['service', 'pool_name']
)

CACHE_OPERATIONS_TOTAL = Counter(
    'cache_operations_total',
    'Total cache operations',
    ['service', 'operation', 'result']
)

CACHE_HIT_RATIO = Gauge(
    'cache_hit_ratio',
    'Cache hit ratio (0.0 to 1.0)',
    ['service', 'cache_layer']
)


# ============================================================================
# Memory System Metrics
# ============================================================================

MEMORY_OPERATIONS_TOTAL = Counter(
    'memory_operations_total',
    'Total memory operations',
    ['service', 'memory_type', 'operation', 'status']
)

MEMORY_OPERATION_DURATION_SECONDS = Histogram(
    'memory_operation_duration_seconds',
    'Memory operation latency in seconds',
    ['service', 'memory_type', 'operation'],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)
)

EPISODES_STORED_TOTAL = Counter(
    'episodes_stored_total',
    'Total episodes stored in episodic memory',
    ['service', 'category']
)

PRINCIPLES_GENERATED_TOTAL = Counter(
    'principles_generated_total',
    'Total principles generated',
    ['service', 'domain']
)

MEMORY_RETRIEVAL_RESULTS = Histogram(
    'memory_retrieval_results',
    'Number of results returned from memory retrieval',
    ['service', 'memory_type'],
    buckets=(0, 1, 5, 10, 20, 50, 100, 200)
)


# ============================================================================
# AI/ML Metrics
# ============================================================================

EMBEDDINGS_GENERATED_TOTAL = Counter(
    'embeddings_generated_total',
    'Total embeddings generated',
    ['service', 'model']
)

EMBEDDING_GENERATION_DURATION_SECONDS = Histogram(
    'embedding_generation_duration_seconds',
    'Embedding generation latency in seconds',
    ['service', 'model'],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0)
)

LLM_REQUESTS_TOTAL = Counter(
    'llm_requests_total',
    'Total LLM API requests',
    ['service', 'provider', 'model', 'status']
)

LLM_REQUEST_DURATION_SECONDS = Histogram(
    'llm_request_duration_seconds',
    'LLM request latency in seconds',
    ['service', 'provider', 'model'],
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 30.0, 60.0)
)

LLM_TOKENS_USED = Counter(
    'llm_tokens_used_total',
    'Total tokens used in LLM requests',
    ['service', 'provider', 'model', 'token_type']
)

RL_ACTIONS_TOTAL = Counter(
    'rl_actions_total',
    'Total RL actions taken',
    ['service', 'action_type']
)

RL_REWARDS = Histogram(
    'rl_rewards',
    'RL rewards distribution',
    ['service', 'action_type'],
    buckets=(-1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 0.9, 1.0)
)


# ============================================================================
# Plan Execution Metrics
# ============================================================================

PLANS_CREATED_TOTAL = Counter(
    'plans_created_total',
    'Total plans created',
    ['service', 'domain']
)

PLANS_EXECUTED_TOTAL = Counter(
    'plans_executed_total',
    'Total plans executed',
    ['service', 'status']
)

PLAN_EXECUTION_DURATION_SECONDS = Histogram(
    'plan_execution_duration_seconds',
    'Plan execution duration in seconds',
    ['service', 'domain'],
    buckets=(1.0, 5.0, 10.0, 30.0, 60.0, 120.0, 300.0, 600.0)
)

PLAN_SUBTASKS_EXECUTED = Histogram(
    'plan_subtasks_executed',
    'Number of subtasks in executed plans',
    ['service'],
    buckets=(1, 2, 5, 10, 20, 50)
)

TOOL_EXECUTIONS_TOTAL = Counter(
    'tool_executions_total',
    'Total tool executions',
    ['service', 'tool_name', 'status']
)

TOOL_EXECUTION_DURATION_SECONDS = Histogram(
    'tool_execution_duration_seconds',
    'Tool execution duration in seconds',
    ['service', 'tool_name'],
    buckets=(0.01, 0.1, 0.5, 1.0, 5.0, 10.0, 30.0)
)


# ============================================================================
# Consolidation Metrics
# ============================================================================

CONSOLIDATION_JOBS_TOTAL = Counter(
    'consolidation_jobs_total',
    'Total consolidation jobs',
    ['service', 'job_type', 'status']
)

CONSOLIDATION_DURATION_SECONDS = Histogram(
    'consolidation_duration_seconds',
    'Consolidation job duration in seconds',
    ['service', 'job_type'],
    buckets=(10.0, 30.0, 60.0, 120.0, 300.0, 600.0, 1800.0)
)

EPISODES_CLUSTERED = Histogram(
    'episodes_clustered',
    'Number of episodes in consolidation clusters',
    ['service'],
    buckets=(1, 5, 10, 20, 50, 100, 200)
)


# ============================================================================
# System Metrics
# ============================================================================

SERVICE_INFO = Info(
    'service_info',
    'Service information'
)

SERVICE_UP = Gauge(
    'service_up',
    'Service health status (1 = healthy, 0 = unhealthy)',
    ['service']
)

ERROR_TOTAL = Counter(
    'errors_total',
    'Total errors by service and type',
    ['service', 'error_type', 'severity']
)


# ============================================================================
# Decorator Functions
# ============================================================================

def track_http_request(service_name: str):
    """
    Decorator to track HTTP request metrics.

    Args:
        service_name: Name of the service

    Usage:
        @track_http_request("vector-store")
        async def my_endpoint(request):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(request, *args, **kwargs):
            method = request.method
            endpoint = request.url.path

            # Track in-progress requests
            HTTP_REQUESTS_IN_PROGRESS.labels(
                service=service_name,
                method=method,
                endpoint=endpoint
            ).inc()

            start_time = time.time()
            status = "500"

            try:
                # Execute request
                response = await func(request, *args, **kwargs)
                status = str(response.status_code) if hasattr(response, 'status_code') else "200"
                return response

            except Exception as e:
                logger.error(
                    "http_request_failed",
                    service=service_name,
                    method=method,
                    endpoint=endpoint,
                    error=str(e)
                )
                raise

            finally:
                # Track duration
                duration = time.time() - start_time
                HTTP_REQUEST_DURATION_SECONDS.labels(
                    service=service_name,
                    method=method,
                    endpoint=endpoint
                ).observe(duration)

                # Track total requests
                HTTP_REQUESTS_TOTAL.labels(
                    service=service_name,
                    method=method,
                    endpoint=endpoint,
                    status=status
                ).inc()

                # Update in-progress gauge
                HTTP_REQUESTS_IN_PROGRESS.labels(
                    service=service_name,
                    method=method,
                    endpoint=endpoint
                ).dec()

                logger.info(
                    "http_request_completed",
                    service=service_name,
                    method=method,
                    endpoint=endpoint,
                    status=status,
                    duration=duration
                )

        return wrapper
    return decorator


def track_db_operation(service_name: str, operation: str, collection: str):
    """
    Decorator to track database operation metrics.

    Args:
        service_name: Name of the service
        operation: Type of operation (insert, update, delete, search, etc.)
        collection: Collection/table name

    Usage:
        @track_db_operation("episodic-memory", "insert", "episodes")
        async def store_episode(episode):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            status = "failure"

            try:
                result = await func(*args, **kwargs)
                status = "success"
                return result

            except Exception as e:
                logger.error(
                    "db_operation_failed",
                    service=service_name,
                    operation=operation,
                    collection=collection,
                    error=str(e)
                )
                raise

            finally:
                duration = time.time() - start_time

                DB_OPERATION_DURATION_SECONDS.labels(
                    service=service_name,
                    operation=operation,
                    collection=collection
                ).observe(duration)

                DB_OPERATIONS_TOTAL.labels(
                    service=service_name,
                    operation=operation,
                    collection=collection,
                    status=status
                ).inc()

                logger.info(
                    "db_operation_completed",
                    service=service_name,
                    operation=operation,
                    collection=collection,
                    status=status,
                    duration=duration
                )

        return wrapper
    return decorator


def track_llm_request(service_name: str, provider: str, model: str):
    """
    Decorator to track LLM API request metrics.

    Args:
        service_name: Name of the service
        provider: LLM provider (openai, anthropic, etc.)
        model: Model name

    Usage:
        @track_llm_request("meta-planner", "openai", "gpt-4")
        async def generate_plan(prompt):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            status = "failure"

            try:
                result = await func(*args, **kwargs)
                status = "success"

                # Track token usage if available
                if isinstance(result, dict) and "usage" in result:
                    usage = result["usage"]
                    if "prompt_tokens" in usage:
                        LLM_TOKENS_USED.labels(
                            service=service_name,
                            provider=provider,
                            model=model,
                            token_type="prompt"
                        ).inc(usage["prompt_tokens"])

                    if "completion_tokens" in usage:
                        LLM_TOKENS_USED.labels(
                            service=service_name,
                            provider=provider,
                            model=model,
                            token_type="completion"
                        ).inc(usage["completion_tokens"])

                return result

            except Exception as e:
                logger.error(
                    "llm_request_failed",
                    service=service_name,
                    provider=provider,
                    model=model,
                    error=str(e)
                )
                raise

            finally:
                duration = time.time() - start_time

                LLM_REQUEST_DURATION_SECONDS.labels(
                    service=service_name,
                    provider=provider,
                    model=model
                ).observe(duration)

                LLM_REQUESTS_TOTAL.labels(
                    service=service_name,
                    provider=provider,
                    model=model,
                    status=status
                ).inc()

                logger.info(
                    "llm_request_completed",
                    service=service_name,
                    provider=provider,
                    model=model,
                    status=status,
                    duration=duration
                )

        return wrapper
    return decorator


# ============================================================================
# Helper Functions
# ============================================================================

def set_service_info(service_name: str, version: str, **kwargs):
    """
    Set service information metrics.

    Args:
        service_name: Name of the service
        version: Service version
        **kwargs: Additional info fields
    """
    info = {
        "service": service_name,
        "version": version,
        **kwargs
    }
    SERVICE_INFO.info(info)

    logger.info(
        "service_info_set",
        **info
    )


def set_service_health(service_name: str, is_healthy: bool):
    """
    Update service health status.

    Args:
        service_name: Name of the service
        is_healthy: Health status
    """
    SERVICE_UP.labels(service=service_name).set(1 if is_healthy else 0)

    logger.info(
        "service_health_updated",
        service=service_name,
        is_healthy=is_healthy
    )


def track_error(service_name: str, error_type: str, severity: str = "error"):
    """
    Track an error occurrence.

    Args:
        service_name: Name of the service
        error_type: Type/category of error
        severity: Severity level (info, warning, error, critical)
    """
    ERROR_TOTAL.labels(
        service=service_name,
        error_type=error_type,
        severity=severity
    ).inc()

    logger.error(
        "error_tracked",
        service=service_name,
        error_type=error_type,
        severity=severity
    )


def get_metrics() -> bytes:
    """
    Get Prometheus metrics in exposition format.

    Returns:
        Metrics in Prometheus text format
    """
    return generate_latest()


def get_metrics_content_type() -> str:
    """
    Get content type for Prometheus metrics (without charset for aiohttp compatibility).

    Returns:
        Content-Type header value without charset
    """
    # Remove charset from content type for aiohttp 3.x+ compatibility
    content_type = CONTENT_TYPE_LATEST
    if '; charset=' in content_type:
        content_type = content_type.split('; charset=')[0]
    return content_type
