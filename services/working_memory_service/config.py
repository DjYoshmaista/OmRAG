"""
Configuration management for Working Memory Service.
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class RedisConfig(BaseSettings):
    """Redis connection configuration."""

    model_config = SettingsConfigDict(
        env_prefix="WORKING_MEMORY_REDIS__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    host: str = Field(default="localhost", description="Redis host")
    port: int = Field(default=6379, description="Redis port")
    db: int = Field(default=0, description="Redis database number")
    password: Optional[str] = Field(default=None, description="Redis password")

    # Connection pool settings
    max_connections: int = Field(default=50, description="Maximum connections in pool")
    socket_timeout: float = Field(default=5.0, description="Socket timeout in seconds")
    socket_connect_timeout: float = Field(default=5.0, description="Connection timeout")

    # Retry settings
    retry_on_timeout: bool = Field(default=True, description="Retry on timeout")
    max_retries: int = Field(default=3, description="Maximum retry attempts")


class SessionConfig(BaseSettings):
    """Session management configuration."""

    default_ttl: int = Field(default=3600, description="Default TTL in seconds (1 hour)")
    max_ttl: int = Field(default=86400, description="Maximum TTL in seconds (24 hours)")
    key_prefix: str = Field(default="wm:", description="Key prefix for working memory")


class ServiceConfig(BaseSettings):
    """Working Memory Service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="WORKING_MEMORY_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Service settings
    host: str = Field(default="0.0.0.0", description="Service host")
    port: int = Field(default=8003, description="Service port")

    # Redis configuration
    redis: RedisConfig = Field(default_factory=RedisConfig)

    # Session configuration
    session: SessionConfig = Field(default_factory=SessionConfig)

    # Performance settings
    enable_compression: bool = Field(default=True, description="Enable data compression")
    compression_threshold: int = Field(default=1024, description="Compress data larger than this (bytes)")

    # Logging
    log_level: str = Field(default="INFO", description="Log level")


def load_config() -> ServiceConfig:
    """Load configuration from environment and .env file."""
    return ServiceConfig()
