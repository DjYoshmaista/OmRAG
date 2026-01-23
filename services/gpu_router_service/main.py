"""GPU Router Service HTTP API."""
import asyncio
from aiohttp import web
import structlog
from prometheus_client import Counter, Gauge, Histogram, generate_latest
from datetime import datetime

from router import GPURouter
from models import (
    TaskRequirements,
    TaskRelease,
    GPUMetrics,
    HealthResponse,
    DeviceListResponse,
    ErrorResponse,
)

logger = structlog.get_logger(__name__)

# Prometheus metrics
TASKS_ROUTED = Counter(
    "gpu_router_tasks_routed_total",
    "Total tasks routed",
    ["device", "task_type", "model"],
)
TASKS_FAILED = Counter("gpu_router_tasks_failed_total", "Total routing failures")
DEVICE_MEMORY_AVAILABLE = Gauge(
    "gpu_router_device_memory_available_gb",
    "Available GPU memory in GB",
    ["device"],
)
DEVICE_UTILIZATION = Gauge(
    "gpu_router_device_utilization_percent",
    "GPU utilization percentage",
    ["device"],
)
DEVICE_TASKS_ACTIVE = Gauge(
    "gpu_router_device_tasks_active",
    "Number of active tasks on device",
    ["device"],
)
ROUTING_LATENCY = Histogram(
    "gpu_router_routing_latency_seconds",
    "Routing decision latency in seconds",
    buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0],
)
TASK_ESTIMATED_LATENCY = Histogram(
    "gpu_router_task_estimated_latency_seconds",
    "Estimated task execution latency",
    ["device", "task_type"],
    buckets=[0.1, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0, 120.0],
)


