"""
Episodic Memory Service - Main Entry Point

Provides HTTP API for storing and retrieving task execution episodes.
"""

import asyncio
import logging
from typing import Optional
import time
import os

from aiohttp import web
import numpy as np

from config import load_config
from episodic_memory import EpisodicMemory

# Import Protocol Buffer schemas
from shared.schemas.python.episode_pb2 import Episode, EpisodeFilter, SearchEpisodesRequest
from google.protobuf.json_format import MessageToDict, ParseDict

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
    EPISODES_STORED_TOTAL,
    MEMORY_OPERATIONS_TOTAL,
    MEMORY_OPERATION_DURATION_SECONDS,
    MEMORY_RETRIEVAL_RESULTS,
    DB_OPERATIONS_TOTAL,
    DB_OPERATION_DURATION_SECONDS,
    AuthMiddleware,
    APIKeyAuth,
    RateLimitMiddleware,
)

# Configure structured logging
configure_logging(
    service_name="episodic-memory",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("episodic-memory")

# Set service info
set_service_info("episodic-memory", "1.0.0", tier="memory")
set_service_health("episodic-memory", True)

@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    # Track in-progress
    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="episodic-memory",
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
        logger.error(
            "request_failed",
            method=method,
            endpoint=endpoint,
            error=str(e)
        )
        raise

    finally:
        duration = time.time() - start_time

        HTTP_REQUEST_DURATION_SECONDS.labels(
            service="episodic-memory",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="episodic-memory",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="episodic-memory",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info(
            "request_completed",
            method=method,
            endpoint=endpoint,
            status=status,
            duration=duration
        )

class EpisodicMemoryService:
    """Main service class for Episodic Memory API."""

    def __init__(self):
        self.config = load_config()
        self.episodic_memory = EpisodicMemory(self.config)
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
        self.app.router.add_get("/health", self.health_check)
        self.app.router.add_get("/metrics", self.metrics)
        self.app.router.add_post("/episodes", self.store_episode)
        self.app.router.add_get("/episodes/{id}", self.get_episode)
        self.app.router.add_post("/episodes/search", self.search_episodes)
        self.app.router.add_delete("/episodes/{id}", self.delete_episode)
        self.app.router.add_get("/statistics", self.get_statistics)
        # Compatibility routes for tests
        self.app.router.add_post("/store", self.store_episode_compat)
        self.app.router.add_post("/get", self.get_episode_compat)
        self.app.router.add_post("/search", self.search_episodes)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        try:
            # Test database connection
            is_healthy = True  # Would check actual connection here
            status = "healthy" if is_healthy else "unhealthy"

            set_service_health("episodic-memory", is_healthy)

            return web.json_response({
                "status": status,
                "service": "episodic_memory",
                "version": "1.0.0",
                "collection": self.config.collection.name,
            })
        except Exception as e:
            logger.error("health_check_failed", error=str(e))
            event_logger.health_check_failed(dependency="milvus", error=str(e))
            return web.json_response({
                "status": "unhealthy",
                "error": str(e)
            }, status=503)

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    async def store_episode(self, request: web.Request) -> web.Response:
        """Store a new episode."""
        start_time = time.time()
        try:
            data = await request.json()

            # Parse JSON to Episode protobuf
            episode = ParseDict(data, Episode())

            logger.info(
                "storing_episode",
                category=episode.problem.category if episode.HasField("problem") else "unknown",
                has_trajectory=episode.HasField("trajectory")
            )

            # Store episode
            episode_id = await self.episodic_memory.store_episode(episode)

            # Track metrics
            duration = time.time() - start_time

            EPISODES_STORED_TOTAL.labels(
                service="episodic-memory",
                category=episode.problem.category if episode.HasField("problem") else "unknown"
            ).inc()

            MEMORY_OPERATIONS_TOTAL.labels(
                service="episodic-memory",
                memory_type="episodic",
                operation="store",
                status="success"
            ).inc()

            MEMORY_OPERATION_DURATION_SECONDS.labels(
                service="episodic-memory",
                memory_type="episodic",
                operation="store"
            ).observe(duration)

            logger.info(
                "episode_stored",
                episode_id=episode_id,
                duration=duration
            )

            return web.json_response({
                "id": episode_id,
                "status": "stored",
            })

        except Exception as e:
            duration = time.time() - start_time

            logger.error("episode_storage_failed", error=str(e), duration=duration)
            event_logger.episode_storage_failed(episode_id="unknown", error=str(e))

            MEMORY_OPERATIONS_TOTAL.labels(
                service="episodic-memory",
                memory_type="episodic",
                operation="store",
                status="failure"
            ).inc()

            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_episode(self, request: web.Request) -> web.Response:
        """Get an episode by ID."""
        try:
            episode_id = request.match_info["id"]

            episode = await self.episodic_memory.get_episode(episode_id)

            if episode is None:
                return web.json_response(
                    {"error": "Episode not found"},
                    status=404,
                )

            # Convert to JSON
            episode_dict = MessageToDict(episode)

            return web.json_response(episode_dict)

        except Exception as e:
            logger.error("Error getting episode", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def search_episodes(self, request: web.Request) -> web.Response:
        """Search for similar episodes."""
        try:
            data = await request.json()

            query_text = data.get("query_text")
            query_embedding = data.get("query_embedding")
            top_k = data.get("top_k", self.config.default_top_k)
            filters_dict = data.get("filters")

            # Parse filters if provided
            filters = None
            if filters_dict:
                filters = ParseDict(filters_dict, EpisodeFilter())

            # Convert embedding to numpy if provided
            if query_embedding:
                query_embedding = np.array(query_embedding, dtype=np.float32)

            # Search
            results = await self.episodic_memory.search_episodes(
                query_text=query_text,
                query_embedding=query_embedding,
                top_k=top_k,
                filters=filters,
            )

            # Convert episodes to JSON
            response_results = []
            for result in results:
                episode_dict = MessageToDict(result["episode"])
                response_results.append({
                    "episode": episode_dict,
                    "score": result["score"],
                    "id": result["id"],
                })

            return web.json_response({
                "results": response_results,
                "count": len(response_results),
            })

        except Exception as e:
            logger.error("Error searching episodes", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def delete_episode(self, request: web.Request) -> web.Response:
        """Delete an episode."""
        try:
            episode_id = request.match_info["id"]

            deleted = await self.episodic_memory.delete_episode(episode_id)

            return web.json_response({
                "deleted": deleted,
                "id": episode_id,
            })

        except Exception as e:
            logger.error("Error deleting episode", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_statistics(self, request: web.Request) -> web.Response:
        """Get collection statistics."""
        try:
            stats = await self.episodic_memory.get_statistics()

            return web.json_response(stats)

        except Exception as e:
            logger.error("Error getting statistics", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def store_episode_compat(self, request: web.Request) -> web.Response:
        """Compatibility endpoint for /store (expected by tests)."""
        try:
            data = await request.json()
            episode_data = data.get("episode", data)

            # Parse JSON to Episode protobuf
            episode = ParseDict(episode_data, Episode())

            # Store episode
            episode_id = await self.episodic_memory.store_episode(episode)

            return web.json_response({
                "success": True,
                "episode_id": episode_id
            })

        except Exception as e:
            logger.error("episode_storage_failed", error=str(e))
            return web.json_response(
                {"success": False, "error": str(e)},
                status=500
            )

    async def get_episode_compat(self, request: web.Request) -> web.Response:
        """Compatibility endpoint for /get (expected by tests)."""
        try:
            data = await request.json()
            episode_id = data.get("episode_id")

            if not episode_id:
                return web.json_response(
                    {"error": "episode_id is required"},
                    status=400
                )

            episode = await self.episodic_memory.get_episode(episode_id)

            if episode is None:
                return web.json_response(
                    {"error": "Episode not found"},
                    status=404
                )

            # Convert to JSON
            episode_dict = MessageToDict(episode)

            return web.json_response({
                "episode": episode_dict
            })

        except Exception as e:
            logger.error("episode_retrieval_failed", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500
            )

    async def start(self):
        """Start the service."""
        await self.episodic_memory.connect()
        logger.info(
            "Episodic Memory Service starting",
            host=self.config.host,
            port=self.config.port,
        )

    async def stop(self):
        """Stop the service."""
        await self.episodic_memory.disconnect()
        logger.info("Episodic Memory Service stopped")

    def run(self):
        """Run the service."""
        async def start_app():
            await self.start()
            runner = web.AppRunner(self.app)
            await runner.setup()
            site = web.TCPSite(runner, self.config.host, self.config.port)
            await site.start()
            logger.info(
                "Episodic Memory Service running",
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
    service = EpisodicMemoryService()
    service.run()

if __name__ == "__main__":
    main()
