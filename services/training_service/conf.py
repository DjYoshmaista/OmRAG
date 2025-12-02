"""
Training Service Configuration

✓ FUNCTIONAL - Environment-based configuration management
"""
import os
from typing import Optional


class confClass:
    """Configuration class for Training Service."""

    # Service Configuration
    SERVICE_NAME: str = "training-service"
    SERVICE_VERSION: str = "1.0.0"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8015"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # Redis Configuration
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB_TRAINING", "7"))  # DB 7 for Training Service
    REDIS_PASSWORD: Optional[str] = os.getenv("REDIS_PASSWORD", None)
    REDIS_MAX_CONNECTIONS: int = int(os.getenv("REDIS_MAX_CONNECTIONS", "10"))

    # Training Configuration
    MAX_CONCURRENT_JOBS: int = int(os.getenv("MAX_CONCURRENT_JOBS", "5"))
    DEFAULT_EPOCHS: int = int(os.getenv("DEFAULT_EPOCHS", "10"))
    DEFAULT_BATCH_SIZE: int = int(os.getenv("DEFAULT_BATCH_SIZE", "32"))
    DEFAULT_LEARNING_RATE: float = float(os.getenv("DEFAULT_LEARNING_RATE", "0.001"))

    # Simulation Configuration (Week 1-7)
    ENABLE_SIMULATION: bool = os.getenv("ENABLE_SIMULATION", "true").lower() == "true"
    SIMULATION_MIN_DELAY_SECONDS: float = float(os.getenv("SIMULATION_MIN_DELAY_SECONDS", "1.0"))
    SIMULATION_MAX_DELAY_SECONDS: float = float(os.getenv("SIMULATION_MAX_DELAY_SECONDS", "3.0"))

    # Integration URLs (Mock in Week 1-7, Real in Week 8+)
    ENABLE_MOCK_CLIENTS: bool = os.getenv("ENABLE_MOCK_CLIENTS", "true").lower() == "true"
    LLM_CONFIG_SERVICE_URL: str = os.getenv("LLM_CONFIG_SERVICE_URL", "http://llm-config-service:8014")
    EPISODIC_MEMORY_SERVICE_URL: str = os.getenv("EPISODIC_MEMORY_SERVICE_URL", "http://episodic-memory-service:8004")

    # Monitoring Configuration
    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "true").lower() == "true"
    METRICS_PORT: int = int(os.getenv("METRICS_PORT", "8015"))  # Same port as main service

    # Redis Key Prefixes
    REDIS_JOB_PREFIX: str = "training:job:"
    REDIS_DATASET_PREFIX: str = "training:dataset:"
    REDIS_METRICS_PREFIX: str = "training:metrics:"

    @classmethod
    def get_redis_url(cls) -> str:
        """Construct Redis URL."""
        if cls.REDIS_PASSWORD:
            return f"redis://:{cls.REDIS_PASSWORD}@{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"
        return f"redis://{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"

    @classmethod
    def get_llm_config_url(cls) -> str:
        """Get LLM Config Service URL."""
        return cls.LLM_CONFIG_SERVICE_URL

    @classmethod
    def get_episodic_memory_url(cls) -> str:
        """Get Episodic Memory Service URL."""
        return cls.EPISODIC_MEMORY_SERVICE_URL
