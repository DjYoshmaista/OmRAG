"""
Configuration management for Caching Service.
"""
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class RedisConfig(BaseSettings):
    """Redis configuration."""

    model_config = SettingsConfigDict(
        env_prefix="CACHING_REDIS__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    host: str = Field(default="redis", description="Redis host")
    port: int = Field(default=6379, description="Redis port")
    db: int = Field(default=0, description="Redis database")
    password: Optional[str] = Field(default=None, description="Redis password")
    max_connections: int = Field(default=50, description="Max connections in pool")
    socket_timeout: float = Field(default=5.0, description="Socket timeout in seconds")
    socket_connect_timeout: float = Field(default=5.0, description="Connection timeout")
    socket_keepalive: bool = Field(default=True, description="Enable keepalive")
    retry_on_timeout: bool = Field(default=True, description="Retry on timeout")


class L1CacheConfig(BaseSettings):
    """L1 (in-memory) cache configuration."""

    max_size: int = Field(default=10000, description="Maximum number of items in L1 cache")
    ttl: int = Field(default=300, description="Default TTL in seconds for L1 cache")
    eviction_policy: str = Field(default="lru", description="Eviction policy: lru, lfu, fifo")


class L2CacheConfig(BaseSettings):
    """L2 (Redis) cache configuration."""

    default_ttl: int = Field(default=3600, description="Default TTL in seconds for L2 cache")
    max_ttl: int = Field(default=86400, description="Maximum TTL in seconds")
    key_prefix: str = Field(default="orag:cache:", description="Key prefix for namespacing")


class HotKeyConfig(BaseSettings):
    """Hot key detection configuration."""

    enable: bool = Field(default=True, description="Enable hot key detection")
    threshold: int = Field(default=100, description="Access count threshold for hot key")
    window_seconds: int = Field(default=60, description="Time window for hot key detection")


class WarmingConfig(BaseSettings):
    """Cache warming configuration."""

    enable: bool = Field(default=True, description="Enable cache warming")
    batch_size: int = Field(default=100, description="Batch size for warming operations")


class ServiceConfig(BaseSettings):
    """Caching Service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="CACHING_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Service settings
    host: str = Field(default="0.0.0.0", description="Service host")
    port: int = Field(default=8006, description="Service port")

    # Redis configuration
    redis: RedisConfig = Field(default_factory=RedisConfig)

    # L1 cache configuration
    l1: L1CacheConfig = Field(default_factory=L1CacheConfig)

    # L2 cache configuration
    l2: L2CacheConfig = Field(default_factory=L2CacheConfig)
    # Hot key detection
    hot_key: HotKeyConfig = Field(default_factory=HotKeyConfig)

    # Cache warming
    warming: WarmingConfig = Field(default_factory=WarmingConfig)

    # Metrics
    enable_metrics: bool = Field(default=True, description="Enable metrics tracking")

    # Logging
    log_level: str = Field(default="INFO", description="Log level")

    # Compression
    enable_compression: bool = Field(default=True, description="Enable value compression for large values")
    compression_threshold: int = Field(default=1024, description="Compress values larger than this (bytes)")

# Backward compatibility aliases used in tests
L1Config = L1CacheConfig
L2Config = L2CacheConfig


def load_config() -> ServiceConfig:
    """Load configuration from environment and .env file."""
    return ServiceConfig()
