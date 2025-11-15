"""
FastAPI integration for metrics and structured logging.

This module provides middleware and utilities to integrate Prometheus metrics
and structlog logging into FastAPI applications.
"""

from fastapi import FastAPI, Request, Response
from fastapi.responses import PlainTextResponse
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
import time
import structlog
from typing import Callable, Optional

from .metrics import (
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_IN_PROGRESS,
    SERVICE_UP,
    set_service_info,
)
from .logging_config import get_logger


class MetricsMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware for automatic HTTP metrics collection.

    Tracks request count, duration, and in-progress requests for all endpoints.
    """

    def __init__(self, app: FastAPI, service_name: str):
        super().__init__(app)
        self.service_name = service_name
        self.logger = get_logger(__name__)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and collect metrics.

        Args:
            request: FastAPI request
            call_next: Next middleware/handler

        Returns:
            Response from handler
        """
        method = request.method
        endpoint = request.url.path

        # Skip metrics endpoint to avoid recursion
        if endpoint == "/metrics":
            return await call_next(request)

        # Track in-progress requests
        HTTP_REQUESTS_IN_PROGRESS.labels(
            service=self.service_name,
            method=method,
            endpoint=endpoint
        ).inc()

        start_time = time.time()
        status_code = 500

        try:
            # Process request
            response = await call_next(request)
            status_code = response.status_code
            return response

        except Exception as e:
            self.logger.error(
                "request_failed",
                service=self.service_name,
                method=method,
                endpoint=endpoint,
                error=str(e),
                error_type=type(e).__name__
            )
            raise

        finally:
            # Calculate duration
            duration = time.time() - start_time

            # Record metrics
            HTTP_REQUEST_DURATION_SECONDS.labels(
                service=self.service_name,
                method=method,
                endpoint=endpoint
            ).observe(duration)

            HTTP_REQUESTS_TOTAL.labels(
                service=self.service_name,
                method=method,
                endpoint=endpoint,
                status=str(status_code)
            ).inc()

            HTTP_REQUESTS_IN_PROGRESS.labels(
                service=self.service_name,
                method=method,
                endpoint=endpoint
            ).dec()

            # Log request
            self.logger.info(
                "request_completed",
                service=self.service_name,
                method=method,
                endpoint=endpoint,
                status_code=status_code,
                duration=duration
            )


class StructlogMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware for request tracing with structlog.

    Adds request context (request_id, method, path) to all log messages
    during request processing.
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request with logging context.

        Args:
            request: FastAPI request
            call_next: Next middleware/handler

        Returns:
            Response from handler
        """
        # Generate request ID
        request_id = request.headers.get("X-Request-ID", f"{time.time()}")

        # Bind context for this request
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            client_host=request.client.host if request.client else "unknown"
        )

        try:
            response = await call_next(request)
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            return response

        finally:
            # Clear context after request
            structlog.contextvars.unbind_contextvars(
                "request_id", "method", "path", "client_host"
            )


def setup_monitoring(
    app: FastAPI,
    service_name: str,
    version: str = "1.0.0",
    **service_info
) -> None:
    """
    Set up monitoring (metrics and logging) for a FastAPI application.

    This function:
    1. Adds metrics collection middleware
    2. Adds structured logging middleware
    3. Registers /metrics endpoint
    4. Sets service info metrics
    5. Sets service health to UP

    Args:
        app: FastAPI application instance
        service_name: Name of the service
        version: Service version
        **service_info: Additional service information

    Usage:
        app = FastAPI(title="My Service")
        setup_monitoring(app, "my-service", version="1.0.0", environment="dev")
    """
    # Add middleware (order matters - added in reverse order of execution)
    app.add_middleware(StructlogMiddleware)
    app.add_middleware(MetricsMiddleware, service_name=service_name)

    # Register metrics endpoint
    @app.get("/metrics", response_class=PlainTextResponse, include_in_schema=False)
    async def metrics():
        """Prometheus metrics endpoint."""
        return generate_latest()

    # Set service information
    set_service_info(service_name, version, **service_info)

    # Set service as healthy
    SERVICE_UP.labels(service=service_name).set(1)

    logger = get_logger(__name__)
    logger.info(
        "monitoring_setup_complete",
        service=service_name,
        version=version,
        **service_info
    )


def add_health_endpoint(
    app: FastAPI,
    service_name: str,
    health_check_func: Optional[Callable] = None
) -> None:
    """
    Add a /health endpoint to the FastAPI application.

    Args:
        app: FastAPI application
        service_name: Name of the service
        health_check_func: Optional custom health check function

    Usage:
        async def custom_health_check():
            # Check database connection, etc.
            return {"database": "connected"}

        add_health_endpoint(app, "my-service", custom_health_check)
    """
    logger = get_logger(__name__)

    @app.get("/health", include_in_schema=True)
    async def health():
        """Health check endpoint."""
        health_data = {
            "service": service_name,
            "status": "healthy"
        }

        # Run custom health checks if provided
        if health_check_func:
            try:
                custom_data = await health_check_func()
                health_data.update(custom_data)
            except Exception as e:
                logger.error(
                    "health_check_failed",
                    service=service_name,
                    error=str(e)
                )
                health_data["status"] = "unhealthy"
                health_data["error"] = str(e)

        # Update service health metric
        is_healthy = health_data["status"] == "healthy"
        SERVICE_UP.labels(service=service_name).set(1 if is_healthy else 0)

        return health_data


# Export key functions
__all__ = [
    "MetricsMiddleware",
    "StructlogMiddleware",
    "setup_monitoring",
    "add_health_endpoint",
]
