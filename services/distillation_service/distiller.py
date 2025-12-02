"""
Main distillation orchestrator for retrieval ranking.

Coordinates ranking algorithms and reranking for optimal retrieval.
"""
from typing import List, Dict, Any, Optional
import httpx
import structlog
import asyncio
from config import ServiceConfig
from rankers import (
    BM25Ranker,
    CosineRanker,
    HybridRanker,
    CrossEncoderReranker,
    FeatureExtractor
)

logger = structlog.get_logger()

class Distiller:
    """
    Main distillation orchestrator.

    Coordinates retrieval, ranking, and reranking for optimal results.
    """

    def __init__(self, config: ServiceConfig):
        self.config = config
        self.http_client = httpx.AsyncClient(timeout=30.0)
        self.retry_attempts = 3
        self.retry_backoff_seconds = 0.2

        # Initialize rankers
        self.bm25_ranker = BM25Ranker(config.bm25)
        self.cosine_ranker = CosineRanker()
        self.hybrid_ranker = HybridRanker(config.ranking)
        self.hybrid_ranker.set_bm25_ranker(self.bm25_ranker)

        # Initialize reranker if enabled
        self.reranker = None
        if config.reranking.enabled:
            self.reranker = CrossEncoderReranker(config.reranking)

        self.corpus_fitted = False

    async def close(self):
        """Cleanup resources."""
        await self.http_client.aclose()

    async def fit_corpus(self, documents: List[Dict[str, Any]]):
        """
        Fit BM25 on document corpus.

        Args:
            documents: List of documents with 'id' and 'text' fields
        """
        logger.info("Fitting BM25 on corpus", doc_count=len(documents))

        self.bm25_ranker.fit(documents)
        self.corpus_fitted = True

        logger.info("BM25 corpus fitted", corpus_size=self.bm25_ranker.corpus_size)

    async def rank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        query_embedding: Optional[List[float]] = None,
        algorithm: Optional[str] = None,
        top_k: int = 10,
        rerank: bool = True
    ) -> Dict[str, Any]:
        """
        Rank documents for query.

        Args:
            query: Query text
            documents: Candidate documents
            query_embedding: Query embedding (optional, will fetch if needed)
            algorithm: Ranking algorithm (bm25, cosine, hybrid, or None for config default)
            top_k: Number of results to return
            rerank: Whether to apply reranking

        Returns:
            Dict with ranked results and metadata
        """
        algorithm = algorithm or self.config.ranking.algorithm

        # Get query embedding if needed
        if algorithm in ["cosine", "hybrid"] and not query_embedding:
            query_embedding = await self._get_query_embedding(query)

        # Initial ranking
        if algorithm == "bm25":
            if not self.corpus_fitted:
                logger.warning("BM25 not fitted, fitting on provided documents")
                await self.fit_corpus(documents)

            ranked = self.bm25_ranker.rank(query, documents, top_k=top_k * 2)

        elif algorithm == "cosine":
            ranked = self.cosine_ranker.rank(query_embedding, documents, top_k=top_k * 2)

        elif algorithm == "hybrid":
            if not self.corpus_fitted:
                logger.warning("BM25 not fitted, fitting on provided documents")
                await self.fit_corpus(documents)

            ranked = self.hybrid_ranker.rank(
                query, query_embedding, documents, top_k=top_k * 2
            )

        else:
            raise ValueError(f"Unknown ranking algorithm: {algorithm}")

        # Reranking
        if rerank and self.reranker and self.config.reranking.enabled:
            logger.info("Applying cross-encoder reranking")
            ranked = await self.reranker.rerank(query, ranked, top_k=top_k)
        else:
            # Just take top_k
            ranked = ranked[:top_k]

        # Format results
        results = []
        for doc, score in ranked:
            results.append({
                "document": doc,
                "score": float(score),
                "id": doc.get("id")
            })

        return {
            "query": query,
            "algorithm": algorithm,
            "reranked": rerank and self.reranker is not None,
            "results": results,
            "count": len(results)
        }

    async def retrieve_and_rank(
        self,
        query: str,
        collection: str,
        algorithm: Optional[str] = None,
        top_k: int = 10,
        rerank: bool = True,
        filter_dict: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Retrieve documents from memory services and rank them.

        Args:
            query: Query text
            collection: Collection to search (episodic/semantic)
            algorithm: Ranking algorithm
            top_k: Number of results
            rerank: Apply reranking
            filter_dict: Filters for retrieval

        Returns:
            Ranked results
        """
        # Get query embedding
        query_embedding = await self._get_query_embedding(query)

        # Retrieve candidates from memory service
        if collection == "episodic":
            documents = await self._retrieve_from_episodic(
                query_embedding, top_k * 5, filter_dict
            )
        elif collection == "semantic":
            documents = await self._retrieve_from_semantic(
                query_embedding, top_k * 5, filter_dict
            )
        else:
            raise ValueError(f"Unknown collection: {collection}")

        # Rank retrieved documents
        return await self.rank(
            query=query,
            documents=documents,
            query_embedding=query_embedding,
            algorithm=algorithm,
            top_k=top_k,
            rerank=rerank
        )

    async def _get_query_embedding(self, query: str) -> List[float]:
        """Get embedding for query."""
        url = f"{self.config.memory_services.embedding_url}/embed"

        last_error = None
        for attempt in range(1, self.retry_attempts + 1):
            try:
                response = await self.http_client.post(
                    url,
                    json={"texts": [query], "normalize": True}
                )
                response.raise_for_status()
                data = response.json()
                embeddings = data.get("embeddings", [])
                return embeddings[0] if embeddings else []
            except Exception as e:
                last_error = e
                if attempt == self.retry_attempts:
                    logger.error("Failed to get query embedding", error=str(e))
                    raise
                backoff = self.retry_backoff_seconds * (2 ** (attempt - 1))
                logger.warning("retry_get_query_embedding", attempt=attempt, backoff=backoff, error=str(e))
                await asyncio.sleep(backoff)

    async def _retrieve_from_episodic(
        self,
        query_embedding: List[float],
        top_k: int,
        filter_dict: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve from episodic memory."""
        url = f"{self.config.memory_services.episodic_memory_url}/search"

        last_error = None
        for attempt in range(1, self.retry_attempts + 1):
            try:
                response = await self.http_client.post(
                    url,
                    json={
                        "query_embedding": query_embedding,
                        "top_k": top_k,
                        "filter": filter_dict or {}
                    }
                )
                response.raise_for_status()
                data = response.json()

                # Format episodes as documents
                episodes = data.get("episodes", [])
                documents = []
                for ep in episodes:
                    doc = {
                        "id": ep.get("id"),
                        "text": self._episode_to_text(ep),
                        "embedding": ep.get("embedding", {}).get("values", []),
                        "metadata": ep
                    }
                    documents.append(doc)

                return documents
            except Exception as e:
                last_error = e
                if attempt == self.retry_attempts:
                    logger.error("Failed to retrieve from episodic memory", error=str(e))
                    return []
                backoff = self.retry_backoff_seconds * (2 ** (attempt - 1))
                logger.warning("retry_retrieve_episodic", attempt=attempt, backoff=backoff, error=str(e))
                await asyncio.sleep(backoff)

    async def _retrieve_from_semantic(
        self,
        query_embedding: List[float],
        top_k: int,
        filter_dict: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve from semantic memory."""
        url = f"{self.config.memory_services.semantic_memory_url}/search"

        last_error = None
        for attempt in range(1, self.retry_attempts + 1):
            try:
                response = await self.http_client.post(
                    url,
                    json={
                        "query_embedding": query_embedding,
                        "top_k": top_k,
                        "filter": filter_dict or {}
                    }
                )
                response.raise_for_status()
                data = response.json()

                # Format principles as documents
                principles = data.get("principles", [])
                documents = []
                for prin in principles:
                    doc = {
                        "id": prin.get("id"),
                        "text": self._principle_to_text(prin),
                        "embedding": prin.get("embedding", {}).get("values", []),
                        "metadata": prin
                    }
                    documents.append(doc)

                return documents
            except Exception as e:
                last_error = e
                if attempt == self.retry_attempts:
                    logger.error("Failed to retrieve from semantic memory", error=str(e))
                    return []
                backoff = self.retry_backoff_seconds * (2 ** (attempt - 1))
                logger.warning("retry_retrieve_semantic", attempt=attempt, backoff=backoff, error=str(e))
                await asyncio.sleep(backoff)

    def _episode_to_text(self, episode: Dict[str, Any]) -> str:
        """Convert episode to text for ranking."""
        problem = episode.get("problem", {})
        outcome = episode.get("outcome", {})

        text = f"{problem.get('description', '')} "
        text += f"Category: {problem.get('category', '')} "
        text += f"Domain: {problem.get('domain', '')} "
        text += f"Result: {outcome.get('result', '')}"

        return text.strip()

    def _principle_to_text(self, principle: Dict[str, Any]) -> str:
        """Convert principle to text for ranking."""
        text = f"{principle.get('name', '')} "
        text += f"{principle.get('description', '')} "
        text += f"Category: {principle.get('category', '')} "
        text += f"Domain: {principle.get('domain', '')}"

        return text.strip()

    async def compute_features(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        query_embedding: Optional[List[float]] = None
    ) -> List[Dict[str, Any]]:
        """
        Compute ranking features for query-document pairs.

        Useful for training learning-to-rank models.

        Args:
            query: Query text
            documents: Documents to compute features for
            query_embedding: Query embedding (will fetch if needed)

        Returns:
            List of feature dictionaries
        """
        if not query_embedding:
            query_embedding = await self._get_query_embedding(query)

        # Fit BM25 if needed
        if not self.corpus_fitted:
            await self.fit_corpus(documents)

        feature_extractor = FeatureExtractor()
        features_list = []

        for doc in documents:
            # Get individual scores
            bm25_score = self.bm25_ranker.score(query, doc)

            doc_embedding = doc.get("embedding", [])
            if doc_embedding:
                cosine_score = self.cosine_ranker.cosine_similarity(
                    query_embedding, doc_embedding
                )
            else:
                cosine_score = 0.0

            # Extract features
            features = feature_extractor.extract_features(
                query, doc, cosine_score, bm25_score
            )
            features["doc_id"] = doc.get("id")
            features_list.append(features)

        return features_list
