"""
Caching Service - Main Entry Point

Provides HTTP API for multi-layer caching with L1 (in-memory) and L2 (Redis).
"""

import asyncio
from typing import Any, Optional, Dict
from aiohttp import web
import time
import os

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
    AuthMiddleware,
    APIKeyAuth,
    RateLimitMiddleware,
)
from cache_config import load_config
from cache import MultiLayerCache

# Configure structured logging
configure_logging(
    service_name="caching",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("caching")

# Set service info
set_service_info("caching", "1.0.0", tier="infrastructure")
set_service_health("caching", True)

@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="caching",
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
            service="caching",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="caching",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="caching",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)


class CachingService:
    """Main service class for Caching Service API."""

    def __init__(self):
        self.config = load_config()
        self.cache = MultiLayerCache(self.config)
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
        self._setup_lifecycle()

    def _setup_routes(self):
        """Setup HTTP routes."""
        # Core cache operations
        self.app.router.add_get("/health", self.health_check)
        self.app.router.add_get("/metrics", self.metrics)
        self.app.router.add_post("/get", self.get_value)
        self.app.router.add_post("/set", self.set_value)
        self.app.router.add_post("/delete", self.delete_value)
        self.app.router.add_post("/exists", self.check_exists)

        # Batch operations
        self.app.router.add_post("/multi_get", self.multi_get)
        self.app.router.add_post("/multi_set", self.multi_set)

        # Cache management
        self.app.router.add_post("/warm", self.warm_cache)
        self.app.router.add_post("/clear", self.clear_cache)
        self.app.router.add_get("/hot_keys", self.get_hot_keys)

        # Metrics and stats
        self.app.router.add_get("/stats", self.get_stats)

    def _setup_lifecycle(self):
        """Setup startup and cleanup handlers."""
        async def startup(app):
            await self.cache.initialize()
            logger.info("Caching service started")

        async def cleanup(app):
            await self.cache.close()
            logger.info("Caching service stopped")

        self.app.on_startup.append(startup)
        self.app.on_cleanup.append(cleanup)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        health = await self.cache.health_check()

        return web.json_response({
            "service": "caching",
            "version": "0.1.0",
            **health,
        })

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    async def get_value(self, request: web.Request) -> web.Response:
        """
        Get value from cache.

        Request body:
        {
            "key": "my_key"
        }
        """
        try:
            data = await request.json()
            key = data["key"]

            value = await self.cache.get(key)

            if value is None:
                return web.json_response(
                    {
                        "found": False,
                        "key": key,
                        "value": None,
                    }
                )

            return web.json_response({
                "found": True,
                "key": key,
                "value": value,
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error getting value", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def set_value(self, request: web.Request) -> web.Response:
        """
        Set value in cache.

        Request body:
        {
            "key": "my_key",
            "value": {"any": "data"},
            "ttl": 3600,  # optional, seconds
            "l1_only": false  # optional, set only in L1 cache
        }
        """
        try:
            data = await request.json()
            key = data["key"]
            value = data["value"]
            ttl = data.get("ttl")
            l1_only = data.get("l1_only", False)

            success = await self.cache.set(
                key=key,
                value=value,
                ttl=ttl,
                l1_only=l1_only,
            )

            return web.json_response({
                "success": success,
                "key": key,
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error setting value", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def delete_value(self, request: web.Request) -> web.Response:
        """
        Delete value from cache.

        Request body:
        {
            "key": "my_key"
        }
        """
        try:
            data = await request.json()
            key = data["key"]

            deleted = await self.cache.delete(key)

            return web.json_response({
                "deleted": deleted,
                "key": key,
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error deleting value", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def check_exists(self, request: web.Request) -> web.Response:
        """
        Check if key exists in cache.

        Request body:
        {
            "key": "my_key"
        }
        """
        try:
            data = await request.json()
            key = data["key"]

            exists = await self.cache.exists(key)

            return web.json_response({
                "exists": exists,
                "key": key,
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error checking existence", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def multi_get(self, request: web.Request) -> web.Response:
        """
        Get multiple values at once.

        Request body:
        {
            "keys": ["key1", "key2", "key3"]
        }
        """
        try:
            data = await request.json()
            keys = data["keys"]

            if not isinstance(keys, list):
                return web.json_response(
                    {"error": "keys must be a list"},
                    status=400,
                )

            values = await self.cache.multi_get(keys)

            return web.json_response({
                "count": len(values),
                "values": values,
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error in multi_get", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def multi_set(self, request: web.Request) -> web.Response:
        """
        Set multiple values at once.

        Request body:
        {
            "items": {
                "key1": "value1",
                "key2": {"complex": "value2"}
            },
            "ttl": 3600  # optional
        }
        """
        try:
            data = await request.json()
            items = data["items"]
            ttl = data.get("ttl")

            if not isinstance(items, dict):
                return web.json_response(
                    {"error": "items must be a dictionary"},
                    status=400,
                )

            count = await self.cache.multi_set(items, ttl)

            return web.json_response({
                "success": True,
                "count": count,
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error in multi_set", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def warm_cache(self, request: web.Request) -> web.Response:
        """
        Warm cache with batch of items.

        Request body:
        {
            "items": {
                "key1": "value1",
                "key2": "value2"
            },
            "ttl": 7200  # optional
        }
        """
        try:
            data = await request.json()
            items = data["items"]
            ttl = data.get("ttl")

            count = await self.cache.warm_cache(items, ttl)

            logger.info("Cache warmed", item_count=count)

            return web.json_response({
                "success": True,
                "items_cached": count,
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error warming cache", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def clear_cache(self, request: web.Request) -> web.Response:
        """Clear all cache entries (L1 and L2)."""
        try:
            await self.cache.clear_all()

            logger.warning("Cache cleared")

            return web.json_response({
                "success": True,
                "message": "Cache cleared (L1 and L2)",
            })

        except Exception as e:
            logger.error("Error clearing cache", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_hot_keys(self, request: web.Request) -> web.Response:
        """Get list of detected hot keys."""
        try:
            hot_keys = await self.cache.get_hot_keys()

            return web.json_response({
                "hot_keys": hot_keys,
                "count": len(hot_keys),
            })

        except Exception as e:
            logger.error("Error getting hot keys", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_stats(self, request: web.Request) -> web.Response:
        """Get cache statistics."""
        try:
            stats = await self.cache.get_stats()

            return web.json_response({
                "statistics": stats,
            })

        except Exception as e:
            logger.error("Error getting stats", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    def run(self):
        """Run the service."""
        logger.info(
            "Starting Caching Service",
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
    service = CachingService()
    service.run()


if __name__ == "__main__":
    main()
