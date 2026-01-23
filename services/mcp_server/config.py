"""
Configuration for OmRAG MCP Server.

Environment variables:
- MCP_SERVER_NAME: Server name (default: omrag)
- MCP_SERVER_VERSION: Server version (default: 1.0.0)
- OMRAG_API_URL: Base URL for OmRAG services (default: http://localhost:8080)
- OMRAG_AUTH_TOKEN: Authentication token for OmRAG services
- OMRAG_KB_SERVICE_URL: Knowledge Base Service URL (default: http://localhost:8016)
- OMRAG_EPISODIC_SERVICE_URL: Episodic Memory Service URL (default: http://localhost:8004)
- OMRAG_SEMANTIC_SERVICE_URL: Semantic Memory Service URL (default: http://localhost:8005)
- OMRAG_PLANNER_SERVICE_URL: Meta-Planner Service URL (default: http://localhost:8010)
- OMRAG_EMBEDDING_SERVICE_URL: Embedding Service URL (default: http://localhost:8002)
- MCP_LOG_LEVEL: Logging level (default: INFO)
"""

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ServiceURLs:
    """URLs for OmRAG services."""

    knowledge_base: str = "http://localhost:8016"
    episodic_memory: str = "http://localhost:8004"
    semantic_memory: str = "http://localhost:8005"
    meta_planner: str = "http://localhost:8010"
    embedding: str = "http://localhost:8002"
    auth: str = "http://localhost:8013"
    vector_store: str = "http://localhost:8001"


@dataclass
class MCPServerConfig:
    """MCP Server configuration."""

    # Server identity
    name: str = "omrag"
    version: str = "1.0.0"

    # Authentication
    auth_token: Optional[str] = None

    # Service URLs
    services: ServiceURLs = field(default_factory=ServiceURLs)

    # Logging
    log_level: str = "INFO"

    # Timeouts (seconds)
    request_timeout: float = 30.0
    connect_timeout: float = 10.0

    # Default search parameters
    default_top_k: int = 5
    default_min_score: float = 0.5

    @classmethod
    def from_env(cls) -> "MCPServerConfig":
        """Load configuration from environment variables."""
        services = ServiceURLs(
            knowledge_base=os.getenv("OMRAG_KB_SERVICE_URL", "http://localhost:8016"),
            episodic_memory=os.getenv(
                "OMRAG_EPISODIC_SERVICE_URL", "http://localhost:8004"
            ),
            semantic_memory=os.getenv(
                "OMRAG_SEMANTIC_SERVICE_URL", "http://localhost:8005"
            ),
            meta_planner=os.getenv(
                "OMRAG_PLANNER_SERVICE_URL", "http://localhost:8010"
            ),
            embedding=os.getenv("OMRAG_EMBEDDING_SERVICE_URL", "http://localhost:8002"),
            auth=os.getenv("OMRAG_AUTH_SERVICE_URL", "http://localhost:8013"),
            vector_store=os.getenv("OMRAG_VECTOR_SERVICE_URL", "http://localhost:8001"),
        )

        return cls(
            name=os.getenv("MCP_SERVER_NAME", "omrag"),
            version=os.getenv("MCP_SERVER_VERSION", "1.0.0"),
            auth_token=os.getenv("OMRAG_AUTH_TOKEN"),
            services=services,
            log_level=os.getenv("MCP_LOG_LEVEL", "INFO"),
            request_timeout=float(os.getenv("MCP_REQUEST_TIMEOUT", "30.0")),
            connect_timeout=float(os.getenv("MCP_CONNECT_TIMEOUT", "10.0")),
            default_top_k=int(os.getenv("MCP_DEFAULT_TOP_K", "5")),
            default_min_score=float(os.getenv("MCP_DEFAULT_MIN_SCORE", "0.5")),
        )


# Global config instance
config = MCPServerConfig.from_env()
