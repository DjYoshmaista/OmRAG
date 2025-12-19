"""
Monitoring Aggregator Service - Main Entry Point

Provides hierarchical monitoring query API for the entire O-RAG system.
"""

import asyncio
from typing import Optional
from datetime import datetime, timedelta
import time
import os

from aiohttp import web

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

from config import config
from aggregator import MonitoringAggregator

# Configure structured logging
configure_logging(
    service_name="monitoring-aggregator",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("monitoring-aggregator")

# Set service info
set_service_info("monitoring-aggregator", "1.0.0", tier="monitoring")
set_service_health("monitoring-aggregator", True)


@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="monitoring-aggregator",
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
            service="monitoring-aggregator",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="monitoring-aggregator",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="monitoring-aggregator",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)


class MonitoringAggregatorService:
    """Monitoring Aggregator HTTP service."""

    def __init__(self):
        self.aggregator = MonitoringAggregator()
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

        # Hierarchical overview
        self.app.router.add_get("/api/v1/overview", self.get_overview)

        # Tier-level queries
        self.app.router.add_get("/api/v1/tiers", self.list_tiers)
        self.app.router.add_get("/api/v1/tiers/{tier}", self.get_tier)

        # Service-level queries
        self.app.router.add_get("/api/v1/services/{service}", self.get_service)

        # System health
        self.app.router.add_get("/api/v1/health/system", self.get_system_health)

        # Custom queries
        self.app.router.add_post("/api/v1/query/metrics", self.query_metrics)
        self.app.router.add_post("/api/v1/query/logs", self.query_logs)

        # Actionable events
        self.app.router.add_get("/api/v1/events/actionable", self.get_actionable_events)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        try:
            is_healthy = True
            set_service_health("monitoring-aggregator", is_healthy)

            return web.json_response({
                "status": "healthy",
                "service": "monitoring-aggregator",
                "version": "1.0.0",
            })
        except Exception as e:
            logger.error("health_check_failed", error=str(e))
            event_logger.health_check_failed(dependency="unknown", error=str(e))
            return web.json_response({
                "status": "unhealthy",
                "error": str(e)
            }, status=503)

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type="text/plain; version=0.0.4"
        )

    async def get_overview(self, request: web.Request) -> web.Response:
        """Get hierarchical system overview."""
        try:
            logger.info("fetching_system_overview")
            overview = await self.aggregator.get_hierarchical_overview()
            return web.json_response(overview)
        except Exception as e:
            logger.error("overview_fetch_failed", error=str(e))
            return web.json_response({"error": str(e)}, status=500)

    async def list_tiers(self, request: web.Request) -> web.Response:
        """List all service tiers."""
        try:
            tiers = {
                "tiers": list(self.aggregator._get_all_tiers().keys())
            }
            return web.json_response(tiers)
        except Exception as e:
            logger.error("tier_list_failed", error=str(e))
            return web.json_response({"error": str(e)}, status=500)

    async def get_tier(self, request: web.Request) -> web.Response:
        """Get metrics for a specific tier."""
        try:
            tier = request.match_info["tier"]
            logger.info("fetching_tier_metrics", tier=tier)

            tier_data = await self.aggregator.get_tier_metrics(tier)
            return web.json_response(tier_data)
        except Exception as e:
            logger.error("tier_fetch_failed", tier=tier, error=str(e))
            return web.json_response({"error": str(e)}, status=500)

    async def get_service(self, request: web.Request) -> web.Response:
        """Get metrics for a specific service."""
        try:
            service = request.match_info["service"]
            logger.info("fetching_service_metrics", service=service)

            service_data = await self.aggregator.get_service_metrics(service)
            return web.json_response(service_data)
        except Exception as e:
            logger.error("service_fetch_failed", service=service, error=str(e))
            return web.json_response({"error": str(e)}, status=500)

    async def get_system_health(self, request: web.Request) -> web.Response:
        """Get overall system health."""
        try:
            logger.info("fetching_system_health")
            health = await self.aggregator.get_system_health()
            return web.json_response(health)
        except Exception as e:
            logger.error("health_fetch_failed", error=str(e))
            return web.json_response({"error": str(e)}, status=500)

    async def query_metrics(self, request: web.Request) -> web.Response:
        """Execute custom PromQL query."""
        try:
            data = await request.json()
            query = data["query"]
            start_time = data.get("start_time")
            end_time = data.get("end_time")

            if start_time:
                start_time = datetime.fromisoformat(start_time)
            if end_time:
                end_time = datetime.fromisoformat(end_time)

            logger.info("executing_custom_query", query=query)

            result = await self.aggregator.query_metrics(query, start_time, end_time)
            return web.json_response(result)
        except Exception as e:
            logger.error("query_failed", error=str(e))
            return web.json_response({"error": str(e)}, status=500)

    async def query_logs(self, request: web.Request) -> web.Response:
        """Execute custom LogQL query."""
        try:
            data = await request.json()
            query = data["query"]
            limit = data.get("limit", 100)
            start_time = data.get("start_time")

            if start_time:
                start_time = datetime.fromisoformat(start_time)

            logger.info("executing_log_query", query=query, limit=limit)

            result = await self.aggregator.query_logs(query, limit, start_time)
            return web.json_response(result)
        except Exception as e:
            logger.error("log_query_failed", error=str(e))
            return web.json_response({"error": str(e)}, status=500)

    async def get_actionable_events(self, request: web.Request) -> web.Response:
        """Get all actionable events from recent time window."""
        try:
            time_window = int(request.query.get("window_minutes", 60))

            logger.info("fetching_actionable_events", window_minutes=time_window)

            events = await self.aggregator.get_actionable_events(time_window)
            return web.json_response({
                "events": events,
                "count": len(events),
                "time_window_minutes": time_window
            })
        except Exception as e:
            logger.error("actionable_events_fetch_failed", error=str(e))
            return web.json_response({"error": str(e)}, status=500)

    def run(self):
        """Run the service."""
        logger.info("starting_monitoring_aggregator",
                   host=config.host,
                   port=config.port)

        web.run_app(
            self.app,
            host=config.host,
            port=config.port,
        )


if __name__ == "__main__":
    service = MonitoringAggregatorService()
    service.run()
