"""
Structured logging configuration using structlog for all O-RAG services.

This module provides centralized logging setup with JSON formatting,
contextual processors, and integration with Prometheus/Grafana/Loki.
"""

import structlog
import logging
import sys
from typing import Optional, Dict, Any
from datetime import datetime
import json


def configure_logging(
    service_name: str,
    log_level: str = "INFO",
    json_logs: bool = True,
    **extra_context: Any
) -> None:
    """
    Configure structured logging for a service.

    Args:
        service_name: Name of the service
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        json_logs: Whether to output JSON format (True) or console format (False)
        **extra_context: Additional context to include in all log messages
    """
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level.upper()),
    )

    # Shared processors for all configurations
    shared_processors = [
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]

    # Add service context processor
    def add_service_context(logger, method_name, event_dict):
        event_dict["service"] = service_name
        event_dict.update(extra_context)
        return event_dict

    shared_processors.insert(0, add_service_context)

    if json_logs:
        # JSON output for production (Loki/Grafana)
        processors = shared_processors + [
            structlog.processors.JSONRenderer(serializer=json.dumps)
        ]
    else:
        # Console output for development
        processors = shared_processors + [
            structlog.dev.ConsoleRenderer()
        ]

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: Optional[str] = None) -> structlog.BoundLogger:
    """
    Get a configured structlog logger.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Configured logger instance
    """
    return structlog.get_logger(name)


# ============================================================================
# Event-Based Logging Helpers
# ============================================================================

class EventLogger:
    """
    Event-based logger that can trigger operational changes.

    This class provides structured event logging with severity levels,
    event types, and contextual data that can be consumed by monitoring
    systems to trigger automated responses.
    """

    def __init__(self, service_name: str):
        self.service_name = service_name
        self.logger = get_logger(service_name)

    def log_event(
        self,
        event_type: str,
        message: str,
        severity: str = "info",
        actionable: bool = False,
        **context: Any
    ):
        """
        Log a structured event.

        Args:
            event_type: Type of event (e.g., "service_start", "memory_full", "error_rate_high")
            message: Human-readable message
            severity: Severity level (debug, info, warning, error, critical)
            actionable: Whether this event should trigger automated actions
            **context: Additional contextual data
        """
        log_data = {
            "event_type": event_type,
            "severity": severity,
            "actionable": actionable,
            "timestamp": datetime.utcnow().isoformat(),
            **context
        }

        # Route to appropriate log level
        log_method = getattr(self.logger, severity.lower(), self.logger.info)
        log_method(message, **log_data)

    def service_started(self, version: str, **context):
        """Log service startup event."""
        self.log_event(
            event_type="service_started",
            message=f"Service {self.service_name} started",
            severity="info",
            version=version,
            **context
        )

    def service_stopped(self, reason: str = "shutdown", **context):
        """Log service shutdown event."""
        self.log_event(
            event_type="service_stopped",
            message=f"Service {self.service_name} stopped",
            severity="info",
            reason=reason,
            **context
        )

    def health_check_failed(self, dependency: str, error: str, **context):
        """Log health check failure (actionable)."""
        self.log_event(
            event_type="health_check_failed",
            message=f"Health check failed for {dependency}",
            severity="error",
            actionable=True,
            dependency=dependency,
            error=error,
            **context
        )

    def high_error_rate(self, error_rate: float, threshold: float, **context):
        """Log high error rate (actionable)."""
        self.log_event(
            event_type="high_error_rate",
            message=f"Error rate {error_rate:.2%} exceeded threshold {threshold:.2%}",
            severity="warning",
            actionable=True,
            error_rate=error_rate,
            threshold=threshold,
            **context
        )

    def high_latency(self, operation: str, latency: float, threshold: float, **context):
        """Log high latency (actionable)."""
        self.log_event(
            event_type="high_latency",
            message=f"Operation {operation} latency {latency:.2f}s exceeded threshold {threshold:.2f}s",
            severity="warning",
            actionable=True,
            operation=operation,
            latency=latency,
            threshold=threshold,
            **context
        )

    def memory_pressure(self, memory_type: str, usage_percent: float, **context):
        """Log memory pressure (actionable)."""
        self.log_event(
            event_type="memory_pressure",
            message=f"{memory_type} memory usage at {usage_percent:.1f}%",
            severity="warning",
            actionable=True,
            memory_type=memory_type,
            usage_percent=usage_percent,
            **context
        )

    def cache_miss_rate_high(self, cache_layer: str, miss_rate: float, threshold: float, **context):
        """Log high cache miss rate (actionable)."""
        self.log_event(
            event_type="cache_miss_rate_high",
            message=f"Cache {cache_layer} miss rate {miss_rate:.2%} exceeded threshold {threshold:.2%}",
            severity="warning",
            actionable=True,
            cache_layer=cache_layer,
            miss_rate=miss_rate,
            threshold=threshold,
            **context
        )

    def db_connection_pool_exhausted(self, pool_name: str, **context):
        """Log database connection pool exhaustion (actionable)."""
        self.log_event(
            event_type="db_connection_pool_exhausted",
            message=f"Database connection pool {pool_name} exhausted",
            severity="error",
            actionable=True,
            pool_name=pool_name,
            **context
        )

    def rl_reward_low(self, action_type: str, avg_reward: float, threshold: float, **context):
        """Log low RL rewards (actionable)."""
        self.log_event(
            event_type="rl_reward_low",
            message=f"RL action {action_type} average reward {avg_reward:.2f} below threshold {threshold:.2f}",
            severity="warning",
            actionable=True,
            action_type=action_type,
            avg_reward=avg_reward,
            threshold=threshold,
            **context
        )

    def consolidation_backlog(self, backlog_size: int, threshold: int, **context):
        """Log consolidation backlog (actionable)."""
        self.log_event(
            event_type="consolidation_backlog",
            message=f"Consolidation backlog {backlog_size} exceeded threshold {threshold}",
            severity="warning",
            actionable=True,
            backlog_size=backlog_size,
            threshold=threshold,
            **context
        )

    def llm_rate_limit(self, provider: str, retry_after: Optional[int] = None, **context):
        """Log LLM rate limiting (actionable)."""
        self.log_event(
            event_type="llm_rate_limit",
            message=f"LLM provider {provider} rate limit reached",
            severity="warning",
            actionable=True,
            provider=provider,
            retry_after=retry_after,
            **context
        )

    def vector_search_slow(self, collection: str, duration: float, threshold: float, **context):
        """Log slow vector search (actionable)."""
        self.log_event(
            event_type="vector_search_slow",
            message=f"Vector search on {collection} took {duration:.2f}s (threshold: {threshold:.2f}s)",
            severity="warning",
            actionable=True,
            collection=collection,
            duration=duration,
            threshold=threshold,
            **context
        )

    def plan_execution_failed(self, plan_id: str, error: str, **context):
        """Log plan execution failure."""
        self.log_event(
            event_type="plan_execution_failed",
            message=f"Plan execution failed: {plan_id}",
            severity="error",
            plan_id=plan_id,
            error=error,
            **context
        )

    def episode_storage_failed(self, episode_id: str, error: str, **context):
        """Log episode storage failure."""
        self.log_event(
            event_type="episode_storage_failed",
            message=f"Failed to store episode: {episode_id}",
            severity="error",
            episode_id=episode_id,
            error=error,
            **context
        )


