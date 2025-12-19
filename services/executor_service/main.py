"""
Executor Service

HTTP service for executing plans and tracking execution trajectories.
"""
from dataclasses import asdict
from pathlib import Path
import time
import os
from aiohttp import web
from config import load_config
from executor import PlanExecutor

config = load_config()
from tools import create_tool_registry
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

# Configure structured logging
configure_logging(
    service_name="executor",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("executor")

# Set service info
set_service_info("executor", "1.0.0", tier="orchestration")
set_service_health("executor", True)




@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="executor",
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
            service="executor",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="executor",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="executor",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)


class ExecutorService:
    """Executor HTTP service."""

    def __init__(self):
        # Create workspace directory
        workspace_path = Path(config.workspace_dir)
        workspace_path.mkdir(parents=True, exist_ok=True)

        # Initialize tool registry and executor
        self.tool_registry = create_tool_registry(config)
        self.executor = PlanExecutor(config, self.tool_registry)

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
        """Configure HTTP routes."""
        self.app.router.add_get("/health", self.health_check)
        self.app.router.add_get("/metrics", self.metrics)
        self.app.router.add_get("/config", self.get_config)
        self.app.router.add_get("/tools", self.list_tools)
        self.app.router.add_post("/execute", self.execute_plan)
        self.app.router.add_post("/execute/tool", self.execute_tool)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        return web.json_response({
            "service": "executor",
            "version": "0.1.0",
            "status": "healthy",
            "tools": {
                "total": len(self.tool_registry.tools),
                "enabled": len(self.tool_registry.list_tools())
            },
            "config": {
                "file_operations": config.tool.enable_file_operations,
                "code_execution": config.tool.enable_code_execution,
                "web_operations": config.tool.enable_web_fetch,
                "parallel_execution": config.execution.parallel_execution
            }
        })

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    async def get_config(self, request: web.Request) -> web.Response:
        """Get service configuration."""
        return web.json_response({
            "tool": {
                "enable_file_operations": config.tool.enable_file_operations,
                "enable_code_execution": config.tool.enable_code_execution,
                "enable_web_search": config.tool.enable_web_search,
                "enable_web_fetch": config.tool.enable_web_fetch,
                "code_timeout": config.tool.code_timeout,
                "web_timeout": config.tool.web_timeout
            },
            "execution": {
                "max_retries": config.execution.max_retries,
                "retry_delay": config.execution.retry_delay,
                "max_execution_time": config.execution.max_execution_time,
                "store_trajectories": config.execution.store_trajectories,
                "parallel_execution": config.execution.parallel_execution,
                "continue_on_error": config.execution.continue_on_error
            },
            "memory": {
                "episodic_memory_url": config.memory.episodic_memory_url,
                "working_memory_url": config.memory.working_memory_url
            }
        })

    async def list_tools(self, request: web.Request) -> web.Response:
        """List available tools."""
        tools = self.tool_registry.list_tools()

        return web.json_response({
            "tools": [
                {
                    "name": name,
                    "description": description
                }
                for name, description in tools.items()
            ],
            "count": len(tools)
        })

    async def execute_plan(self, request: web.Request) -> web.Response:
        """
        Execute a plan from Meta-Planner.

        Request body:
        {
            "plan": {
                "problem": "...",
                "strategy": "...",
                "subtasks": [
                    {
                        "description": "...",
                        "tool": "tool_name",
                        "parameters": {},
                        "expected_output": "...",
                        "timeout": 30.0,
                        "retry_count": 3
                    }
                ],
                "estimated_duration": 120.0,
                "confidence": 0.85
            },
            "session_id": "optional_session_id",
            "metadata": {"key": "value"}
        }

        Response:
        {
            "execution_id": "uuid",
            "success": true,
            "steps": [
                {
                    "step_number": 1,
                    "description": "...",
                    "tool": "...",
                    "success": true,
                    "output": "...",
                    "duration": 1.5,
                    "retry_count": 0
                }
            ],
            "total_duration": 15.3,
            "error": "",
            "metadata": {}
        }
        """
        try:
            data = await request.json()

            # Validate required fields
            plan = data.get("plan")
            if not plan:
                return web.json_response(
                    {"error": "Missing required field: plan"},
                    status=400
                )

            session_id = data.get("session_id")
            metadata = data.get("metadata")

            logger.info(
                "execute_plan_request",
                plan_id=plan.get("metadata", {}).get("id"),
                subtasks_count=len(plan.get("subtasks", [])),
                session_id=session_id
            )

            # Execute plan
            auth_header = request.headers.get("Authorization")
            result = await self.executor.execute_plan(
                plan=plan,
                session_id=session_id,
                metadata=metadata,
                auth_header=auth_header,
            )

            # Convert to dict for JSON response
            result_dict = asdict(result)

            return web.json_response(result_dict)

        except ValueError as e:
            logger.error("validation_error", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=400
            )
        except Exception as e:
            logger.error("execution_error", error=str(e))
            return web.json_response(
                {"error": f"Execution failed: {str(e)}"},
                status=500
            )

    async def execute_tool(self, request: web.Request) -> web.Response:
        """
        Execute a single tool directly (for testing/debugging).

        Request body:
        {
            "tool": "tool_name",
            "parameters": {
                "param1": "value1"
            }
        }

        Response:
        {
            "success": true,
            "output": "...",
            "error": "",
            "metadata": {}
        }
        """
        try:
            data = await request.json()

            tool_name = data.get("tool")
            parameters = data.get("parameters", {})

            if not tool_name:
                return web.json_response(
                    {"error": "Missing required field: tool"},
                    status=400
                )

            logger.info(
                "execute_tool_request",
                tool=tool_name,
                parameters=parameters
            )

            # Get tool
            try:
                tool = self.tool_registry.get(tool_name)
            except ValueError as e:
                return web.json_response(
                    {"error": str(e)},
                    status=404
                )

            # Execute tool
            result = await tool.execute(parameters)

            return web.json_response({
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "metadata": result.metadata
            })

        except Exception as e:
            logger.error("tool_execution_error", error=str(e))
            return web.json_response(
                {"error": f"Tool execution failed: {str(e)}"},
                status=500
            )

    async def cleanup(self):
        """Cleanup resources."""
        await self.executor.close()


async def init_app() -> web.Application:
    """Initialize application."""
    service = ExecutorService()

    # Setup cleanup
    async def cleanup_context(app):
        yield
        await service.cleanup()

    service.app.cleanup_ctx.append(cleanup_context)

    return service.app


def main():
    """Run the service."""
    import sys

    # Configure log level
    if config.log_level == "DEBUG":
        structlog.configure(
            processors=[
                structlog.processors.add_log_level,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.dev.ConsoleRenderer()
            ]
        )

    logger.info(
        "starting_executor_service",
        host=config.host,
        port=config.port,
        workspace_dir=config.workspace_dir,
        tools_enabled={
            "file_operations": config.tool.enable_file_operations,
            "code_execution": config.tool.enable_code_execution,
            "web_operations": config.tool.enable_web_fetch
        }
    )

    try:
        web.run_app(
            init_app(),
            host=config.host,
            port=config.port,
            access_log=None  # Use structured logging instead
        )
    except KeyboardInterrupt:
        logger.info("service_stopped")
        sys.exit(0)


if __name__ == "__main__":
    main()
