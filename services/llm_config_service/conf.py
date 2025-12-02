"""
confClassuration management for LLM confClass Service.

✓ FUNCTIONAL - Environment-based configuration with auto-generation of keys
"""
import os
from typing import Optional
from cryptography.fernet import Fernet
import logging

# Set up basic logging for config loading
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("config")

class confClass:
    """Service configuration loaded from environment variables."""

    # Service confClassuration
    SERVICE_NAME: str = "llm-config-service"
    SERVICE_VERSION: str = "1.0.0"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8014"))

    # Redis confClassuration
    REDIS_HOST: str = os.getenv("REDIS_HOST", "redis")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_LLM_CONFIG_DB", "6"))
    REDIS_PASSWORD: Optional[str] = os.getenv("REDIS_PASSWORD")
    REDIS_MAX_CONNECTIONS: int = int(os.getenv("REDIS_MAX_CONNECTIONS", "50"))

    # Redis Key Prefixes
    REDIS_CONFIG_PREFIX: str = "llm_config:"
    REDIS_PROVIDER_PREFIX: str = "llm_provider:"
    REDIS_MODEL_PREFIX: str = "llm_model:"

    # LLM Provider confClassuration
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")

    # Security
    ENCRYPT_API_KEYS: bool = os.getenv("ENCRYPT_API_KEYS", "true").lower() == "true"
    ENCRYPTION_KEY: Optional[str] = os.getenv("ENCRYPTION_KEY")

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Monitoring
    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "true").lower() == "true"
    METRICS_PORT: int = int(os.getenv("METRICS_PORT", "9014"))

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_WINDOW: int = int(os.getenv("RATE_LIMIT_WINDOW", "60"))  # seconds

    # Service-to-Service Communication
    META_PLANNER_HOST: str = os.getenv("META_PLANNER_HOST", "meta-planner-service")
    META_PLANNER_PORT: int = int(os.getenv("META_PLANNER_PORT", "8010"))

    # Feature Flags
    ENABLE_TEST_ENDPOINT: bool = os.getenv("ENABLE_TEST_ENDPOINT", "true").lower() == "true"
    ENABLE_MOCK_CLIENTS: bool = os.getenv("ENABLE_MOCK_CLIENTS", "true").lower() == "true"

    @classmethod
    def get_redis_url(cls) -> str:
        """Get Redis connection URL."""
        if cls.REDIS_PASSWORD:
            return f"redis://:{cls.REDIS_PASSWORD}@{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"
        return f"redis://{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"

    @classmethod
    def get_meta_planner_url(cls) -> str:
        """Get Meta-Planner service URL."""
        return f"http://{cls.META_PLANNER_HOST}:{cls.META_PLANNER_PORT}"

    @classmethod
    def _setup_encryption_key(cls) -> None:
        """
        Ensure encryption key is present if encryption is enabled.
        Logic:
        1. Use env var if valid.
        2. Load from secret.key file if exists.
        3. Generate new key and save to secret.key.
        """
        if not cls.ENCRYPT_API_KEYS:
            return

        # 1. Check Env Var
        if cls.ENCRYPTION_KEY and len(cls.ENCRYPTION_KEY.strip()) > 0:
            # Validate key format (simple length check for Fernet which is 44 chars)
            # Real validation happens when we try to use it
            return

        # Define path for secret key file (persistent if volume mounted)
        # Using explicit path inside container that maps to host
        # Assuming service runs in /app/services/llm_config_service or /app
        # Dockerfile WORKDIR is /app.
        # Volume mounts ./services/llm_config_service:/app/services/llm_config_service
        key_path = "/app/services/llm_config_service/secret.key"

        # 2. Check File
        if os.path.exists(key_path):
            try:
                with open(key_path, "r") as f:
                    key = f.read().strip()
                    if key:
                        logger.info(f"Loaded encryption key from {key_path}")
                        cls.ENCRYPTION_KEY = key
                        return
            except Exception as e:
                logger.error(f"Failed to read encryption key from {key_path}: {e}")

        # 3. Generate New Key
        logger.warning("No encryption key found in env or file. Generating a new one.")
        try:
            key = Fernet.generate_key().decode()
            cls.ENCRYPTION_KEY = key
            
            # Save to file for persistence
            try:
                # Ensure directory exists
                os.makedirs(os.path.dirname(key_path), exist_ok=True)
                with open(key_path, "w") as f:
                    f.write(key)
                logger.info(f"Saved new encryption key to {key_path}")
            except Exception as e:
                logger.error(f"Failed to save encryption key to {key_path}: {e}")
                logger.warning("Encryption key is ephemeral and will be lost on restart!")
                
        except Exception as e:
            logger.critical(f"Failed to generate encryption key: {e}")
            raise

    @classmethod
    def validate(cls) -> None:
        """Validate configuration."""
        cls._setup_encryption_key()
        
        if cls.ENCRYPT_API_KEYS and not cls.ENCRYPTION_KEY:
            raise ValueError("ENCRYPTION_KEY could not be determined (env var missing, file missing, and generation failed)")


# Validate configuration on import
confClass.validate()
