"""
Semantic Memory Manager - Stores abstracted principles and patterns.

Manages principles derived from episodic memory including:
- General strategies and patterns
- Domain-specific knowledge
- Success/failure heuristics
- Tool usage patterns
- Abstracted best practices
"""

import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

import numpy as np
from pymilvus import (
    connections,
    Collection,
    CollectionSchema,
    FieldSchema,
    DataType,
    utility,
)
from sentence_transformers import SentenceTransformer

from .config import ServiceConfig
from shared.utils.python.accelerator import resolve_device

# Import Protocol Buffer Principle schema
from shared.schemas.python.principle_pb2 import Principle


logger = logging.getLogger(__name__)


class SemanticMemory:
    """
    Semantic Memory Manager for storing and retrieving abstracted principles.

    Provides methods to:
    - Store principles with automatic embedding
    - Search for relevant principles
    - Filter by domain, category, confidence
    - Update and delete principles
    - Get statistics
    """

    def __init__(self, config: ServiceConfig):
        self.config = config
        self._connection_alias = "default"
        self.collection: Optional[Collection] = None
        self.embedder: Optional[SentenceTransformer] = None

    async def connect(self) -> None:
        """Establish connection to Milvus and initialize collection."""
        logger.info(f"Connecting to Milvus at {self.config.milvus.host}:{self.config.milvus.port}")

        connections.connect(
            alias=self._connection_alias,
            host=self.config.milvus.host,
            port=self.config.milvus.port,
            user=self.config.milvus.user or "",
            password=self.config.milvus.password or "",
            timeout=self.config.milvus.timeout,
        )

        logger.info("Connected to Milvus, initializing collection")
        await self._init_collection()

        logger.info("Loading embedding model")
        self.embedder = SentenceTransformer(self.config.embedding.model_name)
        device = resolve_device(self.config.embedding.device, logger=logger)
        self.embedder.to(device)

        logger.info("Semantic Memory initialized successfully")

    async def disconnect(self) -> None:
        """Close connection to Milvus."""
        logger.info("Disconnecting from Milvus")
        connections.disconnect(alias=self._connection_alias)

    async def _init_collection(self) -> None:
        """Initialize or load the principles collection."""
        collection_name = self.config.collection.name

        if utility.has_collection(collection_name):
            logger.info(f"Collection {collection_name} exists, loading")
            self.collection = Collection(collection_name)
            self.collection.load()
            return

        # Create new collection
        logger.info(f"Creating collection {collection_name}")

        fields = [
            FieldSchema(name="id", dtype=DataType.VARCHAR, is_primary=True, max_length=256),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.config.collection.dimension),
            FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=512),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=256),
            FieldSchema(name="domain", dtype=DataType.VARCHAR, max_length=256),
            FieldSchema(name="confidence", dtype=DataType.FLOAT),
            FieldSchema(name="usage_count", dtype=DataType.INT64),
            FieldSchema(name="created_at", dtype=DataType.INT64),
            FieldSchema(name="serialized_principle", dtype=DataType.VARCHAR, max_length=65535),
        ]

        schema = CollectionSchema(
            fields=fields,
            description="Semantic memory storage for abstracted principles"
        )

        self.collection = Collection(name=collection_name, schema=schema)

        # Create index on embedding field
        index_params = {
            "metric_type": self.config.collection.metric_type,
            "index_type": self.config.collection.index_type,
            "params": {"nlist": 128},
        }
        self.collection.create_index(field_name="embedding", index_params=index_params)
        self.collection.load()

        logger.info(f"Collection {collection_name} created and loaded")

    def _generate_embedding(self, principle: Principle) -> np.ndarray:
        """Generate embedding for a principle."""
        # Combine relevant text fields for embedding
        text_parts = [
            f"Title: {principle.title}",
            f"Description: {principle.description}",
            f"Category: {principle.category}",
            f"Domain: {principle.domain}",
        ]

        if principle.conditions:
            text_parts.append(f"Conditions: {', '.join(principle.conditions)}")

        if principle.actions:
            text_parts.append(f"Actions: {', '.join(principle.actions)}")

        text = " | ".join(text_parts)

        embedding = self.embedder.encode(text, convert_to_numpy=True)
        return embedding

    async def store_principle(
        self,
        principle: Principle,
    ) -> str:
        """
        Store a principle in semantic memory.

        Args:
            principle: Principle protocol buffer message

        Returns:
            Principle ID
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        # Generate ID if not provided
        if not principle.id:
            principle.id = str(uuid.uuid4())

        # Generate embedding
        embedding = self._generate_embedding(principle)

        # Serialize principle for storage
        serialized = principle.SerializeToString().hex()

        # Prepare entity
        entity = {
            "id": principle.id,
            "embedding": embedding.tolist(),
            "title": principle.title[:512],
            "category": principle.category[:256] if principle.category else "",
            "domain": principle.domain[:256] if principle.domain else "",
            "confidence": principle.confidence,
            "usage_count": principle.usage_count,
            "created_at": int(principle.created_at.seconds) if principle.created_at.seconds else int(datetime.utcnow().timestamp()),
            "serialized_principle": serialized[:65535],
        }

        # Insert into Milvus
        self.collection.insert([entity])
        self.collection.flush()

        logger.info(f"Stored principle {principle.id}: {principle.title}")
        return principle.id

    async def get_principle(
        self,
        principle_id: str,
    ) -> Optional[Principle]:
        """
        Retrieve a principle by ID.

        Args:
            principle_id: Principle ID

        Returns:
            Principle if found, None otherwise
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        expr = f'id == "{principle_id}"'
        results = self.collection.query(
            expr=expr,
            output_fields=["serialized_principle"],
        )

        if not results:
            return None

        # Deserialize principle
        serialized = results[0]["serialized_principle"]
        principle = Principle()
        principle.ParseFromString(bytes.fromhex(serialized))

        return principle

    async def search_principles(
        self,
        query_text: Optional[str] = None,
        query_embedding: Optional[np.ndarray] = None,
        top_k: int = 5,
        domain: Optional[str] = None,
        category: Optional[str] = None,
        min_confidence: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant principles.

        Args:
            query_text: Text to search for (will be embedded)
            query_embedding: Pre-computed query embedding
            top_k: Number of results to return
            domain: Filter by domain
            category: Filter by category
            min_confidence: Minimum confidence threshold

        Returns:
            List of search results with principles and scores
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        # Generate embedding if text provided
        if query_text:
            query_embedding = self.embedder.encode(query_text, convert_to_numpy=True)
        elif query_embedding is None:
            raise ValueError("Must provide either query_text or query_embedding")

        # Build filter expression
        filter_expr = self._build_filter_expression(domain, category, min_confidence)

        # Search parameters
        search_params = {
            "metric_type": self.config.collection.metric_type,
            "params": {"nprobe": 10},
        }

        # Perform search
        results = self.collection.search(
            data=[query_embedding.tolist()],
            anns_field="embedding",
            param=search_params,
            limit=min(top_k, self.config.max_top_k),
            expr=filter_expr,
            output_fields=["id", "serialized_principle", "confidence", "usage_count"],
        )

        # Process results
        principles = []
        for hits in results:
            for hit in hits:
                # Deserialize principle
                serialized = hit.entity.get("serialized_principle")
                principle = Principle()
                principle.ParseFromString(bytes.fromhex(serialized))

                principles.append({
                    "principle": principle,
                    "score": hit.score,
                    "id": hit.id,
                })

        logger.info(f"Found {len(principles)} principles")
        return principles

    def _build_filter_expression(
        self,
        domain: Optional[str] = None,
        category: Optional[str] = None,
        min_confidence: Optional[float] = None,
    ) -> Optional[str]:
        """Build Milvus filter expression."""
        expressions = []

        if domain:
            expressions.append(f'domain == "{domain}"')

        if category:
            expressions.append(f'category == "{category}"')

        if min_confidence is not None:
            expressions.append(f"confidence >= {min_confidence}")

        if not expressions:
            return None

        return " && ".join(expressions)

    async def update_usage(
        self,
        principle_id: str,
    ) -> bool:
        """
        Increment usage count for a principle.

        Args:
            principle_id: Principle ID

        Returns:
            True if updated
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        # Get current principle
        principle = await self.get_principle(principle_id)
        if not principle:
            return False

        # Increment usage count
        principle.usage_count += 1

        # Re-store (Milvus doesn't support in-place updates)
        await self.delete_principle(principle_id)
        await self.store_principle(principle)

        logger.info(f"Updated usage count for principle {principle_id}")
        return True

    async def delete_principle(
        self,
        principle_id: str,
    ) -> bool:
        """
        Delete a principle.

        Args:
            principle_id: Principle ID

        Returns:
            True if deleted
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        expr = f'id == "{principle_id}"'
        self.collection.delete(expr)
        self.collection.flush()

        logger.info(f"Deleted principle {principle_id}")
        return True

    async def get_statistics(self) -> Dict[str, Any]:
        """
        Get collection statistics.

        Returns:
            Dictionary with statistics
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        stats = {
            "total_principles": self.collection.num_entities,
            "collection_name": self.config.collection.name,
            "dimension": self.config.collection.dimension,
        }

        # Get average confidence
        try:
            results = self.collection.query(
                expr="confidence >= 0.0",
                output_fields=["confidence"],
                limit=10000,
            )
            if results:
                confidences = [r["confidence"] for r in results]
                stats["average_confidence"] = sum(confidences) / len(confidences)
                stats["max_confidence"] = max(confidences)
                stats["min_confidence"] = min(confidences)
        except Exception as e:
            logger.warning(f"Could not get confidence statistics: {e}")

        return stats

    async def list_by_domain(self, domain: str, limit: int = 100) -> List[Principle]:
        """
        List all principles for a domain.

        Args:
            domain: Domain name
            limit: Maximum number to return

        Returns:
            List of principles
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        expr = f'domain == "{domain}"'
        results = self.collection.query(
            expr=expr,
            output_fields=["serialized_principle"],
            limit=limit,
        )

        principles = []
        for result in results:
            serialized = result["serialized_principle"]
            principle = Principle()
            principle.ParseFromString(bytes.fromhex(serialized))
            principles.append(principle)

        return principles
