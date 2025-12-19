"""
Vector Store Service - Main Entry Point

Provides HTTP API for vector storage and retrieval operations.
"""

import asyncio
import logging
from typing import List, Optional, Dict, Any
import time
import os

from aiohttp import web
import numpy as np

from config import load_config
from vector_store import VectorStore, SearchResult

# Import shared monitoring utilities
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
    DB_OPERATIONS_TOTAL,
    DB_OPERATION_DURATION_SECONDS,
    MEMORY_RETRIEVAL_RESULTS,
    AuthMiddleware,
    APIKeyAuth,
    RateLimitMiddleware,
)

# Configure structured logging
configure_logging(
    service_name="vector-store",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("vector-store")

# Set service info
set_service_info("vector-store", "1.0.0", tier="storage")
set_service_health("vector-store", True)


class VectorStoreService:
    """Main service class for Vector Store API."""

    def __init__(self):
        self.config = load_config()
        self.vector_store = VectorStore(self.config.milvus)
        auth_service_url = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8013")
        auth_enabled = os.getenv("ORAG_AUTH_ENABLED", "true").lower() == "true"
        api_key_enabled = os.getenv("ORAG_API_KEY_AUTH_ENABLED", "true").lower() == "true"
        rate_limit_enabled = os.getenv("ORAG_RATE_LIMIT_ENABLED", "true").lower() == "true"

        api_key_auth = APIKeyAuth(auth_service_url, enabled=api_key_enabled)
        auth_middleware = AuthMiddleware(auth_service_url=auth_service_url, enabled=auth_enabled)
        rate_limit_middleware = RateLimitMiddleware(auth_service_url, enabled=rate_limit_enabled)

        self.app = web.Application(
            middlewares=[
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
        self.app.router.add_get("/health", self.health_check)
        self.app.router.add_get("/metrics", self.metrics)
        self.app.router.add_get("/collections", self.list_collections)
        self.app.router.add_post("/collections", self.create_collection)
        self.app.router.add_delete("/collections/{name}", self.delete_collection)
        self.app.router.add_post("/vectors/insert", self.insert_vectors)
        self.app.router.add_post("/vectors/search", self.search_vectors)
        self.app.router.add_delete("/vectors/delete", self.delete_vectors)
        self.app.router.add_get("/collections/{name}/stats", self.get_stats)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        return web.json_response({
            "status": "healthy",
            "service": "vector_store",
            "version": "0.1.0",
        })

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    async def list_collections(self, request: web.Request) -> web.Response:
        """List all collections."""
        try:
            collections = self.vector_store.list_collections()
            return web.json_response({
                "collections": collections,
            })
        except Exception as e:
            logger.error("Error listing collections", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def create_collection(self, request: web.Request) -> web.Response:
        """Create a new collection."""
        try:
            data = await request.json()
            collection_name = data["name"]
            dimension = data["dimension"]
            metric_type = data.get("metric_type", "COSINE")
            index_type = data.get("index_type", "IVF_FLAT")

            self.vector_store.create_collection(
                collection_name=collection_name,
                dimension=dimension,
                metric_type=metric_type,
                index_type=index_type,
            )

            return web.json_response({
                "status": "created",
                "collection": collection_name,
            })

        except Exception as e:
            logger.error("Error creating collection", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def delete_collection(self, request: web.Request) -> web.Response:
        """Delete a collection."""
        try:
            collection_name = request.match_info["name"]
            await self.vector_store.drop_collection(collection_name)

            return web.json_response({
                "status": "deleted",
                "collection": collection_name,
            })

        except Exception as e:
            logger.error("Error deleting collection", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def insert_vectors(self, request: web.Request) -> web.Response:
        """Insert vectors into a collection."""
        try:
            data = await request.json()
            collection_name = data["collection"]
            vectors = np.array(data["vectors"], dtype=np.float32)
            ids = data["ids"]
            metadata = data.get("metadata")

            inserted_ids = await self.vector_store.insert(
                collection_name=collection_name,
                vectors=vectors,
                ids=ids,
                metadata=metadata,
            )

            return web.json_response({
                "status": "inserted",
                "count": len(inserted_ids),
                "ids": inserted_ids,
            })

        except Exception as e:
            logger.error("Error inserting vectors", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def search_vectors(self, request: web.Request) -> web.Response:
        """Search for similar vectors."""
        try:
            data = await request.json()
            collection_name = data["collection"]
            query_vectors = np.array(data["vectors"], dtype=np.float32)
            top_k = data.get("top_k", self.config.search_top_k)
            filters = data.get("filters")

            results = await self.vector_store.search(
                collection_name=collection_name,
                query_vectors=query_vectors,
                top_k=top_k,
                filters=filters,
            )

            # Convert SearchResult objects to dict
            response_results = []
            for result_set in results:
                response_results.append([
                    {
                        "id": r.id,
                        "score": r.score,
                        "metadata": r.metadata,
                    }
                    for r in result_set
                ])

            return web.json_response({
                "results": response_results,
            })

        except Exception as e:
            logger.error("Error searching vectors", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def delete_vectors(self, request: web.Request) -> web.Response:
        """Delete vectors by IDs."""
        try:
            data = await request.json()
            collection_name = data["collection"]
            ids = data["ids"]

            count = await self.vector_store.delete(
                collection_name=collection_name,
                ids=ids,
            )

            return web.json_response({
                "status": "deleted",
                "count": count,
            })

        except Exception as e:
            logger.error("Error deleting vectors", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_stats(self, request: web.Request) -> web.Response:
        """Get collection statistics."""
        try:
            collection_name = request.match_info["name"]
            stats = await self.vector_store.get_stats(collection_name)

            return web.json_response(stats)

        except Exception as e:
            logger.error("Error getting stats", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def start(self):
        """Start the service."""
        await self.vector_store.connect()
        logger.info(
            "Vector Store Service starting",
            host=self.config.host,
            port=self.config.port,
        )

    async def stop(self):
        """Stop the service."""
        await self.vector_store.disconnect()
        logger.info("Vector Store Service stopped")

    def run(self):
        """Run the service."""
        async def start_app():
            await self.start()
            runner = web.AppRunner(self.app)
            await runner.setup()
            site = web.TCPSite(runner, self.config.host, self.config.port)
            await site.start()
            logger.info(
                "Vector Store Service running",
                host=self.config.host,
                port=self.config.port,
            )
            # Keep running
            await asyncio.Event().wait()

        try:
            asyncio.run(start_app())
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        finally:
            asyncio.run(self.stop())


def main():
    """Main entry point."""
    service = VectorStoreService()
    service.run()


if __name__ == "__main__":
    main()
