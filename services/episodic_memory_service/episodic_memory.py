"""
Episodic Memory Manager - Stores complete task execution trajectories.

Manages episodes including:
- Problem description
- Generated plan
- Execution trajectory
- Final outcome
- Metadata and embeddings for retrieval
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
# Import Protocol Buffer Episode schema
from shared.schemas.python.episode_pb2 import Episode, EpisodeFilter

logger = logging.getLogger(__name__)

class EpisodicMemory:
    """
    Episodic Memory Manager for storing and retrieving task execution episodes.

    Provides methods to:
    - Store complete episodes with automatic embedding
    - Search for similar past episodes
    - Filter episodes by metadata
    - Update and delete episodes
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

        logger.info("Episodic Memory initialized successfully")

    async def disconnect(self) -> None:
        """Close connection to Milvus."""
        logger.info("Disconnecting from Milvus")
        connections.disconnect(alias=self._connection_alias)

    async def _init_collection(self) -> None:
        """Initialize or load the episodes collection."""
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
            FieldSchema(name="problem_description", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="outcome_success", dtype=DataType.BOOL),
            FieldSchema(name="outcome_reward", dtype=DataType.FLOAT),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=256),
            FieldSchema(name="domain", dtype=DataType.VARCHAR, max_length=256),
            FieldSchema(name="created_at", dtype=DataType.INT64),
            FieldSchema(name="serialized_episode", dtype=DataType.VARCHAR, max_length=65535),
        ]

        schema = CollectionSchema(
            fields=fields,
            description="Episodic memory storage for task execution episodes"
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

    def _generate_embedding(self, episode: Episode) -> np.ndarray:
        """Generate embedding for an episode."""
        # Combine relevant text fields for embedding
        text_parts = [
            f"Problem: {episode.problem.description}",
            f"Category: {episode.problem.category}",
            f"Domain: {episode.problem.domain}",
            f"Outcome: {'Success' if episode.outcome.success else 'Failure'}",
        ]

        if episode.outcome.result:
            text_parts.append(f"Result: {episode.outcome.result}")

        text = " | ".join(text_parts)

        embedding = self.embedder.encode(text, convert_to_numpy=True)
        return embedding

    async def store_episode(
        self,
        episode: Episode,
    ) -> str:
        """
        Store an episode in episodic memory.

        Args:
            episode: Episode protocol buffer message

        Returns:
            Episode ID
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        # Generate ID if not provided
        if not episode.id:
            episode.id = str(uuid.uuid4())

        # Generate embedding
        embedding = self._generate_embedding(episode)

        # Serialize episode for storage
        serialized = episode.SerializeToString().hex()

        # Prepare entity
        entity = {
            "id": episode.id,
            "embedding": embedding.tolist(),
            "problem_description": episode.problem.description[:65535],
            "outcome_success": episode.outcome.success,
            "outcome_reward": episode.outcome.reward,
            "category": episode.problem.category[:256] if episode.problem.category else "",
            "domain": episode.problem.domain[:256] if episode.problem.domain else "",
            "created_at": int(episode.created_at.seconds) if episode.created_at.seconds else int(datetime.utcnow().timestamp()),
            "serialized_episode": serialized[:65535],
        }

        # Insert into Milvus
        self.collection.insert([entity])
        self.collection.flush()

        logger.info(f"Stored episode {episode.id}")
        return episode.id

    async def get_episode(
        self,
        episode_id: str,
    ) -> Optional[Episode]:
        """
        Retrieve an episode by ID.

        Args:
            episode_id: Episode ID

        Returns:
            Episode if found, None otherwise
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        expr = f'id == "{episode_id}"'
        results = self.collection.query(
            expr=expr,
            output_fields=["serialized_episode"],
        )

        if not results:
            return None

        # Deserialize episode
        serialized = results[0]["serialized_episode"]
        episode = Episode()
        episode.ParseFromString(bytes.fromhex(serialized))

        return episode

    async def search_episodes(
        self,
        query_text: Optional[str] = None,
        query_embedding: Optional[np.ndarray] = None,
        top_k: int = 10,
        filters: Optional[EpisodeFilter] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for similar episodes.

        Args:
            query_text: Text to search for (will be embedded)
            query_embedding: Pre-computed query embedding
            top_k: Number of results to return
            filters: Optional filters to apply

        Returns:
            List of search results with episodes and scores
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        # Generate embedding if text provided
        if query_text:
            query_embedding = self.embedder.encode(query_text, convert_to_numpy=True)
        elif query_embedding is None:
            raise ValueError("Must provide either query_text or query_embedding")

        # Build filter expression
        filter_expr = self._build_filter_expression(filters)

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
            output_fields=["id", "serialized_episode", "outcome_reward", "outcome_success"],
        )

        # Process results
        episodes = []
        for hits in results:
            for hit in hits:
                # Deserialize episode
                serialized = hit.entity.get("serialized_episode")
                episode = Episode()
                episode.ParseFromString(bytes.fromhex(serialized))

                episodes.append({
                    "episode": episode,
                    "score": hit.score,
                    "id": hit.id,
                })

        logger.info(f"Found {len(episodes)} episodes")
        return episodes

    def _build_filter_expression(self, filters: Optional[EpisodeFilter]) -> Optional[str]:
        """Build Milvus filter expression from EpisodeFilter."""
        if not filters:
            return None

        expressions = []

        # Success filter
        if filters.HasField("success_only") and filters.success_only:
            expressions.append("outcome_success == true")

        # Category filter
        if filters.categories:
            categories = ",".join([f'"{c}"' for c in filters.categories])
            expressions.append(f"category in [{categories}]")

        # Domain filter
        if filters.domains:
            domains = ",".join([f'"{d}"' for d in filters.domains])
            expressions.append(f"domain in [{domains}]")

        # Reward filter
        if filters.HasField("min_reward"):
            expressions.append(f"outcome_reward >= {filters.min_reward}")

        # Date filters
        if filters.HasField("created_after"):
            expressions.append(f"created_at >= {filters.created_after.seconds}")

        if filters.HasField("created_before"):
            expressions.append(f"created_at <= {filters.created_before.seconds}")

        if not expressions:
            return None

        return " && ".join(expressions)

    async def delete_episode(
        self,
        episode_id: str,
    ) -> bool:
        """
        Delete an episode.

        Args:
            episode_id: Episode ID

        Returns:
            True if deleted
        """
        if not self.collection:
            raise RuntimeError("Collection not initialized")

        expr = f'id == "{episode_id}"'
        self.collection.delete(expr)
        self.collection.flush()

        logger.info(f"Deleted episode {episode_id}")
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
            "total_episodes": self.collection.num_entities,
            "collection_name": self.config.collection.name,
            "dimension": self.config.collection.dimension,
        }

        # Get success rate
        try:
            success_results = self.collection.query(
                expr="outcome_success == true",
                output_fields=["id"],
            )
            stats["successful_episodes"] = len(success_results)
            stats["success_rate"] = len(success_results) / stats["total_episodes"] if stats["total_episodes"] > 0 else 0
        except Exception as e:
            logger.warning(f"Could not get success statistics: {e}")

        return stats
