"""
Meta-Planner Service

HTTP service for generating execution plans using retrieved episodes and principles.
Integrates LLM-based planning with memory retrieval and plan grounding.
"""

import os
import time
from dataclasses import asdict
from aiohttp import web
try:
    from services.meta_planner_service.config import load_config
    from services.meta_planner_service.planner import MetaPlanner
except ModuleNotFoundError:
    import os
    import sys
    sys.path.append(os.path.dirname(__file__))
    from config import load_config  # type: ignore
    from planner import MetaPlanner  # type: ignore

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
    service_name="meta-planner",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("meta-planner")

# Set service info
set_service_info("meta-planner", "1.0.0", tier="orchestration")
set_service_health("meta-planner", True)
config = load_config()

# Optional strict secret validation for non-template LLM providers
if config.llm.provider != "template":
    strict_secret = os.getenv("META_PLANNER_FAIL_ON_MISSING_LLM_KEY", "false").lower() == "true"
    if not config.llm.api_key:
        message = "META_PLANNER_LLM__API_KEY must be set when using non-template provider"
        if strict_secret:
            raise RuntimeError(message)
        logger.warning("llm_api_key_missing", message=message, provider=config.llm.provider)

@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="meta-planner",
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
            service="meta-planner",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="meta-planner",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="meta-planner",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)


