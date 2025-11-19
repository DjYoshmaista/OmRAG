"""
Executor Service Configuration

Manages configuration for plan execution, tool settings, and service integration.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Dict, Any


class ToolConfig(BaseSettings):
    """Tool execution configuration."""

    enable_file_operations: bool = Field(
        default=True,
        description="Enable file read/write operations"
    )
    enable_code_execution: bool = Field(
        default=True,
        description="Enable code execution (sandboxed)"
    )
    enable_web_search: bool = Field(
        default=True,
        description="Enable web search"
    )
    enable_web_fetch: bool = Field(
        default=True,
        description="Enable web page fetching"
    )
    enable_shell_commands: bool = Field(
        default=False,
        description="Enable shell command execution (dangerous)"
    )

    # File operation settings
    allowed_read_paths: list[str] = Field(
        default=["/tmp", "/app/workspace"],
        description="Paths allowed for file reading"
    )
    allowed_write_paths: list[str] = Field(
        default=["/tmp", "/app/workspace"],
        description="Paths allowed for file writing"
    )
    max_file_size_mb: int = Field(
        default=10,
        description="Maximum file size in MB"
    )

    # Code execution settings
    code_timeout: float = Field(
        default=30.0,
        description="Code execution timeout in seconds"
    )
    code_memory_limit_mb: int = Field(
        default=512,
        description="Memory limit for code execution in MB"
    )

    # Web settings
    web_timeout: float = Field(
        default=10.0,
        description="Web request timeout in seconds"
    )
    max_web_response_size_mb: int = Field(
        default=5,
        description="Maximum web response size in MB"
    )

    model_config = SettingsConfigDict(
        env_prefix="EXECUTOR_TOOL__",
        env_file=".env",
        env_file_encoding="utf-8",
    )


class ExecutionConfig(BaseSettings):
    """Execution behavior configuration."""

    max_retries: int = Field(
        default=3,
        description="Default maximum retries per subtask"
    )
    retry_delay: float = Field(
        default=1.0,
        description="Delay between retries in seconds"
    )
    max_execution_time: float = Field(
        default=600.0,
        description="Maximum total execution time in seconds"
    )
    store_trajectories: bool = Field(
        default=True,
        description="Store execution trajectories in Episodic Memory"
    )
    parallel_execution: bool = Field(
        default=False,
        description="Execute independent subtasks in parallel"
    )
    continue_on_error: bool = Field(
        default=False,
        description="Continue executing remaining subtasks after error"
    )

    model_config = SettingsConfigDict(
        env_prefix="EXECUTOR_EXECUTION__",
        env_file=".env",
        env_file_encoding="utf-8",
    )


class MemoryServiceConfig(BaseSettings):
    """Memory service endpoints."""

    episodic_memory_url: str = Field(
        default="http://localhost:8004",
        description="Episodic Memory Service URL"
    )
    working_memory_url: str = Field(
        default="http://localhost:8003",
        description="Working Memory Service URL"
    )
    embedding_url: str = Field(
        default="http://localhost:8001",
        description="Embedding Service URL"
    )

    model_config = SettingsConfigDict(
        env_prefix="EXECUTOR_MEMORY__",
        env_file=".env",
        env_file_encoding="utf-8",
    )


class ServiceConfig(BaseSettings):
    """Main service configuration."""

    host: str = Field(
        default="0.0.0.0",
        description="Service host"
    )
    port: int = Field(
        default=8011,
        description="Service port"
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    workspace_dir: str = Field(
        default="/app/workspace",
        description="Workspace directory for file operations"
    )

    tool: ToolConfig = Field(default_factory=ToolConfig)
    execution: ExecutionConfig = Field(default_factory=ExecutionConfig)
    memory: MemoryServiceConfig = Field(default_factory=MemoryServiceConfig)

    model_config = SettingsConfigDict(
        env_prefix="EXECUTOR_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

def load_config():
    return ServiceConfig()

# Global config instance
config = ServiceConfig()