class GPURouterService:
    """GPU Router Service with HTTP API and Prometheus metrics."""

    def __init__(self):
        """Initialize service with router and web application."""
        self.router = GPURouter()
        self.app = web.Application()
        self._setup_routes()

        logger.info("gpu_router_service_initialized")

    def _setup_routes(self):
        """Setup HTTP routes."""
        self.app.router.add_post("/route", self.handle_route)
        self.app.router.add_post("/release", self.handle_release)
        self.app.router.add_get("/devices", self.handle_get_devices)
        self.app.router.add_get("/devices/{device_id}", self.handle_get_device)
        self.app.router.add_post("/metrics/update", self.handle_update_metrics)
        self.app.router.add_get("/stats", self.handle_get_stats)
        self.app.router.add_get("/health", self.handle_health)
        self.app.router.add_get("/metrics", self.handle_prometheus_metrics)

    async def handle_route(self, request: web.Request) -> web.Response:
        """
        Route task to optimal GPU device.

        POST /route
        Request: TaskRequirements
        Response: RouteDecision
        """
        start_time = datetime.utcnow()

        try:
            data = await request.json()
            task = TaskRequirements(**data)

            # Route task
            decision = await self.router.route_task(task)

            # Record Prometheus metrics
            TASKS_ROUTED.labels(
                device=decision.assigned_device,
                task_type=task.task_type,
                model=task.model_name,
            ).inc()

            routing_time = (datetime.utcnow() - start_time).total_seconds()
            ROUTING_LATENCY.observe(routing_time)

            TASK_ESTIMATED_LATENCY.labels(
                device=decision.assigned_device,
                task_type=task.task_type,
            ).observe(decision.estimated_latency_ms / 1000.0)

            # Update device metrics
            self._update_device_metrics()

            return web.json_response(decision.model_dump(mode='json'), status=200)

        except ValueError as e:
            logger.error("route_validation_error", error=str(e))
            TASKS_FAILED.inc()
            error = ErrorResponse(error=str(e), error_code="VALIDATION_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=400)

        except Exception as e:
            logger.error("route_error", error=str(e), exc_info=True)
            TASKS_FAILED.inc()
            error = ErrorResponse(error=str(e), error_code="INTERNAL_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=500)

    async def handle_release(self, request: web.Request) -> web.Response:
        """
        Release GPU resources after task completion.

        POST /release
        Request: TaskRelease
        Response: {status, device_id, available_memory_gb, current_tasks}
        """
        try:
            data = await request.json()
            release = TaskRelease(**data)

            result = await self.router.release_task(release)

            # Update device metrics
            self._update_device_metrics()

            return web.json_response(result, status=200)

        except ValueError as e:
            logger.error("release_validation_error", error=str(e))
            error = ErrorResponse(error=str(e), error_code="VALIDATION_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=400)

        except Exception as e:
            logger.error("release_error", error=str(e), exc_info=True)
            error = ErrorResponse(error=str(e), error_code="INTERNAL_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=500)

    async def handle_get_devices(self, request: web.Request) -> web.Response:
        """
        Get status of all GPU devices.

        GET /devices
        Response: DeviceListResponse
        """
        try:
            devices = await self.router.get_device_status()
            response = DeviceListResponse(devices=devices)
            return web.json_response(response.model_dump(mode='json'), status=200)

        except Exception as e:
            logger.error("get_devices_error", error=str(e), exc_info=True)
            error = ErrorResponse(error=str(e), error_code="INTERNAL_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=500)

    async def handle_get_device(self, request: web.Request) -> web.Response:
        """
        Get status of specific GPU device.

        GET /devices/{device_id}
        Response: GPUDevice
        """
        try:
            device_id = request.match_info["device_id"]
            devices = await self.router.get_device_status(device_id)

            if not devices:
                error = ErrorResponse(
                    error=f"Device not found: {device_id}",
                    error_code="DEVICE_NOT_FOUND",
                )
                return web.json_response(error.model_dump(mode='json'), status=404)

            device = devices[device_id]
            return web.json_response(device.model_dump(mode='json'), status=200)

        except Exception as e:
            logger.error("get_device_error", error=str(e), exc_info=True)
            error = ErrorResponse(error=str(e), error_code="INTERNAL_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=500)

    async def handle_update_metrics(self, request: web.Request) -> web.Response:
        """
        Update device metrics (called by monitoring agents or GPU services).

        POST /metrics/update
        Request: GPUMetrics
        Response: {status: "updated"}
        """
        try:
            data = await request.json()
            metrics = GPUMetrics(**data)

            await self.router.update_metrics(metrics)

            # Update Prometheus metrics
            DEVICE_MEMORY_AVAILABLE.labels(device=metrics.device_id).set(
                metrics.memory_total_gb - metrics.memory_used_gb
            )
            DEVICE_UTILIZATION.labels(device=metrics.device_id).set(
                metrics.utilization_percent
            )

            return web.json_response({"status": "updated"}, status=200)

        except ValueError as e:
            logger.error("metrics_validation_error", error=str(e))
            error = ErrorResponse(error=str(e), error_code="VALIDATION_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=400)

        except Exception as e:
            logger.error("metrics_update_error", error=str(e), exc_info=True)
            error = ErrorResponse(error=str(e), error_code="INTERNAL_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=500)

    async def handle_get_stats(self, request: web.Request) -> web.Response:
        """
        Get routing statistics.

        GET /stats
        Response: {total_tasks_routed, total_tasks_failed, active_tasks, ...}
        """
        try:
            stats = self.router.get_routing_stats()
            return web.json_response(stats, status=200)

        except Exception as e:
            logger.error("get_stats_error", error=str(e), exc_info=True)
            error = ErrorResponse(error=str(e), error_code="INTERNAL_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=500)

    async def handle_health(self, request: web.Request) -> web.Response:
        """
        Health check endpoint.

        GET /health
        Response: HealthResponse
        """
        try:
            stats = self.router.get_routing_stats()

            # Determine health status
            devices_online = stats["devices_online"]
            devices_total = stats["devices_total"]

            if devices_online == 0:
                status = "unhealthy"
            elif devices_online < devices_total:
                status = "degraded"
            else:
                status = "healthy"

            health = HealthResponse(
                status=status,
                service="gpu-router",
                devices=devices_total,
                devices_online=devices_online,
                uptime_seconds=stats["uptime_seconds"],
            )

            http_status = 200 if status == "healthy" else 503
            return web.json_response(health.model_dump(mode='json'), status=http_status)

        except Exception as e:
            logger.error("health_check_error", error=str(e), exc_info=True)
            error = ErrorResponse(error=str(e), error_code="INTERNAL_ERROR")
            return web.json_response(error.model_dump(mode='json'), status=500)

    async def handle_prometheus_metrics(self, request: web.Request) -> web.Response:
        """
        Prometheus metrics endpoint.

        GET /metrics
        Response: Prometheus text format
        """
        try:
            # Update device metrics before returning
            self._update_device_metrics()

            metrics_output = generate_latest()
            return web.Response(
                body=metrics_output,
                content_type="text/plain; charset=utf-8",
            )

        except Exception as e:
            logger.error("prometheus_metrics_error", error=str(e), exc_info=True)
            return web.Response(text=f"Error: {e}", status=500)

    def _update_device_metrics(self):
        """Update Prometheus metrics for all devices."""
        for device_id, device in self.router.devices.items():
            DEVICE_MEMORY_AVAILABLE.labels(device=device_id).set(
                device.available_memory_gb
            )
            DEVICE_UTILIZATION.labels(device=device_id).set(device.utilization_percent)
            DEVICE_TASKS_ACTIVE.labels(device=device_id).set(device.current_tasks)

    def run(self, host: str = "0.0.0.0", port: int = 8018):
        """
        Run the GPU Router Service.

        Args:
            host: Host to bind to
            port: Port to listen on
        """
        logger.info("starting_gpu_router_service", host=host, port=port)
        web.run_app(self.app, host=host, port=port)


def main():
    """Main entry point."""
    # Configure structured logging
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    service = GPURouterService()
    service.run()


if __name__ == "__main__":
    main()
