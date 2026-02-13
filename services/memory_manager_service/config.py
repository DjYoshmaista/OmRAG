"""
Configuration management for Memory Manager Service.
"""

from typing import Optional, Dict
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class RLConfig(BaseSettings):
    """Reinforcement Learning configuration."""

    model_config = SettingsConfigDict(
        env_prefix="MEMORY_MANAGER_RL__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    algorithm: str = Field(default="PPO", description="RL algorithm (PPO, SAC, DQN)")
    learning_rate: float = Field(default=3e-4, description="Learning rate")
    gamma: float = Field(default=0.99, description="Discount factor")
    batch_size: int = Field(default=64, description="Batch size")
    buffer_size: int = Field(default=100000, description="Replay buffer size")
    training_frequency: int = Field(default=100, description="Steps between training")
    model_save_frequency: int = Field(default=1000, description="Steps between model saves")
    device: str = Field(default="cpu", description="Device (cpu, cuda, xpu)")


class MemoryServiceConfig(BaseSettings):
    """Memory service endpoints configuration."""

    model_config = SettingsConfigDict(
        env_prefix="MEMORY_MANAGER_MEMORY_SERVICES__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    working_memory_url: str = Field(
        default="http://localhost:8003",
        description="Working Memory Service URL",
    )
    episodic_memory_url: str = Field(
        default="http://localhost:8004",
        description="Episodic Memory Service URL",
    )
    semantic_memory_url: str = Field(
        default="http://localhost:8005",
        description="Semantic Memory Service URL",
    )


class ConsolidationConfig(BaseSettings):
    """Consolidation policy configuration."""

    model_config = SettingsConfigDict(
        env_prefix="MEMORY_MANAGER_CONSOLIDATION__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    min_episodes: int = Field(default=10, description="Minimum episodes for consolidation")
    similarity_threshold: float = Field(default=0.8, description="Similarity threshold for clustering")
    consolidation_interval: int = Field(default=3600, description="Consolidation interval in seconds")


class ServiceConfig(BaseSettings):
    """Memory Manager Service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="MEMORY_MANAGER_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Service settings
    host: str = Field(default="0.0.0.0", description="Service host")
    port: int = Field(default=8007, description="Service port")

    # RL configuration
    rl: RLConfig = Field(default_factory=RLConfig)

    # Memory services
    memory_services: MemoryServiceConfig = Field(default_factory=MemoryServiceConfig)

    # Consolidation configuration
    consolidation: ConsolidationConfig = Field(default_factory=ConsolidationConfig)

    # Model path
    model_path: str = Field(default="./models/memory_manager.zip", description="Path to save/load RL model")

    # Metrics
    enable_metrics: bool = Field(default=True, description="Enable metrics tracking")

    # Logging
    log_level: str = Field(default="INFO", description="Log level")


def load_config() -> ServiceConfig:
    """Load configuration from environment and .env file."""
    return ServiceConfig()
