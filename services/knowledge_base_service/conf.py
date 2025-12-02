"""
Configuration for Knowledge Base Service.

✓ FUNCTIONAL - Centralized configuration using confClass pattern
"""
import os


class confClass:
    """Configuration class for Knowledge Base Service."""

    # Service Configuration
    SERVICE_NAME: str = "knowledge-base-service"
    SERVICE_VERSION: str = "1.0.0"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8016"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Redis Configuration (DB 8 for Knowledge Base Service)
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB_KB", "8"))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
    REDIS_MAX_CONNECTIONS: int = int(os.getenv("REDIS_MAX_CONNECTIONS", "10"))
    REDIS_SOCKET_TIMEOUT: int = int(os.getenv("REDIS_SOCKET_TIMEOUT", "5"))

    # Redis Key Prefixes
    REDIS_DOCUMENT_PREFIX: str = "kb:doc:"
    REDIS_CHUNK_PREFIX: str = "kb:chunk:"
    REDIS_COLLECTION_PREFIX: str = "kb:collection:"
    REDIS_USER_DOCS_PREFIX: str = "kb:user_docs:"

    # Document Processing Configuration
    MAX_DOCUMENT_SIZE_MB: int = int(os.getenv("MAX_DOCUMENT_SIZE_MB", "10"))
    MAX_CHUNK_SIZE: int = int(os.getenv("MAX_CHUNK_SIZE", "4096"))
    DEFAULT_CHUNK_SIZE: int = int(os.getenv("DEFAULT_CHUNK_SIZE", "512"))
    DEFAULT_CHUNK_OVERLAP: int = int(os.getenv("DEFAULT_CHUNK_OVERLAP", "50"))
    MAX_CHUNKS_PER_DOCUMENT: int = int(os.getenv("MAX_CHUNKS_PER_DOCUMENT", "1000"))

    # Bulk Upload Configuration
    MAX_BULK_UPLOAD_SIZE: int = int(os.getenv("MAX_BULK_UPLOAD_SIZE", "100"))
    BULK_UPLOAD_BATCH_SIZE: int = int(os.getenv("BULK_UPLOAD_BATCH_SIZE", "10"))

    # Search Configuration
    DEFAULT_SEARCH_TOP_K: int = int(os.getenv("DEFAULT_SEARCH_TOP_K", "10"))
    MAX_SEARCH_TOP_K: int = int(os.getenv("MAX_SEARCH_TOP_K", "100"))
    DEFAULT_MIN_SCORE: float = float(os.getenv("DEFAULT_MIN_SCORE", "0.0"))

    # Integration Configuration (Mock in Week 1-7, Real in Week 8+)
    ENABLE_MOCK_CLIENTS: bool = os.getenv("ENABLE_MOCK_CLIENTS", "true").lower() == "true"

    # Vector Store Service (Port 8001)
    VECTOR_STORE_SERVICE_URL: str = os.getenv(
        "VECTOR_STORE_SERVICE_URL",
        "http://vector-store-service:8001"
    )
    VECTOR_STORE_COLLECTION_NAME: str = os.getenv("VECTOR_STORE_COLLECTION_NAME", "knowledge_base")
    VECTOR_STORE_DIM: int = int(os.getenv("VECTOR_STORE_DIM", "768"))  # Default embedding dimension

    # Embedding Service (Port 8002)
    EMBEDDING_SERVICE_URL: str = os.getenv(
        "EMBEDDING_SERVICE_URL",
        "http://embedding-service:8002"
    )
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-mpnet-base-v2")

    # Monitoring Configuration
    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "true").lower() == "true"
    METRICS_PORT: int = int(os.getenv("METRICS_PORT", "9016"))

    # Health Check Configuration
    HEALTH_CHECK_INTERVAL: int = int(os.getenv("HEALTH_CHECK_INTERVAL", "30"))

    @classmethod
    def get_redis_url(cls) -> str:
        """Construct Redis URL."""
        if cls.REDIS_PASSWORD:
            return f"redis://:{cls.REDIS_PASSWORD}@{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"
        return f"redis://{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"

    @classmethod
    def get_vector_store_url(cls) -> str:
        """Get Vector Store Service URL."""
        return cls.VECTOR_STORE_SERVICE_URL

    @classmethod
    def get_embedding_url(cls) -> str:
        """Get Embedding Service URL."""
        return cls.EMBEDDING_SERVICE_URL

    @classmethod
    def validate(cls) -> bool:
        """Validate configuration."""
        # Validate chunk sizes
        if cls.DEFAULT_CHUNK_SIZE > cls.MAX_CHUNK_SIZE:
            raise ValueError("DEFAULT_CHUNK_SIZE cannot exceed MAX_CHUNK_SIZE")

        if cls.DEFAULT_CHUNK_OVERLAP >= cls.DEFAULT_CHUNK_SIZE:
            raise ValueError("DEFAULT_CHUNK_OVERLAP must be less than DEFAULT_CHUNK_SIZE")

        # Validate search configuration
        if cls.DEFAULT_SEARCH_TOP_K > cls.MAX_SEARCH_TOP_K:
            raise ValueError("DEFAULT_SEARCH_TOP_K cannot exceed MAX_SEARCH_TOP_K")

        # Validate bulk upload
        if cls.BULK_UPLOAD_BATCH_SIZE > cls.MAX_BULK_UPLOAD_SIZE:
            raise ValueError("BULK_UPLOAD_BATCH_SIZE cannot exceed MAX_BULK_UPLOAD_SIZE")

        return True
