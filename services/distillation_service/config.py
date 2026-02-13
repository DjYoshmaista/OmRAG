"""
Distillation Service Configuration

Manages configuration for retrieval ranking and optimization.
"""

from typing import Literal, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class BM25Config(BaseSettings):
    """BM25 algorithm configuration."""

    model_config = SettingsConfigDict(
        env_prefix="DISTILLATION_BM25__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    k1: float = Field(default=1.5, description="Term frequency saturation parameter")
    b: float = Field(default=0.75, description="Length normalization parameter")
    epsilon: float = Field(default=0.25, description="IDF floor value")


class RankingConfig(BaseSettings):
    """Ranking algorithm configuration."""

    model_config = SettingsConfigDict(
        env_prefix="DISTILLATION_RANKING__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    algorithm: Literal["bm25", "cosine", "hybrid", "learned"] = Field(
        default="hybrid",
        description="Primary ranking algorithm"
    )

    # Hybrid weighting
    cosine_weight: float = Field(default=0.6, description="Weight for cosine similarity")
    bm25_weight: float = Field(default=0.4, description="Weight for BM25 score")

    # Normalization
    normalize_scores: bool = Field(default=True, description="Normalize scores to [0, 1]")


class RerankingConfig(BaseSettings):
    """Reranking configuration."""

    model_config = SettingsConfigDict(
        env_prefix="DISTILLATION_RERANKING__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    enabled: bool = Field(default=True, description="Enable reranking")
    model_name: str = Field(
        default="cross-encoder/ms-marco-MiniLM-L-6-v2",
        description="Cross-encoder model for reranking"
    )
    top_k_for_rerank: int = Field(
        default=100,
        description="Number of candidates to rerank"
    )
    batch_size: int = Field(default=32, description="Reranking batch size")
    device: str = Field(default="cpu", description="Device for reranking (cpu/cuda/xpu)")


class LearningToRankConfig(BaseSettings):
    """Learning-to-rank configuration."""

    model_config = SettingsConfigDict(
        env_prefix="DISTILLATION_LTR__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    enabled: bool = Field(default=False, description="Enable learned ranking")
    model_type: Literal["lambdamart", "ranknet", "neural"] = Field(
        default="lambdamart",
        description="Learning-to-rank model type"
    )
    model_path: Optional[str] = Field(
        default=None,
        description="Path to trained model"
    )
    features: list[str] = Field(
        default_factory=lambda: [
            "cosine_similarity",
            "bm25_score",
            "query_length",
            "doc_length",
            "term_overlap"
        ],
        description="Feature list for ranking"
    )


class MemoryServiceConfig(BaseSettings):
    """Memory service endpoints."""

    model_config = SettingsConfigDict(
        env_prefix="DISTILLATION_MEMORY__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    episodic_memory_url: str = Field(default="http://localhost:8004")
    semantic_memory_url: str = Field(default="http://localhost:8005")
    vector_store_url: str = Field(default="http://localhost:8002")
    embedding_url: str = Field(default="http://localhost:8001")
    caching_url: str = Field(default="http://localhost:8006")


class ServiceConfig(BaseSettings):
    """Main service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="DISTILLATION_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8009)
    log_level: str = Field(default="INFO")

    # Sub-configurations
    bm25: BM25Config = Field(default_factory=BM25Config)
    ranking: RankingConfig = Field(default_factory=RankingConfig)
    reranking: RerankingConfig = Field(default_factory=RerankingConfig)
    ltr: LearningToRankConfig = Field(default_factory=LearningToRankConfig)
    memory_services: MemoryServiceConfig = Field(default_factory=MemoryServiceConfig)


def load_config() -> ServiceConfig:
    """Load configuration from environment."""
    return ServiceConfig()
