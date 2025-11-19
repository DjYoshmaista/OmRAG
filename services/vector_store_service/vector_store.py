"""
Vector Store Service - Milvus Integration

Provides high-level interface for vector storage and retrieval using Milvus.
Integrates with Zig-optimized vector operations for performance-critical tasks.
"""

import logging
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass

import numpy as np
from pymilvus import (
    connections,
    Collection,
    CollectionSchema,
    FieldSchema,
    DataType,
    utility,
)

from .config import MilvusConfig


logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """Vector similarity search result."""
    id: str
    score: float
    vector: Optional[np.ndarray] = None
    metadata: Optional[Dict[str, Any]] = None


class VectorStore:
    """
    Vector Store Manager for Milvus.

    Provides methods to:
    - Create and manage collections
    - Insert vectors with metadata
    - Perform similarity searches
    - Update and delete vectors
    - Batch operations
    """

    def __init__(self, config: MilvusConfig):
        self.config = config
        self._connection_alias = "default"
        self._collections: Dict[str, Collection] = {}

    async def connect(self) -> None:
        """Establish connection to Milvus."""
        logger.info(f"Connecting to Milvus at {self.config.host}:{self.config.port}")

        connections.connect(
            alias=self._connection_alias,
            host=self.config.host,
            port=self.config.port,
            user=self.config.user or "",
            password=self.config.password or "",
            timeout=self.config.timeout,
        )

        logger.info("Successfully connected to Milvus")

    async def disconnect(self) -> None:
        """Close connection to Milvus."""
        logger.info("Disconnecting from Milvus")
        connections.disconnect(alias=self._connection_alias)

    def create_collection(
        self,
        collection_name: str,
        dimension: int,
        metric_type: str = "COSINE",
        index_type: str = "IVF_FLAT",
        index_params: Optional[Dict[str, Any]] = None,
    ) -> Collection:
        """
        Create a new vector collection.

        Args:
            collection_name: Name of the collection
            dimension: Vector dimension
            metric_type: Distance metric (COSINE, L2, IP)
            index_type: Index type (IVF_FLAT, HNSW, etc.)
            index_params: Additional index parameters

        Returns:
            Created Collection object
        """
        if utility.has_collection(collection_name):
            logger.warning(f"Collection {collection_name} already exists")
            collection = Collection(collection_name)
            self._collections[collection_name] = collection
            return collection

        # Define schema
        fields = [
            FieldSchema(name="id", dtype=DataType.VARCHAR, is_primary=True, max_length=256),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=dimension),
            FieldSchema(name="metadata", dtype=DataType.JSON),
        ]
        schema = CollectionSchema(fields=fields, description=f"Collection for {collection_name}")

        # Create collection
        logger.info(f"Creating collection {collection_name} with dimension {dimension}")
        collection = Collection(name=collection_name, schema=schema)

        # Create index
        default_index_params = {
            "metric_type": metric_type,
            "index_type": index_type,
            "params": {"nlist": 128} if index_type == "IVF_FLAT" else {},
        }
        if index_params:
            default_index_params.update(index_params)

        collection.create_index(field_name="vector", index_params=default_index_params)
        collection.load()

        self._collections[collection_name] = collection
        logger.info(f"Collection {collection_name} created successfully")

        return collection

    async def insert(
        self,
        collection_name: str,
        vectors: np.ndarray,
        ids: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
    ) -> List[str]:
        """
        Insert vectors into a collection.

        Args:
            collection_name: Name of the collection
            vectors: Array of vectors to insert (shape: [n, dim])
            ids: List of unique IDs for vectors
            metadata: Optional metadata for each vector

        Returns:
            List of inserted IDs
        """
        if collection_name not in self._collections:
            raise ValueError(f"Collection {collection_name} not found")

        collection = self._collections[collection_name]

        if metadata is None:
            metadata = [{} for _ in range(len(ids))]

        entities = [
            ids,
            vectors.tolist(),
            metadata,
        ]

        logger.debug(f"Inserting {len(ids)} vectors into {collection_name}")
        collection.insert(entities)
        collection.flush()

        logger.info(f"Inserted {len(ids)} vectors into {collection_name}")
        return ids

    async def search(
        self,
        collection_name: str,
        query_vectors: np.ndarray,
        top_k: int = 10,
        filters: Optional[str] = None,
        output_fields: Optional[List[str]] = None,
    ) -> List[List[SearchResult]]:
        """
        Perform similarity search.

        Args:
            collection_name: Name of the collection
            query_vectors: Query vectors (shape: [n, dim])
            top_k: Number of results to return
            filters: Optional filter expression
            output_fields: Fields to include in results

        Returns:
            List of search results for each query vector
        """
        if collection_name not in self._collections:
            raise ValueError(f"Collection {collection_name} not found")

        collection = self._collections[collection_name]

        search_params = {"metric_type": "COSINE", "params": {"nprobe": 10}}

        if output_fields is None:
            output_fields = ["metadata"]

        logger.debug(f"Searching {collection_name} with {len(query_vectors)} queries")

        results = collection.search(
            data=query_vectors.tolist(),
            anns_field="vector",
            param=search_params,
            limit=top_k,
            expr=filters,
            output_fields=output_fields,
        )

        # Convert to SearchResult objects
        all_results = []
        for hits in results:
            search_results = []
            for hit in hits:
                result = SearchResult(
                    id=hit.id,
                    score=hit.score,
                    metadata=hit.entity.get("metadata") if hasattr(hit, "entity") else None,
                )
                search_results.append(result)
            all_results.append(search_results)

        logger.info(f"Search completed, found {len(all_results)} result sets")
        return all_results

    async def delete(
        self,
        collection_name: str,
        ids: List[str],
    ) -> int:
        """
        Delete vectors by IDs.

        Args:
            collection_name: Name of the collection
            ids: List of IDs to delete

        Returns:
            Number of vectors deleted
        """
        if collection_name not in self._collections:
            raise ValueError(f"Collection {collection_name} not found")

        collection = self._collections[collection_name]

        expr = f"id in {ids}"
        logger.debug(f"Deleting vectors from {collection_name}: {expr}")

        collection.delete(expr)
        collection.flush()

        logger.info(f"Deleted {len(ids)} vectors from {collection_name}")
        return len(ids)

    async def get_stats(self, collection_name: str) -> Dict[str, Any]:
        """
        Get collection statistics.

        Args:
            collection_name: Name of the collection

        Returns:
            Dictionary with collection stats
        """
        if collection_name not in self._collections:
            raise ValueError(f"Collection {collection_name} not found")

        collection = self._collections[collection_name]

        stats = {
            "name": collection_name,
            "num_entities": collection.num_entities,
            "schema": str(collection.schema),
        }

        return stats

    def list_collections(self) -> List[str]:
        """List all collections."""
        return utility.list_collections()

    async def drop_collection(self, collection_name: str) -> None:
        """Drop a collection."""
        if collection_name in self._collections:
            del self._collections[collection_name]

        utility.drop_collection(collection_name)
        logger.info(f"Dropped collection {collection_name}")
