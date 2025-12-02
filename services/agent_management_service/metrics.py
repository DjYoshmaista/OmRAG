"""
Prometheus metrics for Agent Management Service.

✓ FUNCTIONAL - Comprehensive metrics for agent lifecycle monitoring
"""
from prometheus_client import Counter, Histogram, Gauge, Info
from typing import Dict, Any


# Service Info
service_info = Info(
    "agent_management_service",
    "Agent Management Service information"
)

# Agent Metrics
agents_total = Counter(
    "agents_total",
    "Total number of agents created",
    ["user_id", "agent_type", "priority"]
)

agents_active = Gauge(
    "agents_active",
    "Number of currently active agents",
    ["agent_type", "status"]
)

agent_status_changes = Counter(
    "agent_status_changes_total",
    "Total agent status changes",
    ["agent_type", "from_status", "to_status"]
)

# Execution Metrics
agent_executions_total = Counter(
    "agent_executions_total",
    "Total agent executions",
    ["agent_id", "agent_type", "status"]
)

agent_execution_duration = Histogram(
    "agent_execution_duration_seconds",
    "Agent execution duration in seconds",
    ["agent_type", "status"],
    buckets=(1, 5, 10, 30, 60, 120, 300, 600, 1800, 3600)
)

agent_execution_iterations = Histogram(
    "agent_execution_iterations",
    "Number of iterations per execution",
    ["agent_type"],
    buckets=(1, 2, 3, 5, 10, 20, 50, 100)
)

agent_execution_tokens = Histogram(
    "agent_execution_tokens_used",
    "Tokens used per execution",
    ["agent_type"],
    buckets=(100, 500, 1000, 2000, 5000, 10000, 20000, 50000)
)

# Agent Lifecycle Metrics
agent_creation_duration = Histogram(
    "agent_creation_duration_seconds",
    "Time to create and initialize an agent",
    ["agent_type"],
    buckets=(0.1, 0.5, 1, 2, 5, 10)
)

agent_lifetime_duration = Histogram(
    "agent_lifetime_duration_seconds",
    "Total lifetime of agents (creation to termination)",
    ["agent_type"],
    buckets=(60, 300, 600, 1800, 3600, 7200, 14400, 28800, 86400)
)

# Agent Configuration Metrics
agent_capabilities_count = Histogram(
    "agent_capabilities_count",
    "Number of capabilities per agent",
    ["agent_type"],
    buckets=(1, 2, 5, 10, 15, 20)
)

agent_config_updates = Counter(
    "agent_config_updates_total",
    "Total agent configuration updates",
    ["agent_id", "update_type"]
)

# Agent Performance Metrics
agent_success_rate = Gauge(
    "agent_success_rate",
    "Agent execution success rate (0.0 to 1.0)",
    ["agent_id", "agent_type"]
)

agent_error_rate = Gauge(
    "agent_error_rate",
    "Agent execution error rate (0.0 to 1.0)",
    ["agent_id", "agent_type"]
)

agent_average_duration = Gauge(
    "agent_average_duration_seconds",
    "Average execution duration per agent",
    ["agent_id", "agent_type"]
)

# Bulk Operations Metrics
bulk_operations_total = Counter(
    "bulk_operations_total",
    "Total bulk operations",
    ["operation_type", "status"]
)

bulk_operation_duration = Histogram(
    "bulk_operation_duration_seconds",
    "Bulk operation duration",
    ["operation_type"],
    buckets=(1, 5, 10, 30, 60, 120, 300)
)

bulk_operation_agents_processed = Histogram(
    "bulk_operation_agents_processed",
    "Number of agents processed in bulk operations",
    ["operation_type"],
    buckets=(1, 5, 10, 20, 50, 100, 200, 500)
)

# Integration Metrics
executor_calls_total = Counter(
    "executor_service_calls_total",
    "Total calls to Executor Service",
    ["operation", "status"]
)

executor_call_duration = Histogram(
    "executor_service_call_duration_seconds",
    "Executor Service call duration",
    ["operation"],
    buckets=(0.1, 0.5, 1, 2, 5, 10, 30)
)

llm_config_calls_total = Counter(
    "llm_config_service_calls_total",
    "Total calls to LLM Config Service",
    ["operation", "status"]
)

