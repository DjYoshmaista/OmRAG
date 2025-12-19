"""
Memory Manager Service - Main Entry Point

Provides HTTP API for RL-powered memory management decisions.
The RL agent learns to optimize:
- Episode consolidation timing
- Retrieval parameter tuning
- Cache warming strategies
- Memory cleanup policies
"""
import httpx
import asyncio
import logging
import os
import numpy as np
from typing import Any, Dict, Optional
from datetime import datetime
from config import load_config
from aiohttp import web
import time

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
    AsyncCircuitBreaker,
    CircuitOpenError,
    AuthMiddleware,
    APIKeyAuth,
    RateLimitMiddleware,
)
from rl_agent import RLMemoryAgent

# Configure structured logging
configure_logging(
    service_name="memory-manager",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("memory-manager")

# Set service info
set_service_info("memory-manager", "1.0.0", tier="orchestration")
set_service_health("memory-manager", True)




@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="memory-manager",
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
            service="memory-manager",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="memory-manager",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="memory-manager",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)


class MemoryManagerService:
    """Main service class for Memory Manager API."""

    def __init__(self):
        self.config = load_config()

        # Initialize RL agent
        model_path = self.config.model_path if os.path.exists(self.config.model_path) else None
        self.agent = RLMemoryAgent(self.config.rl, model_path)

        # Current state tracking
        self.current_state = None
        self.last_action = None
        self.last_action_time = None

        # HTTP clients for memory services
        self.http_client = httpx.AsyncClient(timeout=10.0)
        self.breaker = AsyncCircuitBreaker(
            failure_threshold=3,
            recovery_timeout=20.0,
            success_threshold=1,
            expected_exceptions=(httpx.HTTPError, httpx.RequestError),
        )
        self.retry_attempts = 3
        self.retry_backoff_seconds = 0.2

        # Setup aiohttp application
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
        self._setup_cleanup()

    def _setup_routes(self):
        """Setup HTTP routes."""
        # Core RL endpoints
        self.app.router.add_post("/action/predict", self.predict_action)
        self.app.router.add_post("/feedback", self.provide_feedback)
        self.app.router.add_post("/state/update", self.update_state)
        self.app.router.add_get("/state/current", self.get_current_state)

        # Training endpoints
        self.app.router.add_post("/train", self.train_agent)
        self.app.router.add_post("/model/save", self.save_model)
        self.app.router.add_post("/model/load", self.load_model)

        # Metrics and monitoring
        self.app.router.add_get("/metrics", self.get_metrics)
        self.app.router.add_get("/health", self.health_check)

        # Auto-decision endpoint (polls memory services and decides)
        self.app.router.add_post("/decide", self.auto_decide)

    def _setup_cleanup(self):
        """Setup cleanup handlers."""
        async def cleanup(app):
            await self.http_client.aclose()

        self.app.on_cleanup.append(cleanup)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        return web.json_response({
            "service": "memory_manager",
            "version": "0.1.0",
            "status": "healthy",
            "agent_initialized": self.agent.model is not None,
            "current_state": self.current_state.tolist() if self.current_state is not None else None,
            "last_action": self.last_action,
            "last_action_time": self.last_action_time.isoformat() if self.last_action_time else None,
        })

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    async def predict_action(self, request: web.Request) -> web.Response:
        """
        Predict best action given current state.

        Request body:
        {
            "state": [working_mem_usage, episodic_size, semantic_size,
                     cache_hit_rate, task_success_rate, time_since_consolidation,
                     avg_quality]
        }

        Response:
        {
            "action": 0-5,
            "action_name": "no_action" | "trigger_consolidation" | ...,
            "state": [...],
            "timestamp": "..."
        }
        """
        try:
            data = await request.json()
            state = np.array(data["state"], dtype=np.float32)

            # Predict action
            action, _ = self.agent.predict_action(state)
            action_name = self.agent.interpret_action(action)

            # Update tracking
            self.current_state = state
            self.last_action = action
            self.last_action_time = datetime.utcnow()

            logger.info(
                "Action predicted",
                action=action,
                action_name=action_name,
                state=state.tolist(),
            )

            return web.json_response({
                "action": int(action),
                "action_name": action_name,
                "state": state.tolist(),
                "timestamp": self.last_action_time.isoformat(),
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error predicting action", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def provide_feedback(self, request: web.Request) -> web.Response:
        """
        Provide reward feedback for training.

        Request body:
        {
            "state": [...],
            "action": 0-5,
            "reward": -10.0 to 10.0,
            "next_state": [...],
            "done": false
        }

        This endpoint stores feedback for future training.
        """
        try:
            data = await request.json()

            # Log feedback for potential training
            logger.info(
                "Feedback received",
                action=data["action"],
                reward=data["reward"],
                done=data.get("done", False),
            )

            # In a production system, this would store to a replay buffer
            # For now, we just acknowledge receipt

            return web.json_response({
                "success": True,
                "message": "Feedback recorded",
            })

        except Exception as e:
            logger.error("Error processing feedback", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def update_state(self, request: web.Request) -> web.Response:
        """
        Update current state from real system metrics.

        Request body:
        {
            "working_memory_usage": 0-100,
            "episodic_memory_size": 0-1000000,
            "semantic_memory_size": 0-100000,
            "cache_hit_rate": 0.0-1.0,
            "task_success_rate": 0.0-1.0,
            "time_since_consolidation": 0-1000000,
            "avg_episode_quality": 0.0-1.0
        }
        """
        try:
            data = await request.json()

            state = self.agent.update_state(
                working_memory_usage=data["working_memory_usage"],
                episodic_memory_size=data["episodic_memory_size"],
                semantic_memory_size=data["semantic_memory_size"],
                cache_hit_rate=data["cache_hit_rate"],
                task_success_rate=data["task_success_rate"],
                time_since_consolidation=data["time_since_consolidation"],
                avg_episode_quality=data["avg_episode_quality"],
            )

            self.current_state = state

            logger.info("State updated", state=state.tolist())

            return web.json_response({
                "success": True,
                "state": state.tolist(),
            })

        except KeyError as e:
            logger.error("Missing required field", field=str(e))
            return web.json_response(
                {"error": f"Missing required field: {str(e)}"},
                status=400,
            )
        except Exception as e:
            logger.error("Error updating state", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_current_state(self, request: web.Request) -> web.Response:
        """Get current state."""
        if self.current_state is None:
            return web.json_response({
                "state": None,
                "message": "No state set yet",
            })

        return web.json_response({
            "state": self.current_state.tolist(),
            "last_action": self.last_action,
            "last_action_name": self.agent.interpret_action(self.last_action) if self.last_action is not None else None,
            "last_action_time": self.last_action_time.isoformat() if self.last_action_time else None,
        })

    async def train_agent(self, request: web.Request) -> web.Response:
        """
        Train the RL agent.

        Request body:
        {
            "total_timesteps": 10000
        }
        """
        try:
            data = await request.json()
            total_timesteps = data.get("total_timesteps", 10000)

            logger.info("Starting training", timesteps=total_timesteps)

            # Run training in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                self.agent.train,
                total_timesteps,
            )

            logger.info("Training completed")

            return web.json_response({
                "success": True,
                "message": f"Training completed for {total_timesteps} timesteps",
                "metrics": self.agent.get_metrics(),
            })

        except Exception as e:
            logger.error("Error training agent", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def save_model(self, request: web.Request) -> web.Response:
        """Save RL model to disk."""
        try:
            data = await request.json()
            path = data.get("path", self.config.model_path)

            # Ensure directory exists
            os.makedirs(os.path.dirname(path), exist_ok=True)

            self.agent.save_model(path)

            return web.json_response({
                "success": True,
                "path": path,
            })

        except Exception as e:
            logger.error("Error saving model", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def load_model(self, request: web.Request) -> web.Response:
        """Load RL model from disk."""
        try:
            data = await request.json()
            path = data.get("path", self.config.model_path)

            self.agent.load_model(path)

            return web.json_response({
                "success": True,
                "path": path,
            })

        except Exception as e:
            logger.error("Error loading model", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_metrics(self, request: web.Request) -> web.Response:
        """Get training metrics."""
        metrics = self.agent.get_metrics()

        return web.json_response({
            "metrics": metrics,
            "current_state": self.current_state.tolist() if self.current_state is not None else None,
        })

    async def auto_decide(self, request: web.Request) -> web.Response:
        """
        Automatically fetch metrics from memory services and make a decision.

        This endpoint polls all memory services, constructs state, and predicts action.
        """
        try:
            # Fetch metrics from all memory services
            working_mem_metrics = await self._fetch_metrics(
                f"{self.config.memory_services.working_memory_url}/health"
            )
            episodic_mem_metrics = await self._fetch_metrics(
                f"{self.config.memory_services.episodic_memory_url}/health"
            )
            semantic_mem_metrics = await self._fetch_metrics(
                f"{self.config.memory_services.semantic_memory_url}/health"
            )

            # Construct state from metrics
            state = self.agent.update_state(
                working_memory_usage=working_mem_metrics.get("memory_usage_percent", 10.0),
                episodic_memory_size=episodic_mem_metrics.get("total_episodes", 0),
                semantic_memory_size=semantic_mem_metrics.get("total_principles", 0),
                cache_hit_rate=working_mem_metrics.get("cache_hit_rate", 0.5),
                task_success_rate=0.5,  # Would come from executor service
                time_since_consolidation=0.0,  # Would track this
                avg_episode_quality=episodic_mem_metrics.get("avg_quality", 0.5),
            )

            # Predict action
            action, _ = self.agent.predict_action(state)
            action_name = self.agent.interpret_action(action)

            # Update tracking
            self.current_state = state
            self.last_action = action
            self.last_action_time = datetime.utcnow()

            logger.info(
                "Auto-decision made",
                action=action,
                action_name=action_name,
                state=state.tolist(),
            )

            return web.json_response({
                "action": int(action),
                "action_name": action_name,
                "state": state.tolist(),
                "timestamp": self.last_action_time.isoformat(),
                "recommendations": self._get_action_recommendations(action),
            })

        except Exception as e:
            logger.error("Error in auto-decide", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def _fetch_metrics(self, url: str) -> Dict[str, Any]:
        """Fetch metrics from a service endpoint."""
        try:
            last_error: Optional[Exception] = None

            async def do_request():
                resp = await self.http_client.get(url)
                resp.raise_for_status()
                return resp

            for attempt in range(1, self.retry_attempts + 1):
                try:
                    response = await self.breaker.call(do_request)
                    return response.json()
                except CircuitOpenError:
                    raise
                except Exception as exc:
                    last_error = exc
                    if attempt == self.retry_attempts:
                        break
                    backoff = self.retry_backoff_seconds * (2 ** (attempt - 1))
                    logger.warning(
                        "fetch_metrics_retry",
                        url=url,
                        attempt=attempt,
                        max_attempts=self.retry_attempts,
                        backoff=backoff,
                        error=str(exc),
                    )
                    await asyncio.sleep(backoff)

            if last_error:
                raise last_error
            raise RuntimeError("fetch_metrics retry loop exhausted without response")
        except Exception as e:
            logger.warning("Failed to fetch metrics", url=url, error=str(e))
            return {}

    def _get_action_recommendations(self, action: int) -> Dict[str, Any]:
        """Get actionable recommendations based on RL decision."""
        recommendations = {
            0: {
                "action": "No action needed",
                "description": "System is operating optimally, continue monitoring",
            },
            1: {
                "action": "Trigger consolidation",
                "description": "Cluster similar episodes and generate principles",
                "api_call": f"{self.config.memory_services.episodic_memory_url}/consolidate",
            },
            2: {
                "action": "Increase retrieval K",
                "description": "Increase number of retrieved episodes for better context",
                "parameter": "retrieval_k",
                "suggested_value": "increase by 5",
            },
            3: {
                "action": "Decrease retrieval K",
                "description": "Decrease retrieval count to improve latency",
                "parameter": "retrieval_k",
                "suggested_value": "decrease by 5",
            },
            4: {
                "action": "Warm cache",
                "description": "Prefetch frequently accessed episodes and principles",
                "api_call": f"{self.config.memory_services.working_memory_url}/warm_cache",
            },
            5: {
                "action": "Clear old working memory",
                "description": "Clean up expired sessions and old data",
                "api_call": f"{self.config.memory_services.working_memory_url}/cleanup",
            },
        }

        return recommendations.get(action, {"action": "Unknown", "description": "Unknown action"})

    def run(self):
        """Run the service."""
        logger.info(
            "Starting Memory Manager Service",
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
    service = MemoryManagerService()
    service.run()


if __name__ == "__main__":
    main()
