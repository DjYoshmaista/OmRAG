"""
Mock integration clients for Knowledge Base Service.

⚠ MOCK - These clients simulate Vector Store and Embedding Service interactions.
Will be replaced with real HTTP implementations in Week 8.

✓ FUNCTIONAL - Mock clients for development and testing (Week 1-7)
"""
import structlog
from typing import List, Dict, Any, Optional
import numpy as np

logger = structlog.get_logger()


class MockVectorStoreClient:
    """
    ⚠ MOCK - Will call Vector Store Service (port 8001)

    Real implementation (Week 8):
    - POST http://vector-store-service:8001/api/v1/collections/{collection}/vectors/insert
    - POST http://vector-store-service:8001/api/v1/collections/{collection}/vectors/search
    - DELETE http://vector-store-service:8001/api/v1/collections/{collection}/vectors/delete

    Mock behavior:
    - Logs warning on initialization
    - Returns success for insert/delete operations
    - Returns dummy search results with random scores
    - Simulates vector similarity with random values
    """

    def __init__(self, base_url: str, collection_name: str, vector_dim: int = 768):
        """
        Initialize mock vector store client.

        Args:
            base_url: Vector Store Service URL (unused in mock)
            collection_name: Collection/namespace name
            vector_dim: Vector dimension
        """
        self.base_url = base_url
        self.collection_name = collection_name
        self.vector_dim = vector_dim

        logger.warning(
            "using_mock_client",
            client="VectorStoreClient",
            type="mock",
            message="⚠ MOCK: Replace with real HTTP client in Week 8",
            base_url=base_url,
            collection=collection_name
        )

    async def insert_vectors(
        self,
        vectors: List[List[float]],
        ids: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        ⚠ MOCK - Insert vectors into collection.

        Args:
            vectors: List of embedding vectors
            ids: List of chunk IDs
            metadata: Optional metadata for each vector

        Returns:
            Insert operation result
        """
        logger.info(
            "mock_insert_vectors",
            type="mock",
            collection=self.collection_name,
            vector_count=len(vectors),
            message="⚠ MOCK: Simulating vector insertion"
        )

        return {
            "success": True,
            "inserted_count": len(vectors),
            "collection": self.collection_name,
            "mock": True
        }

    async def search_vectors(
        self,
        query_vector: List[float],
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None,
        min_score: float = 0.0
    ) -> List[Dict[str, Any]]:
        """
        ⚠ MOCK - Search for similar vectors.

        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filters: Optional metadata filters
            min_score: Minimum similarity score

        Returns:
            List of search results with ids and scores
        """
        logger.info(
            "mock_search_vectors",
            type="mock",
            collection=self.collection_name,
            top_k=top_k,
            message="⚠ MOCK: Returning dummy search results"
        )

        # Generate random search results
        results = []
        for i in range(min(top_k, 5)):  # Return up to 5 dummy results
            score = float(np.random.uniform(min_score, 1.0))
            results.append({
                "id": f"mock_chunk_{i}",
                "score": score,
                "metadata": {"mock": True, "index": i}
            })

        # Sort by score descending
        results.sort(key=lambda x: x["score"], reverse=True)

        return results

    async def delete_vectors(self, ids: List[str]) -> Dict[str, Any]:
        """
        ⚠ MOCK - Delete vectors by IDs.

        Args:
            ids: List of chunk IDs to delete

        Returns:
            Delete operation result
        """
        logger.info(
            "mock_delete_vectors",
            type="mock",
            collection=self.collection_name,
            id_count=len(ids),
            message="⚠ MOCK: Simulating vector deletion"
        )

        return {
            "success": True,
            "deleted_count": len(ids),
            "collection": self.collection_name,
            "mock": True
        }

    async def create_collection(self) -> Dict[str, Any]:
        """
        ⚠ MOCK - Create collection if it doesn't exist.

        Returns:
            Collection creation result
        """
        logger.info(
            "mock_create_collection",
            type="mock",
            collection=self.collection_name,
            message="⚠ MOCK: Simulating collection creation"
        )

        return {
            "success": True,
            "collection": self.collection_name,
            "created": True,
            "mock": True
        }

    async def close(self):
        """Close client connections."""
        logger.debug("mock_close", client="VectorStoreClient", message="⚠ MOCK: No connections to close")


class MockEmbeddingClient:
    """
    ⚠ MOCK - Will call Embedding Service (port 8002)

    Real implementation (Week 8):
    - POST http://embedding-service:8002/api/v1/embeddings/encode
    - POST http://embedding-service:8002/api/v1/embeddings/encode_batch

    Mock behavior:
    - Logs warning on initialization
    - Returns random normalized vectors with correct dimensions
    - Simulates batch encoding
    """

    def __init__(self, base_url: str, model_name: str = "sentence-transformers/all-mpnet-base-v2", vector_dim: int = 768):
        """
        Initialize mock embedding client.

        Args:
            base_url: Embedding Service URL (unused in mock)
            model_name: Embedding model name
            vector_dim: Output vector dimension
        """
        self.base_url = base_url
        self.model_name = model_name
        self.vector_dim = vector_dim

        logger.warning(
            "using_mock_client",
            client="EmbeddingClient",
            type="mock",
            message="⚠ MOCK: Replace with real HTTP client in Week 8",
            base_url=base_url,
            model=model_name
        )

    async def encode(self, text: str) -> List[float]:
        """
        ⚠ MOCK - Encode a single text into an embedding vector.

        Args:
            text: Input text

        Returns:
            Normalized embedding vector
        """
        logger.info(
            "mock_encode",
            type="mock",
            text_length=len(text),
            vector_dim=self.vector_dim,
            message="⚠ MOCK: Returning random normalized vector"
        )

        # Generate random vector and normalize
        vector = np.random.randn(self.vector_dim)
        vector = vector / np.linalg.norm(vector)

        return vector.tolist()

    async def encode_batch(self, texts: List[str]) -> List[List[float]]:
        """
        ⚠ MOCK - Encode multiple texts into embedding vectors.

        Args:
            texts: List of input texts

        Returns:
            List of normalized embedding vectors
        """
        logger.info(
            "mock_encode_batch",
            type="mock",
            batch_size=len(texts),
            vector_dim=self.vector_dim,
            message="⚠ MOCK: Returning random normalized vectors"
        )

        # Generate random vectors and normalize
        vectors = []
        for _ in texts:
            vector = np.random.randn(self.vector_dim)
            vector = vector / np.linalg.norm(vector)
            vectors.append(vector.tolist())

        return vectors

    async def close(self):
        """Close client connections."""
        logger.debug("mock_close", client="EmbeddingClient", message="⚠ MOCK: No connections to close")