llm_config_call_duration = Histogram(
    "llm_config_service_call_duration_seconds",
    "LLM Config Service call duration",
    ["operation"],
    buckets=(0.1, 0.5, 1, 2, 5)
)

meta_planner_calls_total = Counter(
    "meta_planner_service_calls_total",
    "Total calls to Meta Planner Service",
    ["operation", "status"]
)

meta_planner_call_duration = Histogram(
    "meta_planner_service_call_duration_seconds",
    "Meta Planner Service call duration",
    ["operation"],
    buckets=(0.1, 0.5, 1, 2, 5, 10)
)

# Event Logging Metrics
agent_events_total = Counter(
    "agent_events_total",
    "Total agent events logged",
    ["agent_id", "event_type"]
)

agent_events_per_agent = Histogram(
    "agent_events_per_agent",
    "Number of events per agent",
    ["agent_type"],
    buckets=(10, 50, 100, 200, 500, 1000)
)

# Resource Usage Metrics
agent_context_size_bytes = Histogram(
    "agent_context_size_bytes",
    "Size of agent context in bytes",
    ["agent_type"],
    buckets=(1024, 10240, 102400, 512000, 1048576)  # 1KB to 1MB
)

agent_checkpoint_size_bytes = Histogram(
    "agent_checkpoint_size_bytes",
    "Size of agent checkpoints in bytes",
    ["agent_type"],
    buckets=(1024, 10240, 102400, 512000, 1048576)
)

# User Metrics
users_with_agents = Gauge(
    "users_with_agents",
    "Number of users with active agents"
)

agents_per_user = Histogram(
    "agents_per_user",
    "Number of agents per user",
    buckets=(1, 5, 10, 20, 50, 100)
)

# API Metrics
api_requests_total = Counter(
    "api_requests_total",
    "Total API requests",
    ["method", "endpoint", "status"]
)

api_request_duration = Histogram(
    "api_request_duration_seconds",
    "API request duration",
    ["method", "endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.5, 1, 2, 5, 10)
)

# Error Metrics (service-specific to avoid registry collisions)
errors_total = Counter(
    "agent_management_errors_total",
    "Total errors",
    ["error_type", "component"]
)

# Redis Metrics
redis_operations_total = Counter(
    "redis_operations_total",
    "Total Redis operations",
    ["operation", "status"]
)

redis_operation_duration = Histogram(
    "redis_operation_duration_seconds",
    "Redis operation duration",
    ["operation"],
    buckets=(0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1)
)


def init_metrics() -> Dict[str, Any]:
    """
    Initialize metrics with service information.

    Returns:
        dict: Service information
    """
    info = {
        "service": "agent-management-service",
        "version": "1.0.0",
        "port": "8017"
    }

    service_info.info(info)

    return info


def update_agent_metrics(
    agent_type: str,
    status: str,
    increment: int = 1
):
    """Update agent count metrics."""
    agents_active.labels(
        agent_type=agent_type,
        status=status
    ).inc(increment)


def record_agent_execution(
    agent_type: str,
    status: str,
    duration: float,
    iterations: int,
    tokens_used: int
):
    """Record agent execution metrics."""
    agent_execution_duration.labels(
        agent_type=agent_type,
        status=status
    ).observe(duration)

    agent_execution_iterations.labels(
        agent_type=agent_type
    ).observe(iterations)

    agent_execution_tokens.labels(
        agent_type=agent_type
    ).observe(tokens_used)


def record_integration_call(
    service: str,
    operation: str,
    duration: float,
    success: bool
):
    """Record integration service call metrics."""
    status = "success" if success else "error"

    if service == "executor":
        executor_calls_total.labels(
            operation=operation,
            status=status
        ).inc()
        executor_call_duration.labels(
            operation=operation
        ).observe(duration)
    elif service == "llm_config":
        llm_config_calls_total.labels(
            operation=operation,
            status=status
        ).inc()
        llm_config_call_duration.labels(
            operation=operation
        ).observe(duration)
    elif service == "meta_planner":
        meta_planner_calls_total.labels(
            operation=operation,
            status=status
        ).inc()
        meta_planner_call_duration.labels(
            operation=operation
        ).observe(duration)
