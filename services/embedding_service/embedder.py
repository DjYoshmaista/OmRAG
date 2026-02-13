"""
Embedding generation using transformer models.

Supports multiple backends:
- PyTorch (default)
- ONNX Runtime (optimized)
- Zig-optimized post-processing
"""

import logging
from typing import List, Optional, Union
from functools import lru_cache
import hashlib

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from .config import ModelConfig, CacheConfig
from shared.utils.python.accelerator import resolve_device


logger = logging.getLogger(__name__)


class EmbeddingCache:
    """Simple LRU cache for embeddings."""

    def __init__(self, config: CacheConfig):
        self.config = config
        self.enabled = config.enabled
        self._cache = {}

    def _hash_text(self, text: str) -> str:
        """Generate hash for text."""
        return hashlib.sha256(text.encode()).hexdigest()

    def get(self, text: str) -> Optional[np.ndarray]:
        """Get embedding from cache."""
        if not self.enabled:
            return None

        key = self._hash_text(text)
        return self._cache.get(key)

    def put(self, text: str, embedding: np.ndarray) -> None:
        """Put embedding in cache."""
        if not self.enabled:
            return

        if len(self._cache) >= self.config.max_size:
            # Simple eviction: remove oldest (first) entry
            first_key = next(iter(self._cache))
            del self._cache[first_key]

        key = self._hash_text(text)
        self._cache[key] = embedding

    def clear(self) -> None:
        """Clear cache."""
        self._cache.clear()


class Embedder:
    """
    Text embedding generator.

    Provides methods to:
    - Load embedding models
    - Generate embeddings for text
    - Batch encoding
    - Caching for performance
    - Optional ONNX optimization
    """

    def __init__(
        self,
        model_config: ModelConfig,
        cache_config: Optional[CacheConfig] = None,
    ):
        self.config = model_config
        self.cache = EmbeddingCache(cache_config) if cache_config else None
        self.model = None
        self.device = resolve_device(model_config.device, logger=logger)

    def load_model(self) -> None:
        """Load the embedding model."""
        logger.info(f"Loading model: {self.config.name}")

        self.model = SentenceTransformer(self.config.name)
        self.model.to(self.device)

        logger.info(
            f"Model loaded successfully on device: {self.device}, "
            f"dimension: {self.config.dimension}"
        )

    def encode(
        self,
        texts: Union[str, List[str]],
        batch_size: Optional[int] = None,
        normalize: Optional[bool] = None,
    ) -> np.ndarray:
        """
        Generate embeddings for text(s).

        Args:
            texts: Single text or list of texts
            batch_size: Batch size (uses config default if None)
            normalize: Whether to normalize embeddings (uses config default if None)

        Returns:
            Array of embeddings (shape: [n, dim] or [dim] for single text)
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")

        # Convert single text to list
        is_single = isinstance(texts, str)
        if is_single:
            texts = [texts]

        # Check cache for single text
        if is_single and self.cache:
            cached = self.cache.get(texts[0])
            if cached is not None:
                logger.debug("Cache hit")
                return cached

        # Use config defaults if not specified
        if batch_size is None:
            batch_size = self.config.batch_size
        if normalize is None:
            normalize = self.config.normalize

        logger.debug(f"Encoding {len(texts)} texts")

        # Generate embeddings
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=normalize,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        # Cache single text embedding
        if is_single and self.cache:
            self.cache.put(texts[0], embeddings)

        return embeddings if not is_single else embeddings

    def encode_batch(
        self,
        texts: List[str],
        batch_size: Optional[int] = None,
    ) -> np.ndarray:
        """
        Batch encode multiple texts efficiently.

        Args:
            texts: List of texts to encode
            batch_size: Batch size for processing

        Returns:
            Array of embeddings (shape: [n, dim])
        """
        return self.encode(texts, batch_size=batch_size)

    def get_dimension(self) -> int:
        """Get embedding dimension."""
        if self.model is None:
            return self.config.dimension
        return self.model.get_sentence_embedding_dimension()

    def similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.

        Args:
            embedding1: First embedding
            embedding2: Second embedding

        Returns:
            Cosine similarity score
        """
        # TODO: Use Zig-optimized similarity computation
        dot_product = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))

    def batch_similarity(
        self,
        query: np.ndarray,
        candidates: np.ndarray,
    ) -> np.ndarray:
        """
        Calculate similarities between query and multiple candidates.

        Args:
            query: Query embedding (shape: [dim])
            candidates: Candidate embeddings (shape: [n, dim])

        Returns:
            Array of similarity scores (shape: [n])
        """
        # TODO: Use Zig-optimized batch similarity computation
        # Normalize embeddings if needed
        query_norm = query / np.linalg.norm(query)
        candidates_norm = candidates / np.linalg.norm(candidates, axis=1, keepdims=True)

        # Compute dot products (cosine similarity for normalized vectors)
        similarities = np.dot(candidates_norm, query_norm)

        return similarities


class ONNXEmbedder(Embedder):
    """
    ONNX-optimized embedder for faster inference.

    Uses ONNX Runtime for model execution.
    """

    def __init__(
        self,
        model_config: ModelConfig,
        cache_config: Optional[CacheConfig] = None,
    ):
        super().__init__(model_config, cache_config)
        self.onnx_session = None

    def load_model(self) -> None:
        """Load ONNX model."""
        # TODO: Implement ONNX model loading
        # For now, fall back to PyTorch
        logger.warning("ONNX support not yet implemented, using PyTorch")
        super().load_model()