class MetaPlannerService:
    """Meta-Planner HTTP service."""

    def __init__(self):
        self.planner = MetaPlanner(config)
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
        self.app.router.add_post("/plan", self.create_plan)
        self.app.router.add_post("/plan/validate", self.validate_plan)
        self.app.router.add_post("/plan/refine", self.refine_plan)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        return web.json_response({
            "service": "meta-planner",
            "version": "0.1.0",
            "status": "healthy",
            "llm_provider": config.llm.provider,
            "retrieval_enabled": {
                "episodes": config.planning.retrieve_episodes,
                "principles": config.planning.retrieve_principles
            },
            "grounding_enabled": config.planning.grounding_enabled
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
            "llm": {
                "provider": config.llm.provider,
                "model": config.llm.model,
                "max_tokens": config.llm.max_tokens,
                "temperature": config.llm.temperature
            },
            "planning": {
                "max_subtasks": config.planning.max_subtasks,
                "min_confidence": config.planning.min_confidence,
                "retrieve_episodes": config.planning.retrieve_episodes,
                "retrieve_principles": config.planning.retrieve_principles,
                "episodes_top_k": config.planning.episodes_top_k,
                "principles_top_k": config.planning.principles_top_k,
                "use_distillation": config.planning.use_distillation,
                "grounding_enabled": config.planning.grounding_enabled
            },
            "memory": {
                "episodic_memory_url": config.memory.episodic_memory_url,
                "semantic_memory_url": config.memory.semantic_memory_url,
                "distillation_url": config.memory.distillation_url,
                "embedding_url": config.memory.embedding_url
            }
        })

    async def create_plan(self, request: web.Request) -> web.Response:
        """
        Create execution plan for a problem.

        Request body:
        {
            "problem": "Problem description",
            "domain": "Optional domain",
            "category": "Optional category",
            "metadata": {"key": "value"}
        }

        Response:
        {
            "problem": "Problem description",
            "strategy": "High-level approach",
            "subtasks": [
                {
                    "description": "Step description",
                    "tool": "tool_name",
                    "parameters": {"key": "value"},
                    "expected_output": "Expected result",
                    "timeout": 30.0,
                    "retry_count": 3
                }
            ],
            "estimated_duration": 120.0,
            "confidence": 0.85,
            "grounding_context": {},
            "metadata": {}
        }
        """
        try:
            data = await request.json()

            # Validate required fields
            problem = data.get("problem")
            if not problem:
                return web.json_response(
                    {"error": "Missing required field: problem"},
                    status=400
                )

            # Extract optional fields
            domain = data.get("domain")
            category = data.get("category")
            metadata = data.get("metadata")

            logger.info(
                "create_plan_request",
                problem=problem[:100],
                domain=domain,
                category=category
            )

            # Create plan
            auth_header = request.headers.get("Authorization")
            plan = await self.planner.create_plan(
                problem=problem,
                domain=domain,
                category=category,
                metadata=metadata,
                auth_header=auth_header,
            )

            # Convert to dict
            plan_dict = asdict(plan)

            return web.json_response(plan_dict)

        except ValueError as e:
            logger.error("validation_error", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=400
            )
        except Exception as e:
            logger.error("plan_creation_error", error=str(e))
            return web.json_response(
                {"error": f"Failed to create plan: {str(e)}"},
                status=500
            )

    async def validate_plan(self, request: web.Request) -> web.Response:
        """
        Validate a plan against constraints.

        Request body:
        {
            "plan": {
                "strategy": "...",
                "subtasks": [...],
                "estimated_duration": 120.0,
                "confidence": 0.85
            },
            "problem": "Problem description"
        }

        Response:
        {
            "valid": true,
            "issues": [],
            "grounding_context": {}
        }
        """
        try:
            data = await request.json()

            plan_data = data.get("plan")
            problem = data.get("problem", "")

            if not plan_data:
                return web.json_response(
                    {"error": "Missing required field: plan"},
                    status=400
                )

            # Use grounder to validate
            grounding_context = self.planner.grounder.ground_plan(
                plan_data,
                problem
            )

            # Check for issues
            issues = []
            adjustments = grounding_context.get("adjustments", {})

            if adjustments.get("subtasks_truncated"):
                issues.append(
                    f"Plan exceeds maximum {config.planning.max_subtasks} subtasks"
                )

            if adjustments.get("low_confidence"):
                issues.append(
                    f"Plan confidence below minimum threshold {config.planning.min_confidence}"
                )

            # Validate subtask structure
            subtasks = plan_data.get("subtasks", [])
            for i, subtask in enumerate(subtasks):
                if not isinstance(subtask, dict):
                    issues.append(f"Subtask {i+1} is not a valid object")
                    continue

                if "description" not in subtask:
                    issues.append(f"Subtask {i+1} missing description")
                if "tool" not in subtask:
                    issues.append(f"Subtask {i+1} missing tool")
                if "parameters" not in subtask:
                    issues.append(f"Subtask {i+1} missing parameters")

            return web.json_response({
                "valid": len(issues) == 0,
                "issues": issues,
                "grounding_context": grounding_context
            })

        except Exception as e:
            logger.error("validation_error", error=str(e))
            return web.json_response(
                {"error": f"Validation failed: {str(e)}"},
                status=500
            )

    async def refine_plan(self, request: web.Request) -> web.Response:
        """
        Refine an existing plan based on feedback.

        Request body:
        {
            "original_plan": {...},
            "feedback": "What went wrong or needs improvement",
            "problem": "Original problem"
        }

        Response:
        Same as /plan endpoint
        """
        try:
            data = await request.json()

            original_plan = data.get("original_plan")
            feedback = data.get("feedback")
            problem = data.get("problem")

            if not all([original_plan, feedback, problem]):
                return web.json_response(
                    {"error": "Missing required fields: original_plan, feedback, problem"},
                    status=400
                )

            # Enhance problem description with feedback
            enhanced_problem = f"{problem}\n\nPrevious Attempt Feedback: {feedback}"

            # Create new plan with enhanced context
            plan = await self.planner.create_plan(
                problem=enhanced_problem,
                domain=data.get("domain"),
                category=data.get("category"),
                metadata={
                    "refinement": True,
                    "original_confidence": original_plan.get("confidence"),
                    "feedback": feedback
                }
            )

            plan_dict = asdict(plan)

            return web.json_response(plan_dict)

        except Exception as e:
            logger.error("refinement_error", error=str(e))
            return web.json_response(
                {"error": f"Failed to refine plan: {str(e)}"},
                status=500
            )

    async def start(self):
        """Start the service."""
        runner = web.AppRunner(self.app)
        await runner.setup()

        site = web.TCPSite(runner, config.host, config.port)
        await site.start()

        logger.info(
            "meta_planner_service_started",
            host=config.host,
            port=config.port,
            llm_provider=config.llm.provider
        )

    async def cleanup(self):
        """Cleanup resources."""
        await self.planner.close()


async def init_app() -> web.Application:
    """Initialize application."""
    service = MetaPlannerService()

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
        "starting_meta_planner_service",
        host=config.host,
        port=config.port,
        llm_provider=config.llm.provider,
        planning_config={
            "max_subtasks": config.planning.max_subtasks,
            "retrieve_episodes": config.planning.retrieve_episodes,
            "retrieve_principles": config.planning.retrieve_principles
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
