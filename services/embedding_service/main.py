"""
Embedding Service - Main Entry Point

Provides HTTP API for text embedding generation.
"""

import asyncio
import logging
from typing import List, Union

from aiohttp import web
import os
# Import shared monitoring utilities

import time
from config import load_config
from embedder import Embedder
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
    service_name="embedding",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("embedding")

# Set service info
set_service_info("embedding", "1.0.0", tier="ml")
set_service_health("embedding", True)

@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="embedding",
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
            service="embedding",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="embedding",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="embedding",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)

class EmbeddingService:
    """Main service class for Embedding API."""

    def __init__(self):
        self.config = load_config()

        # Initialize embedder
        if self.config.use_onnx:
            self.embedder = ONNXEmbedder(
                self.config.model,
                self.config.cache,
            )
        else:
            self.embedder = Embedder(
                self.config.model,
                self.config.cache,
            )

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
        self.app.router.add_post("/embed", self.embed_text)
        self.app.router.add_post("/embed/batch", self.embed_batch)
        self.app.router.add_post("/similarity", self.compute_similarity)
        self.app.router.add_get("/model/info", self.model_info)
        self.app.router.add_post("/cache/clear", self.clear_cache)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        return web.json_response({
            "status": "healthy",
            "service": "embedding",
            "version": "0.1.0",
            "model": self.config.model.name,
        })

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    async def embed_text(self, request: web.Request) -> web.Response:
        """Embed single or multiple texts."""
        try:
            data = await request.json()
            texts = data["texts"]

            # Support both single text and list
            if isinstance(texts, str):
                texts = [texts]

            embeddings = self.embedder.encode(texts)

            # Convert to list for JSON serialization
            return web.json_response({
                "embeddings": embeddings.tolist(),
                "dimension": self.embedder.get_dimension(),
                "count": len(texts),
            })

        except Exception as e:
            logger.error("Error generating embeddings", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def embed_batch(self, request: web.Request) -> web.Response:
        """Batch embed multiple texts efficiently."""
        try:
            data = await request.json()
            texts = data["texts"]
            batch_size = data.get("batch_size")

            if not isinstance(texts, list):
                return web.json_response(
                    {"error": "texts must be a list"},
                    status=400,
                )

            embeddings = self.embedder.encode_batch(texts, batch_size=batch_size)

            return web.json_response({
                "embeddings": embeddings.tolist(),
                "dimension": self.embedder.get_dimension(),
                "count": len(texts),
            })

        except Exception as e:
            logger.error("Error in batch embedding", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def compute_similarity(self, request: web.Request) -> web.Response:
        """Compute similarity between embeddings."""
        try:
            data = await request.json()
            embedding1 = np.array(data["embedding1"], dtype=np.float32)
            embedding2 = data.get("embedding2")
            embeddings2 = data.get("embeddings2")

            if embedding2 is not None:
                # Single pair similarity
                embedding2 = np.array(embedding2, dtype=np.float32)
                similarity = self.embedder.similarity(embedding1, embedding2)

                return web.json_response({
                    "similarity": float(similarity),
                })

            elif embeddings2 is not None:
                # Batch similarity (query vs multiple candidates)
                embeddings2 = np.array(embeddings2, dtype=np.float32)
                similarities = self.embedder.batch_similarity(embedding1, embeddings2)

                return web.json_response({
                    "similarities": similarities.tolist(),
                })

            else:
                return web.json_response(
                    {"error": "Must provide either embedding2 or embeddings2"},
                    status=400,
                )

        except Exception as e:
            logger.error("Error computing similarity", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def model_info(self, request: web.Request) -> web.Response:
        """Get model information."""
        return web.json_response({
            "name": self.config.model.name,
            "dimension": self.embedder.get_dimension(),
            "max_length": self.config.model.max_length,
            "device": self.config.model.device,
            "normalize": self.config.model.normalize,
            "batch_size": self.config.model.batch_size,
            "use_onnx": self.config.use_onnx,
        })

    async def clear_cache(self, request: web.Request) -> web.Response:
        """Clear embedding cache."""
        if self.embedder.cache:
            self.embedder.cache.clear()
            return web.json_response({
                "status": "cache cleared",
            })
        else:
            return web.json_response({
                "status": "cache not enabled",
            })

    async def start(self):
        """Start the service."""
        logger.info("Loading embedding model...")
        self.embedder.load_model()
        logger.info(
            "Embedding Service starting",
            host=self.config.host,
            port=self.config.port,
            model=self.config.model.name,
        )

    async def stop(self):
        """Stop the service."""
        logger.info("Embedding Service stopped")

    def run(self):
        """Run the service."""
        async def start_app():
            await self.start()
            runner = web.AppRunner(self.app)
            await runner.setup()
            site = web.TCPSite(runner, self.config.host, self.config.port)
            await site.start()
            logger.info(
                "Embedding Service running",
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
    service = EmbeddingService()
    service.run()

if __name__ == "__main__":
    main()
