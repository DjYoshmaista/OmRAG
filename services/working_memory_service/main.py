"""
Working Memory Service - Main Entry Point

Provides HTTP API for short-term session memory storage.
"""

import asyncio
import logging
from typing import Any, Optional, Dict

from aiohttp import web
import os
# Import shared monitoring utilities
import time
from config import load_config
from working_memory import WorkingMemory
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
    service_name="working-memory",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("working-memory")

# Set service info
set_service_info("working-memory", "1.0.0", tier="memory")
set_service_health("working-memory", True)




@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="working-memory",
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
            service="working-memory",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="working-memory",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="working-memory",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)


class WorkingMemoryService:
    """Main service class for Working Memory API."""

    def __init__(self):
        self.config = load_config()
        self.working_memory = WorkingMemory(self.config)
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
        self.app.router.add_post("/set", self.set_value)
        self.app.router.add_post("/get", self.get_value)
        self.app.router.add_post("/delete", self.delete_value)
        self.app.router.add_post("/exists", self.check_exists)
        self.app.router.add_post("/get_all", self.get_all_values)
        self.app.router.add_post("/clear", self.clear_session)
        self.app.router.add_post("/extend_ttl", self.extend_ttl)
        self.app.router.add_post("/get_ttl", self.get_ttl)
        self.app.router.add_post("/list/append", self.append_to_list)
        self.app.router.add_post("/list/get", self.get_list)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        health = await self.working_memory.health_check()

        return web.json_response({
            "service": "working_memory",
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

    async def set_value(self, request: web.Request) -> web.Response:
        """Set a value in working memory."""
        try:
            data = await request.json()
            session_id = data["session_id"]
            key = data["key"]
            value = data["value"]
            ttl = data.get("ttl")

            success = await self.working_memory.set(
                session_id=session_id,
                key=key,
                value=value,
                ttl=ttl,
            )

            return web.json_response({
                "success": success,
            })

        except Exception as e:
            logger.error("Error setting value", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_value(self, request: web.Request) -> web.Response:
        """Get a value from working memory."""
        try:
            data = await request.json()
            session_id = data["session_id"]
            key = data["key"]

            value = await self.working_memory.get(
                session_id=session_id,
                key=key,
            )

            if value is None:
                return web.json_response(
                    {"error": "Key not found"},
                    status=404,
                )

            return web.json_response({
                "value": value,
            })

        except Exception as e:
            logger.error("Error getting value", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def delete_value(self, request: web.Request) -> web.Response:
        """Delete a value from working memory."""
        try:
            data = await request.json()
            session_id = data["session_id"]
            key = data["key"]

            deleted = await self.working_memory.delete(
                session_id=session_id,
                key=key,
            )

            return web.json_response({
                "deleted": deleted,
            })

        except Exception as e:
            logger.error("Error deleting value", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def check_exists(self, request: web.Request) -> web.Response:
        """Check if a key exists."""
        try:
            data = await request.json()
            session_id = data["session_id"]
            key = data["key"]

            exists = await self.working_memory.exists(
                session_id=session_id,
                key=key,
            )

            return web.json_response({
                "exists": exists,
            })

        except Exception as e:
            logger.error("Error checking existence", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_all_values(self, request: web.Request) -> web.Response:
        """Get all values for a session."""
        try:
            data = await request.json()
            session_id = data["session_id"]

            values = await self.working_memory.get_all(
                session_id=session_id,
            )

            return web.json_response({
                "values": values,
            })

        except Exception as e:
            logger.error("Error getting all values", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def clear_session(self, request: web.Request) -> web.Response:
        """Clear all data for a session."""
        try:
            data = await request.json()
            session_id = data["session_id"]

            count = await self.working_memory.clear_session(
                session_id=session_id,
            )

            return web.json_response({
                "cleared": count,
            })

        except Exception as e:
            logger.error("Error clearing session", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def extend_ttl(self, request: web.Request) -> web.Response:
        """Extend TTL of a key."""
        try:
            data = await request.json()
            session_id = data["session_id"]
            key = data["key"]
            ttl = data["ttl"]

            success = await self.working_memory.extend_ttl(
                session_id=session_id,
                key=key,
                ttl=ttl,
            )

            return web.json_response({
                "success": success,
            })

        except Exception as e:
            logger.error("Error extending TTL", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_ttl(self, request: web.Request) -> web.Response:
        """Get TTL of a key."""
        try:
            data = await request.json()
            session_id = data["session_id"]
            key = data["key"]

            ttl = await self.working_memory.get_ttl(
                session_id=session_id,
                key=key,
            )

            return web.json_response({
                "ttl": ttl,
            })

        except Exception as e:
            logger.error("Error getting TTL", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def append_to_list(self, request: web.Request) -> web.Response:
        """Append value to a list."""
        try:
            data = await request.json()
            session_id = data["session_id"]
            key = data["key"]
            value = data["value"]
            max_length = data.get("max_length")
            ttl = data.get("ttl")

            length = await self.working_memory.append_to_list(
                session_id=session_id,
                key=key,
                value=value,
                max_length=max_length,
                ttl=ttl,
            )

            return web.json_response({
                "length": length,
            })

        except Exception as e:
            logger.error("Error appending to list", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_list(self, request: web.Request) -> web.Response:
        """Get a list from working memory."""
        try:
            data = await request.json()
            session_id = data["session_id"]
            key = data["key"]
            start = data.get("start", 0)
            end = data.get("end", -1)

            items = await self.working_memory.get_list(
                session_id=session_id,
                key=key,
                start=start,
                end=end,
            )

            return web.json_response({
                "items": items,
            })

        except Exception as e:
            logger.error("Error getting list", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def start(self):
        """Start the service."""
        await self.working_memory.connect()
        logger.info(
            "Working Memory Service starting",
            host=self.config.host,
            port=self.config.port,
        )

    async def stop(self):
        """Stop the service."""
        await self.working_memory.disconnect()
        logger.info("Working Memory Service stopped")

    def run(self):
        """Run the service."""
        async def start_app():
            await self.start()
            runner = web.AppRunner(self.app)
            await runner.setup()
            site = web.TCPSite(runner, self.config.host, self.config.port)
            await site.start()
            logger.info(
                "Working Memory Service running",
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
    service = WorkingMemoryService()
    service.run()


if __name__ == "__main__":
    main()
