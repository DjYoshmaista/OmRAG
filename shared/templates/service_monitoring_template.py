"""
Service Monitoring Template for O-RAG Services

This template provides boilerplate code for integrating comprehensive monitoring
into new O-RAG services. Copy this template when creating new services to ensure
consistent monitoring, logging, and metrics collection.

Usage:
    1. Copy this template to your new service directory
    2. Replace {{SERVICE_NAME}}, {{SERVICE_PORT}}, {{SERVICE_TIER}} placeholders
    3. Add your service-specific endpoints and logic
    4. Ensure requirements.txt includes monitoring dependencies
"""

from aiohttp import web
import sys
import os
import time
from typing import Optional

# Import shared monitoring utilities
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../shared/utils/python"))
from shared.utils.python import (
    configure_logging,
    get_logger,
    EventLogger,
    get_metrics,
    get_metrics_content_type,
    set_service_info,
    set_service_health,
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_IN_PROGRESS,
)

# Configure structured logging
# Replace {{SERVICE_NAME}} with your service name (e.g., "my-new-service")
configure_logging(
    service_name="{{SERVICE_NAME}}",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("{{SERVICE_NAME}}")

# Set service metadata
# Replace {{SERVICE_TIER}} with appropriate tier:
# - "storage" for vector storage services
# - "ml" for ML/embedding services
# - "memory" for memory services (working, episodic, semantic)
# - "infrastructure" for caching, databases
# - "orchestration" for planning and execution
# - "intelligence" for consolidation and distillation
set_service_info("{{SERVICE_NAME}}", "1.0.0", tier="{{SERVICE_TIER}}")
set_service_health("{{SERVICE_NAME}}", True)


@web.middleware
async def metrics_middleware(request, handler):
    """
    Middleware to track HTTP request metrics.

    Automatically tracks:
    - Request counts by method and endpoint
    - Request duration histograms
    - In-progress request gauges
    - HTTP status codes
    """
    method = request.method
    path = request.path

    # Track in-progress requests
    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="{{SERVICE_NAME}}",
        method=method,
        endpoint=path
    ).inc()

    start_time = time.time()
    status = 500  # Default to error

    try:
        response = await handler(request)
        status = response.status
        return response
    except web.HTTPException as e:
        status = e.status
        raise
    except Exception as e:
        logger.error("request_failed",
                    method=method,
                    path=path,
                    error=str(e))
        raise
    finally:
        # Record metrics
        duration = time.time() - start_time

        HTTP_REQUESTS_TOTAL.labels(
            service="{{SERVICE_NAME}}",
            method=method,
            endpoint=path,
            status=status
        ).inc()

        HTTP_REQUEST_DURATION_SECONDS.labels(
            service="{{SERVICE_NAME}}",
            method=method,
            endpoint=path
        ).observe(duration)

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="{{SERVICE_NAME}}",
            method=method,
            endpoint=path
        ).dec()


