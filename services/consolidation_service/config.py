"""
Configuration management for Consolidation Service.
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ClusteringConfig(BaseSettings):
    """Episode clustering configuration."""

    algorithm: str = Field(default="hdbscan", description="Clustering algorithm: hdbscan, kmeans, dbscan")
    min_cluster_size: int = Field(default=3, description="Minimum episodes per cluster")
    min_samples: int = Field(default=2, description="Min samples for HDBSCAN core points")
    similarity_threshold: float = Field(default=0.75, description="Similarity threshold for clustering")
    max_clusters: int = Field(default=50, description="Maximum number of clusters")
    use_zig_similarity: bool = Field(default=True, description="Use Zig-optimized similarity computation")


class LLMConfig(BaseSettings):
    """LLM configuration for principle synthesis."""

    provider: str = Field(default="openai", description="LLM provider: openai, anthropic, local")
    model: str = Field(default="gpt-4", description="Model name")
    api_key: Optional[str] = Field(default=None, description="API key (or set via env)")
    api_base: Optional[str] = Field(default=None, description="Custom API base URL")
    max_tokens: int = Field(default=1000, description="Max tokens for principle generation")
    temperature: float = Field(default=0.7, description="Generation temperature")
    timeout: float = Field(default=30.0, description="Request timeout in seconds")


class SchedulingConfig(BaseSettings):
    """Consolidation scheduling configuration."""

    enable_scheduler: bool = Field(default=True, description="Enable automatic scheduling")
    interval_seconds: int = Field(default=3600, description="Consolidation interval (1 hour default)")
    min_episodes: int = Field(default=10, description="Min episodes before consolidation")
    max_episodes_per_run: int = Field(default=1000, description="Max episodes to process per run")


class MemoryServiceConfig(BaseSettings):
    """Memory service endpoints."""

    model_config = SettingsConfigDict(
        env_prefix="CONSOLIDATION_MEMORY__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    episodic_memory_url: str = Field(
        default="http://localhost:8004",
        description="Episodic Memory Service URL"
    )
    semantic_memory_url: str = Field(
        default="http://localhost:8005",
        description="Semantic Memory Service URL"
    )


class CeleryConfig(BaseSettings):
    """Celery configuration."""

    model_config = SettingsConfigDict(
        env_prefix="CONSOLIDATION_CELERY__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    broker_url: str = Field(default="redis://localhost:6379/1", description="Message broker URL")
    result_backend: str = Field(default="redis://localhost:6379/2", description="Result backend URL")
    task_serializer: str = Field(default="json", description="Task serialization format")
    result_serializer: str = Field(default="json", description="Result serialization format")
    accept_content: list = Field(default=["json"], description="Accepted content types")
    timezone: str = Field(default="UTC", description="Timezone")
    enable_utc: bool = Field(default=True, description="Enable UTC")


class ServiceConfig(BaseSettings):
    """Consolidation Service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="CONSOLIDATION_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Service settings
    host: str = Field(default="0.0.0.0", description="Service host")
    port: int = Field(default=8008, description="Service port")

    # Clustering configuration
    clustering: ClusteringConfig = Field(default_factory=ClusteringConfig)

    # LLM configuration
    llm: LLMConfig = Field(default_factory=LLMConfig)

    # Scheduling configuration
    scheduling: SchedulingConfig = Field(default_factory=SchedulingConfig)

    # Memory services
    memory_services: MemoryServiceConfig = Field(default_factory=MemoryServiceConfig)

    # Celery configuration
    celery: CeleryConfig = Field(default_factory=CeleryConfig)

    # Metrics
    enable_metrics: bool = Field(default=True, description="Enable metrics tracking")

    # Logging
    log_level: str = Field(default="INFO", description="Log level")


def load_config() -> ServiceConfig:
    """Load configuration from environment and .env file."""
    return ServiceConfig()
