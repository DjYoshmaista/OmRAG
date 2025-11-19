"""
Configuration management for Vector Store Service.
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class MilvusConfig(BaseSettings):
    """Milvus connection configuration."""

    model_config = SettingsConfigDict(
        env_prefix="VECTOR_STORE_MILVUS__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    host: str = Field(default="localhost", description="Milvus host")
    port: int = Field(default=19530, description="Milvus port")
    user: Optional[str] = Field(default=None, description="Milvus username")
    password: Optional[str] = Field(default=None, description="Milvus password")

    # Connection pool settings
    pool_size: int = Field(default=10, description="Connection pool size")
    timeout: float = Field(default=30.0, description="Connection timeout in seconds")


class ServiceConfig(BaseSettings):
    """Vector Store Service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="VECTOR_STORE_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Service settings
    host: str = Field(default="0.0.0.0", description="Service host")
    port: int = Field(default=8001, description="Service port")

    # Milvus configuration
    milvus: MilvusConfig = Field(default_factory=MilvusConfig)

    # Collection settings
    default_dimension: int = Field(default=768, description="Default vector dimension")
    default_metric_type: str = Field(default="COSINE", description="Default distance metric")
    default_index_type: str = Field(default="IVF_FLAT", description="Default index type")

    # Performance settings
    batch_size: int = Field(default=100, description="Batch insert size")
    search_top_k: int = Field(default=10, description="Default top-k for searches")

    # Logging
    log_level: str = Field(default="INFO", description="Log level")


def load_config() -> ServiceConfig:
    """Load configuration from environment and .env file."""
    return ServiceConfig()