class {{SERVICE_CLASS_NAME}}:
    """
    Template service class with integrated monitoring.

    Replace {{SERVICE_CLASS_NAME}} with your service class name
    (e.g., MyNewService).
    """

    def __init__(self):
        """Initialize service with monitoring middleware."""
        self.app = web.Application(middlewares=[metrics_middleware])
        self._setup_routes()

        logger.info("service_initialized",
                   service="{{SERVICE_NAME}}")
        event_logger.log_event(
            "service_started",
            category="lifecycle",
            metadata={"service": "{{SERVICE_NAME}}"}
        )

    def _setup_routes(self):
        """Configure HTTP routes including monitoring endpoints."""
        self.app.router.add_get('/health', self.health)
        self.app.router.add_get('/metrics', self.metrics)

        # Add your service-specific routes here
        # Example:
        # self.app.router.add_post('/api/v1/process', self.process)
        # self.app.router.add_get('/api/v1/status', self.get_status)

    async def health(self, request: web.Request) -> web.Response:
        """
        Health check endpoint.

        Returns:
            200 OK if service is healthy
            503 Service Unavailable if unhealthy
        """
        try:
            # Add service-specific health checks here
            # Example: Check database connectivity, external dependencies, etc.

            health_status = {
                "status": "healthy",
                "service": "{{SERVICE_NAME}}",
                "version": "1.0.0"
            }

            return web.json_response(health_status)

        except Exception as e:
            logger.error("health_check_failed", error=str(e))
            set_service_health("{{SERVICE_NAME}}", False)

            return web.json_response(
                {"status": "unhealthy", "error": str(e)},
                status=503
            )

    async def metrics(self, request: web.Request) -> web.Response:
        """
        Prometheus metrics endpoint.

        Returns:
            Prometheus-formatted metrics text
        """
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    # ========================================================================
    # Service-Specific Methods
    # ========================================================================
    # Add your service methods below

    async def example_endpoint(self, request: web.Request) -> web.Response:
        """
        Example endpoint showing monitoring patterns.

        Demonstrates:
        - Structured logging
        - Event logging for actionable events
        - Error handling with logging
        """
        try:
            # Parse request
            data = await request.json()

            # Log the request
            logger.info("processing_request",
                       endpoint="example",
                       data_size=len(str(data)))

            # Your service logic here
            result = {"message": "Example response"}

            # Log successful processing
            logger.info("request_processed",
                       endpoint="example",
                       success=True)

            return web.json_response(result)

        except ValueError as e:
            # Log validation errors
            logger.warning("invalid_request",
                          endpoint="example",
                          error=str(e))
            return web.json_response(
                {"error": "Invalid request data"},
                status=400
            )

        except Exception as e:
            # Log and track unexpected errors
            logger.error("processing_failed",
                        endpoint="example",
                        error=str(e),
                        error_type=type(e).__name__)

            # Log actionable event for critical errors
            event_logger.log_event(
                "critical_processing_error",
                category="error",
                actionable=True,
                severity="high",
                metadata={
                    "endpoint": "example",
                    "error": str(e),
                    "error_type": type(e).__name__
                }
            )

            return web.json_response(
                {"error": "Internal server error"},
                status=500
            )


def main():
    """
    Service entry point.

    Replace {{SERVICE_PORT}} with your service's port number.
    Recommended port allocation:
    - 8001-8002: Storage tier
    - 8003-8005: Memory tier
    - 8006: Infrastructure tier
    - 8007-8011: Orchestration tier
    - 8012+: Monitoring and future services
    """
    # Read configuration from environment
    host = os.getenv("{{SERVICE_NAME_UPPER}}_HOST", "0.0.0.0")
    port = int(os.getenv("{{SERVICE_NAME_UPPER}}_PORT", "{{SERVICE_PORT}}"))

    logger.info("starting_service",
               service="{{SERVICE_NAME}}",
               host=host,
               port=port)

    # Initialize service
    service = {{SERVICE_CLASS_NAME}}()

    # Run web server
    web.run_app(
        service.app,
        host=host,
        port=port,
        access_log=None  # We use structured logging instead
    )


if __name__ == "__main__":
    main()


# ============================================================================
# Template Usage Checklist
# ============================================================================
#
# When creating a new service from this template:
#
# [ ] Replace all {{SERVICE_NAME}} placeholders (e.g., "my-new-service")
# [ ] Replace all {{SERVICE_NAME_UPPER}} placeholders (e.g., "MY_NEW_SERVICE")
# [ ] Replace {{SERVICE_CLASS_NAME}} (e.g., "MyNewService")
# [ ] Replace {{SERVICE_PORT}} with assigned port number
# [ ] Replace {{SERVICE_TIER}} with appropriate tier
# [ ] Add service-specific configuration to config.py
# [ ] Add service-specific routes to _setup_routes()
# [ ] Implement service-specific logic
# [ ] Update health() with service-specific checks
# [ ] Add service to docker-compose.yml
# [ ] Add service to monitoring/prometheus/prometheus.yml
# [ ] Update monitoring aggregator service tier configuration
# [ ] Create service README with API documentation
# [ ] Add integration tests
# [ ] Update COMPREHENSIVE_REFERENCE.md
#
# ============================================================================
