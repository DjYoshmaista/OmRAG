"""
Configuration for Agent Management Service.

✓ FUNCTIONAL - Centralized configuration using confClass pattern
"""
import os


class confClass:
    """Configuration class for Agent Management Service."""

    # Service Configuration
    SERVICE_NAME: str = "agent-management-service"
    SERVICE_VERSION: str = "1.0.0"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8017"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Redis Configuration (DB 9 for Agent Management Service)
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB_AGENTS", "9"))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
    REDIS_MAX_CONNECTIONS: int = int(os.getenv("REDIS_MAX_CONNECTIONS", "10"))
    REDIS_SOCKET_TIMEOUT: int = int(os.getenv("REDIS_SOCKET_TIMEOUT", "5"))

    # Redis Key Prefixes
    REDIS_AGENT_PREFIX: str = "agent:instance:"
    REDIS_EXECUTION_PREFIX: str = "agent:execution:"
    REDIS_EVENT_PREFIX: str = "agent:event:"
    REDIS_USER_AGENTS_PREFIX: str = "agent:user_agents:"
    REDIS_TYPE_AGENTS_PREFIX: str = "agent:type_agents:"

    # Agent Execution Configuration
    DEFAULT_MAX_ITERATIONS: int = int(os.getenv("DEFAULT_MAX_ITERATIONS", "10"))
    DEFAULT_TIMEOUT_SECONDS: int = int(os.getenv("DEFAULT_TIMEOUT_SECONDS", "300"))
    MAX_TIMEOUT_SECONDS: int = int(os.getenv("MAX_TIMEOUT_SECONDS", "3600"))
    MAX_CONCURRENT_AGENTS: int = int(os.getenv("MAX_CONCURRENT_AGENTS", "50"))

    # Agent Lifecycle Configuration
    AGENT_IDLE_TIMEOUT_SECONDS: int = int(os.getenv("AGENT_IDLE_TIMEOUT_SECONDS", "1800"))  # 30 min
    AGENT_CLEANUP_INTERVAL_SECONDS: int = int(os.getenv("AGENT_CLEANUP_INTERVAL_SECONDS", "300"))  # 5 min
    MAX_AGENT_HISTORY_DAYS: int = int(os.getenv("MAX_AGENT_HISTORY_DAYS", "30"))

    # Agent Limits
    MAX_AGENTS_PER_USER: int = int(os.getenv("MAX_AGENTS_PER_USER", "100"))
    MAX_CAPABILITIES_PER_AGENT: int = int(os.getenv("MAX_CAPABILITIES_PER_AGENT", "20"))
    MAX_CONTEXT_SIZE_BYTES: int = int(os.getenv("MAX_CONTEXT_SIZE_BYTES", "1048576"))  # 1MB

    # Execution Configuration
    ENABLE_AUTO_CHECKPOINT: bool = os.getenv("ENABLE_AUTO_CHECKPOINT", "true").lower() == "true"
    CHECKPOINT_INTERVAL_ITERATIONS: int = int(os.getenv("CHECKPOINT_INTERVAL_ITERATIONS", "5"))

    # Integration Configuration (Mock in Week 1-7, Real in Week 8+)
    ENABLE_MOCK_CLIENTS: bool = os.getenv("ENABLE_MOCK_CLIENTS", "true").lower() == "true"

    # Executor Service (Port 8010)
    EXECUTOR_SERVICE_URL: str = os.getenv(
        "EXECUTOR_SERVICE_URL",
        "http://executor-service:8010"
    )

    # LLM Config Service (Port 8014)
    LLM_CONFIG_SERVICE_URL: str = os.getenv(
        "LLM_CONFIG_SERVICE_URL",
        "http://llm-config-service:8014"
    )

    # Meta Planner Service (Port 8009)
    META_PLANNER_SERVICE_URL: str = os.getenv(
        "META_PLANNER_SERVICE_URL",
        "http://meta-planner-service:8009"
    )

    # Monitoring Configuration
    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "true").lower() == "true"
    METRICS_PORT: int = int(os.getenv("METRICS_PORT", "9017"))

    # Event Logging
    ENABLE_EVENT_LOGGING: bool = os.getenv("ENABLE_EVENT_LOGGING", "true").lower() == "true"
    MAX_EVENTS_PER_AGENT: int = int(os.getenv("MAX_EVENTS_PER_AGENT", "1000"))

    # Health Check Configuration
    HEALTH_CHECK_INTERVAL: int = int(os.getenv("HEALTH_CHECK_INTERVAL", "30"))

    @classmethod
    def get_redis_url(cls) -> str:
        """Construct Redis URL."""
        if cls.REDIS_PASSWORD:
            return f"redis://:{cls.REDIS_PASSWORD}@{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"
        return f"redis://{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"

    @classmethod
    def get_executor_url(cls) -> str:
        """Get Executor Service URL."""
        return cls.EXECUTOR_SERVICE_URL

    @classmethod
    def get_llm_config_url(cls) -> str:
        """Get LLM Config Service URL."""
        return cls.LLM_CONFIG_SERVICE_URL

    @classmethod
    def get_meta_planner_url(cls) -> str:
        """Get Meta Planner Service URL."""
        return cls.META_PLANNER_SERVICE_URL

    @classmethod
    def validate(cls) -> bool:
        """Validate configuration."""
        # Validate timeout settings
        if cls.DEFAULT_TIMEOUT_SECONDS > cls.MAX_TIMEOUT_SECONDS:
            raise ValueError("DEFAULT_TIMEOUT_SECONDS cannot exceed MAX_TIMEOUT_SECONDS")

        # Validate iteration settings
        if cls.DEFAULT_MAX_ITERATIONS < 1:
            raise ValueError("DEFAULT_MAX_ITERATIONS must be at least 1")

        # Validate limits
        if cls.MAX_AGENTS_PER_USER < 1:
            raise ValueError("MAX_AGENTS_PER_USER must be at least 1")

        # Validate checkpoint interval
        if cls.ENABLE_AUTO_CHECKPOINT and cls.CHECKPOINT_INTERVAL_ITERATIONS < 1:
            raise ValueError("CHECKPOINT_INTERVAL_ITERATIONS must be at least 1 when checkpointing is enabled")

        return True
