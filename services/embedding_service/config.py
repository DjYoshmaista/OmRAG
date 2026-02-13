"""
Configuration management for Embedding Service.
"""

from typing import Optional, List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ModelConfig(BaseSettings):
    """Model configuration."""

    name: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Model name or path",
    )
    dimension: int = Field(default=384, description="Embedding dimension")
    max_length: int = Field(default=512, description="Maximum sequence length")
    batch_size: int = Field(default=32, description="Batch size for encoding")
    device: str = Field(default="cpu", description="Device (cpu, cuda, mps, xpu)")
    normalize: bool = Field(default=True, description="Normalize embeddings")


class CacheConfig(BaseSettings):
    """Caching configuration."""

    enabled: bool = Field(default=True, description="Enable caching")
    max_size: int = Field(default=10000, description="Maximum cache size")
    ttl: int = Field(default=3600, description="Time to live in seconds")


class ServiceConfig(BaseSettings):
    """Embedding Service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="EMBEDDING_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Service settings
    host: str = Field(default="0.0.0.0", description="Service host")
    port: int = Field(default=8002, description="Service port")

    # Model configuration
    model: ModelConfig = Field(default_factory=ModelConfig)

    # Cache configuration
    cache: CacheConfig = Field(default_factory=CacheConfig)

    # Performance settings
    num_workers: int = Field(default=4, description="Number of worker processes")
    use_onnx: bool = Field(default=False, description="Use ONNX runtime")

    # Logging
    log_level: str = Field(default="INFO", description="Log level")


def load_config() -> ServiceConfig:
    """Load configuration from environment and .env file."""
    return ServiceConfig()
