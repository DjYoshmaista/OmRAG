"""
Meta-Planner Service Configuration

Manages configuration for the meta-planning service, including LLM settings,
memory service endpoints, and planning parameters.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMConfig(BaseSettings):
    """LLM provider configuration for plan generation."""

    model_config = SettingsConfigDict(
        env_prefix="META_PLANNER_LLM__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    provider: str = Field(
        default="openai",
        description="LLM provider: 'openai', 'anthropic', or 'template'"
    )
    model: str = Field(
        default="gpt-4-turbo-preview",
        description="Model name (e.g., gpt-4, claude-3-opus)"
    )
    api_key: str = Field(
        default="",
        description="API key for LLM provider"
    )
    max_tokens: int = Field(
        default=2048,
        description="Maximum tokens in response"
    )
    temperature: float = Field(
        default=0.7,
        description="Sampling temperature (0.0-1.0)"
    )
    timeout: float = Field(
        default=30.0,
        description="Request timeout in seconds"
    )


class MemoryServiceConfig(BaseSettings):
    """Memory service endpoints."""

    model_config = SettingsConfigDict(
        env_prefix="META_PLANNER_MEMORY__",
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
    distillation_url: str = Field(
        default="http://localhost:8009",
        description="Distillation Service URL"
    )
    embedding_url: str = Field(
        default="http://localhost:8001",
        description="Embedding Service URL"
    )

# Backward compatibility alias used in tests
MemoryConfig = MemoryServiceConfig


class PlanningConfig(BaseSettings):
    """Planning behavior configuration."""

    model_config = SettingsConfigDict(
        env_prefix="META_PLANNER_PLANNING__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    max_subtasks: int = Field(
        default=10,
        description="Maximum number of subtasks in a plan"
    )
    min_confidence: float = Field(
        default=0.3,
        description="Minimum confidence threshold for plans"
    )
    retrieve_episodes: bool = Field(
        default=True,
        description="Retrieve similar episodes for context"
    )
    retrieve_principles: bool = Field(
        default=True,
        description="Retrieve principles for guidance"
    )
    episodes_top_k: int = Field(
        default=5,
        description="Number of similar episodes to retrieve"
    )
    principles_top_k: int = Field(
        default=3,
        description="Number of principles to retrieve"
    )
    use_distillation: bool = Field(
        default=True,
        description="Use distillation service for ranking"
    )
    grounding_enabled: bool = Field(
        default=True,
        description="Enable plan grounding/validation"
    )


class ServiceConfig(BaseSettings):
    """Main service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="META_PLANNER_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    host: str = Field(
        default="0.0.0.0",
        description="Service host"
    )
    port: int = Field(
        default=8010,
        description="Service port"
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )

    llm: LLMConfig = Field(default_factory=LLMConfig)
    memory: MemoryServiceConfig = Field(default_factory=MemoryServiceConfig)
    planning: PlanningConfig = Field(default_factory=PlanningConfig)

def load_config():
    return ServiceConfig()

# Global config instance
config = ServiceConfig()
