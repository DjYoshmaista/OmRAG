"""
Prometheus metrics for LLM Config Service.
Separated to avoid duplicate registration during uvicorn reload/import.
"""
from prometheus_client import Counter, Histogram, Gauge

# Prometheus metrics
metrics_request_count = Counter(
    "llm_config_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)
metrics_config_changes = Counter(
    "llm_config_changes_total",
    "Total configuration changes",
    ["user_id", "provider", "model"]
)
metrics_test_latency = Histogram(
    "llm_config_test_latency_seconds",
    "LLM test endpoint latency"
)
metrics_active_configs = Gauge(
    "llm_config_active_total",
    "Total active configurations"
)
metrics_provider_count = Gauge(
    "llm_providers_total",
    "Total available providers"
)
metrics_model_count = Gauge(
    "llm_models_total",
    "Total available models"
)
