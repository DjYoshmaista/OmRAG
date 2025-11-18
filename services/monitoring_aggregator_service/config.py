"""
Configuration for Monitoring Aggregator Service.

Centralized configuration management for the hierarchical monitoring system.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Dict, List


class PrometheusConfig(BaseSettings):
    """Prometheus configuration."""
    url: str = Field(default="http://prometheus:9090", env="MONITOR_PROMETHEUS_URL")
    timeout: float = Field(default=30.0)


class LokiConfig(BaseSettings):
    """Loki configuration."""
    url: str = Field(default="http://loki:3100", env="MONITOR_LOKI_URL")
    timeout: float = Field(default=30.0)


class ServiceTierConfig(BaseSettings):
    """Service tier grouping configuration."""
    storage: List[str] = ["vector-store"]
    ml: List[str] = ["embedding"]
    memory: List[str] = ["working-memory", "episodic-memory", "semantic-memory"]
    infrastructure: List[str] = ["caching", "redis", "milvus"]
    orchestration: List[str] = ["memory-manager", "meta-planner", "executor"]
    intelligence: List[str] = ["consolidation", "distillation"]
    security: List[str] = ["auth-service"]


class AggregationConfig(BaseSettings):
    """Aggregation settings."""
    refresh_interval: int = Field(default=15, env="MONITOR_REFRESH_INTERVAL")
    history_retention_hours: int = Field(default=24, env="MONITOR_HISTORY_HOURS")
    cache_enabled: bool = Field(default=True)
    cache_ttl_seconds: int = Field(default=60)


class ServiceConfig(BaseSettings):
    """Main service configuration."""
    host: str = Field(default="0.0.0.0", env="MONITOR_HOST")
    port: int = Field(default=8012, env="MONITOR_PORT")

    prometheus: PrometheusConfig = Field(default_factory=PrometheusConfig)
    loki: LokiConfig = Field(default_factory=LokiConfig)
    service_tiers: ServiceTierConfig = Field(default_factory=ServiceTierConfig)
    aggregation: AggregationConfig = Field(default_factory=AggregationConfig)

    class Config:
        env_prefix = "MONITOR_"
        env_nested_delimiter = "__"


# Global config instance
config = ServiceConfig()
