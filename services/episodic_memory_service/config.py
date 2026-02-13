"""
Configuration management for Episodic Memory Service.
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class MilvusConfig(BaseSettings):
    """Milvus connection configuration."""

    model_config = SettingsConfigDict(
        env_prefix="EPISODIC_MEMORY_MILVUS__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    host: str = Field(default="milvus", description="Milvus host")
    port: int = Field(default=19530, description="Milvus port")
    user: Optional[str] = Field(default=None, description="Milvus username")
    password: Optional[str] = Field(default=None, description="Milvus password")
    timeout: float = Field(default=30.0, description="Connection timeout")


class CollectionConfig(BaseSettings):
    """Collection configuration."""

    name: str = Field(default="episodes", description="Collection name")
    dimension: int = Field(default=768, description="Embedding dimension")
    metric_type: str = Field(default="COSINE", description="Distance metric")
    index_type: str = Field(default="IVF_FLAT", description="Index type")


class EmbeddingConfig(BaseSettings):
    """Embedding configuration."""

    model_name: str = Field(
        default="sentence-transformers/all-mpnet-base-v2",
        description="Embedding model name",
    )
    device: str = Field(default="cpu", description="Device (cpu, cuda, xpu)")


class ServiceConfig(BaseSettings):
    """Episodic Memory Service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="EPISODIC_MEMORY_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Service settings
    host: str = Field(default="0.0.0.0", description="Service host")
    port: int = Field(default=8004, description="Service port")

    # Milvus configuration
    milvus: MilvusConfig = Field(default_factory=MilvusConfig)

    # Collection configuration
    collection: CollectionConfig = Field(default_factory=CollectionConfig)

    # Embedding configuration
    embedding: EmbeddingConfig = Field(default_factory=EmbeddingConfig)

    # Search settings
    default_top_k: int = Field(default=10, description="Default top-k for searches")
    max_top_k: int = Field(default=100, description="Maximum top-k")

    # Logging
    log_level: str = Field(default="INFO", description="Log level")


def load_config() -> ServiceConfig:
    """Load configuration from environment and .env file."""
    return ServiceConfig()
