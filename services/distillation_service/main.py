"""
Distillation Service - Main Entry Point

Provides HTTP API for retrieval ranking and optimization.
"""

from typing import Any, Dict, Optional
from aiohttp import web
import os
# Import shared monitoring utilities
from config import load_config
import time
from distiller import Distiller
from shared.utils.python import (
    configure_logging,
    get_logger,
    EventLogger,
    get_metrics,
    get_metrics_content_type,
    set_service_info,
    set_service_health,
    # Metrics
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_IN_PROGRESS,
    AuthMiddleware,
    APIKeyAuth,
    RateLimitMiddleware,
)

# Configure structured logging
configure_logging(
    service_name="distillation",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("distillation")

# Set service info
set_service_info("distillation", "1.0.0", tier="intelligence")
set_service_health("distillation", True)

@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="distillation",
        method=method,
        endpoint=endpoint
    ).inc()

    start_time = time.time()
    status = 500

    try:
        response = await handler(request)
        status = response.status
        return response
    except Exception as e:
        logger.error("request_failed", method=method, endpoint=endpoint, error=str(e))
        raise
    finally:
        duration = time.time() - start_time

        HTTP_REQUEST_DURATION_SECONDS.labels(
            service="distillation",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="distillation",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="distillation",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)

class DistillationService:
    """Main service class for Distillation Service API."""

    def __init__(self):
        self.config = load_config()
        self.distiller = Distiller(self.config)
        auth_service_url = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8013")
        auth_enabled = os.getenv("ORAG_AUTH_ENABLED", "true").lower() == "true"
        api_key_enabled = os.getenv("ORAG_API_KEY_AUTH_ENABLED", "true").lower() == "true"
        rate_limit_enabled = os.getenv("ORAG_RATE_LIMIT_ENABLED", "true").lower() == "true"

        api_key_auth = APIKeyAuth(auth_service_url, enabled=api_key_enabled)
        auth_middleware = AuthMiddleware(auth_service_url=auth_service_url, enabled=auth_enabled)
        rate_limit_middleware = RateLimitMiddleware(auth_service_url, enabled=rate_limit_enabled)

        self.app = web.Application(
            middlewares=[
                metrics_middleware,
                api_key_auth.middleware,
                auth_middleware.middleware,
                rate_limit_middleware.middleware,
            ]
        )
        self.app["api_key_auth"] = api_key_auth
        self.app["rate_limit_middleware"] = rate_limit_middleware
        self._setup_routes()

    def _setup_routes(self):
        """Setup HTTP routes."""
        # Core ranking endpoints
        self.app.router.add_post("/rank", self.rank_documents)
        self.app.router.add_post("/retrieve_and_rank", self.retrieve_and_rank)

        # Corpus management
        self.app.router.add_post("/corpus/fit", self.fit_corpus)
        self.app.router.add_get("/corpus/stats", self.corpus_stats)

        # Feature extraction
        self.app.router.add_post("/features/extract", self.extract_features)

        # Algorithm comparison
        self.app.router.add_post("/compare", self.compare_algorithms)

        # Monitoring
        self.app.router.add_get("/health", self.health_check)
        self.app.router.add_get("/metrics", self.metrics)
        self.app.router.add_get("/config", self.get_config)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        status = {
            "service": "distillation",
            "version": "0.1.0",
            "status": "healthy",
            "corpus_fitted": self.distiller.corpus_fitted,
            "reranker_enabled": self.config.reranking.enabled,
            "reranker_loaded": (
                self.distiller.reranker.loaded
                if self.distiller.reranker
                else False
            )
        }

        return web.json_response(status)

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    async def rank_documents(self, request: web.Request) -> web.Response:
        """
        Rank provided documents for query.

        Request body:
        {
            "query": "search query",
            "documents": [{"id": "1", "text": "...", "embedding": [...]}],
            "query_embedding": [...] (optional),
            "algorithm": "hybrid" (optional: bm25, cosine, hybrid),
            "top_k": 10,
            "rerank": true
        }

        Response:
        {
            "query": "...",
            "algorithm": "hybrid",
            "reranked": true,
            "results": [
                {
                    "document": {...},
                    "score": 0.95,
                    "id": "1"
                }
            ],
            "count": 10
        }
        """
        try:
            data = await request.json()

            query = data.get("query")
            documents = data.get("documents", [])
            query_embedding = data.get("query_embedding")
            algorithm = data.get("algorithm")
            top_k = data.get("top_k", 10)
            rerank = data.get("rerank", True)

            if not query:
                return web.json_response(
                    {"error": "Missing 'query' field"},
                    status=400
                )

            if not documents:
                return web.json_response(
                    {"error": "Missing 'documents' field"},
                    status=400
                )

            # Rank documents
            results = await self.distiller.rank(
                query=query,
                documents=documents,
                query_embedding=query_embedding,
                algorithm=algorithm,
                top_k=top_k,
                rerank=rerank
            )

            return web.json_response(results)

        except Exception as e:
            logger.error("Error ranking documents", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500
            )

    async def retrieve_and_rank(self, request: web.Request) -> web.Response:
        """
        Retrieve from memory services and rank results.

        Request body:
        {
            "query": "search query",
            "collection": "episodic" or "semantic",
            "algorithm": "hybrid" (optional),
            "top_k": 10,
            "rerank": true,
            "filter": {} (optional)
        }

        Response: Same as /rank
        """
        try:
            data = await request.json()

            query = data.get("query")
            collection = data.get("collection", "episodic")
            algorithm = data.get("algorithm")
            top_k = data.get("top_k", 10)
            rerank = data.get("rerank", True)
            filter_dict = data.get("filter")

            if not query:
                return web.json_response(
                    {"error": "Missing 'query' field"},
                    status=400
                )

            # Retrieve and rank
            results = await self.distiller.retrieve_and_rank(
                query=query,
                collection=collection,
                algorithm=algorithm,
                top_k=top_k,
                rerank=rerank,
                filter_dict=filter_dict
            )

            return web.json_response(results)

        except Exception as e:
            logger.error("Error in retrieve and rank", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500
            )

    async def fit_corpus(self, request: web.Request) -> web.Response:
        """
        Fit BM25 on document corpus.

        Request body:
        {
            "documents": [
                {"id": "1", "text": "document text"},
                {"id": "2", "text": "another document"}
            ]
        }

        Response:
        {
            "success": true,
            "corpus_size": 1000,
            "vocab_size": 5000,
            "avgdl": 150.5
        }
        """
        try:
            data = await request.json()
            documents = data.get("documents", [])

            if not documents:
                return web.json_response(
                    {"error": "Missing 'documents' field"},
                    status=400
                )

            await self.distiller.fit_corpus(documents)

            return web.json_response({
                "success": True,
                "corpus_size": self.distiller.bm25_ranker.corpus_size,
                "vocab_size": len(self.distiller.bm25_ranker.doc_freqs),
                "avgdl": self.distiller.bm25_ranker.avgdl
            })

        except Exception as e:
            logger.error("Error fitting corpus", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500
            )

    async def corpus_stats(self, request: web.Request) -> web.Response:
        """
        Get corpus statistics.

        Response:
        {
            "fitted": true,
            "corpus_size": 1000,
            "vocab_size": 5000,
            "avgdl": 150.5
        }
        """
        if not self.distiller.corpus_fitted:
            return web.json_response({
                "fitted": False,
                "message": "Corpus not fitted yet"
            })

        return web.json_response({
            "fitted": True,
            "corpus_size": self.distiller.bm25_ranker.corpus_size,
            "vocab_size": len(self.distiller.bm25_ranker.doc_freqs),
            "avgdl": self.distiller.bm25_ranker.avgdl
        })

    async def extract_features(self, request: web.Request) -> web.Response:
        """
        Extract ranking features for query-document pairs.

        Request body:
        {
            "query": "search query",
            "documents": [...],
            "query_embedding": [...] (optional)
        }

        Response:
        {
            "query": "...",
            "features": [
                {
                    "doc_id": "1",
                    "cosine_similarity": 0.85,
                    "bm25_score": 12.5,
                    "query_length": 3,
                    "doc_length": 150,
                    "term_overlap": 2,
                    ...
                }
            ]
        }
        """
        try:
            data = await request.json()

            query = data.get("query")
            documents = data.get("documents", [])
            query_embedding = data.get("query_embedding")

            if not query or not documents:
                return web.json_response(
                    {"error": "Missing 'query' or 'documents' field"},
                    status=400
                )

            features = await self.distiller.compute_features(
                query=query,
                documents=documents,
                query_embedding=query_embedding
            )

            return web.json_response({
                "query": query,
                "features": features,
                "count": len(features)
            })

        except Exception as e:
            logger.error("Error extracting features", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500
            )

    async def compare_algorithms(self, request: web.Request) -> web.Response:
        """
        Compare multiple ranking algorithms on same query.

        Request body:
        {
            "query": "search query",
            "documents": [...],
            "query_embedding": [...] (optional),
            "algorithms": ["bm25", "cosine", "hybrid"],
            "top_k": 10
        }

        Response:
        {
            "query": "...",
            "comparisons": {
                "bm25": {
                    "results": [...],
                    "count": 10
                },
                "cosine": {
                    "results": [...],
                    "count": 10
                },
                "hybrid": {
                    "results": [...],
                    "count": 10
                }
            },
            "overlap": {
                "bm25_cosine": 0.7,
                "bm25_hybrid": 0.8,
                "cosine_hybrid": 0.9
            }
        }
        """
        try:
            data = await request.json()

            query = data.get("query")
            documents = data.get("documents", [])
            query_embedding = data.get("query_embedding")
            algorithms = data.get("algorithms", ["bm25", "cosine", "hybrid"])
            top_k = data.get("top_k", 10)

            if not query or not documents:
                return web.json_response(
                    {"error": "Missing 'query' or 'documents' field"},
                    status=400
                )

            comparisons = {}

            # Run each algorithm
            for algo in algorithms:
                results = await self.distiller.rank(
                    query=query,
                    documents=documents,
                    query_embedding=query_embedding,
                    algorithm=algo,
                    top_k=top_k,
                    rerank=False  # Don't rerank for fair comparison
                )
                comparisons[algo] = results

            # Compute overlap between result sets
            overlap = self._compute_overlap(comparisons, top_k)

            return web.json_response({
                "query": query,
                "comparisons": comparisons,
                "overlap": overlap
            })

        except Exception as e:
            logger.error("Error comparing algorithms", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500
            )

    def _compute_overlap(
        self,
        comparisons: Dict[str, Any],
        top_k: int
    ) -> Dict[str, float]:
        """Compute overlap between algorithm results."""
        overlap = {}

        algorithms = list(comparisons.keys())
        for i in range(len(algorithms)):
            for j in range(i + 1, len(algorithms)):
                algo1 = algorithms[i]
                algo2 = algorithms[j]

                ids1 = set(
                    r["id"] for r in comparisons[algo1]["results"][:top_k]
                )
                ids2 = set(
                    r["id"] for r in comparisons[algo2]["results"][:top_k]
                )

                if ids1 and ids2:
                    intersection = len(ids1 & ids2)
                    overlap_score = intersection / top_k
                    overlap[f"{algo1}_{algo2}"] = overlap_score

        return overlap

    async def get_config(self, request: web.Request) -> web.Response:
        """Get current configuration."""
        config_dict = {
            "ranking": {
                "algorithm": self.config.ranking.algorithm,
                "cosine_weight": self.config.ranking.cosine_weight,
                "bm25_weight": self.config.ranking.bm25_weight,
                "normalize_scores": self.config.ranking.normalize_scores
            },
            "bm25": {
                "k1": self.config.bm25.k1,
                "b": self.config.bm25.b,
                "epsilon": self.config.bm25.epsilon
            },
            "reranking": {
                "enabled": self.config.reranking.enabled,
                "model_name": self.config.reranking.model_name,
                "top_k_for_rerank": self.config.reranking.top_k_for_rerank
            }
        }

        return web.json_response(config_dict)

    def run(self):
        """Run the service."""
        logger.info(
            "Starting Distillation Service",
            host=self.config.host,
            port=self.config.port,
        )

        web.run_app(
            self.app,
            host=self.config.host,
            port=self.config.port,
        )

def main():
    """Main entry point."""
    service = DistillationService()
    service.run()

if __name__ == "__main__":
    main()