# ============================================================================
# Context Managers for Request Tracing
# ============================================================================

class LogContext:
    """
    Context manager for adding temporary context to logs.

    Usage:
        with LogContext(request_id="123", user_id="456"):
            logger.info("processing_request")
    """

    def __init__(self, **context):
        self.context = context
        self.token = None

    def __enter__(self):
        self.token = structlog.contextvars.bind_contextvars(**self.context)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.token:
            structlog.contextvars.unbind_contextvars(*self.context.keys())


def log_request_context(request_id: str, **context):
    """
    Context manager for logging with request context.

    Args:
        request_id: Request ID
        **context: Additional context

    Usage:
        with log_request_context(request_id="123"):
            logger.info("processing")
    """
    return LogContext(request_id=request_id, **context)


# ============================================================================
# Integration with Prometheus Metrics
# ============================================================================

def log_with_metrics(logger_method, metric_counter=None, **metric_labels):
    """
    Decorator to log and increment Prometheus metrics simultaneously.

    Args:
        logger_method: Logger method to call (e.g., logger.info)
        metric_counter: Prometheus Counter to increment
        **metric_labels: Labels for the metric

    Usage:
        @log_with_metrics(logger.error, ERROR_COUNTER, service="vector-store", error_type="connection")
        def handle_error():
            pass
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Execute function
            result = func(*args, **kwargs)

            # Increment metric if provided
            if metric_counter:
                metric_counter.labels(**metric_labels).inc()

            return result
        return wrapper
    return decorator
