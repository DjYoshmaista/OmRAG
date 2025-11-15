"""
Consolidation Service - Main Entry Point

Provides HTTP API for triggering and monitoring consolidation tasks.
"""

import asyncio
from typing import Any, Dict, Optional

from aiohttp import web
import structlog

from config import load_config
from tasks import consolidate_episodes_task, cleanup_old_episodes_task, analyze_clusters_task
from consolidator import Consolidator


# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()


class ConsolidationService:
    """Main service class for Consolidation Service API."""

    def __init__(self):
        self.config = load_config()
        self.app = web.Application()
        self._setup_routes()

    def _setup_routes(self):
        """Setup HTTP routes."""
        # Core consolidation endpoints
        self.app.router.add_post("/consolidate", self.trigger_consolidation)
        self.app.router.add_post("/consolidate/sync", self.consolidate_sync)

        # Task management
        self.app.router.add_get("/tasks/{task_id}", self.get_task_status)
        self.app.router.add_get("/tasks", self.list_tasks)

        # Maintenance
        self.app.router.add_post("/cleanup", self.trigger_cleanup)
        self.app.router.add_post("/analyze", self.trigger_analysis)

        # Monitoring
        self.app.router.add_get("/health", self.health_check)
        self.app.router.add_get("/metrics", self.get_metrics)
        self.app.router.add_get("/stats", self.get_stats)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        # Check Celery broker connection
        try:
            from tasks import app as celery_app
            inspect = celery_app.control.inspect()
            active_workers = inspect.active()
            celery_healthy = active_workers is not None
        except Exception as e:
            logger.error("Celery health check failed", error=str(e))
            celery_healthy = False

        status = "healthy" if celery_healthy else "degraded"

        return web.json_response({
            "service": "consolidation",
            "version": "0.1.0",
            "status": status,
            "celery_connected": celery_healthy,
            "scheduler_enabled": self.config.scheduling.enable_scheduler,
        })

    async def trigger_consolidation(self, request: web.Request) -> web.Response:
        """
        Trigger consolidation task (async via Celery).

        Request body:
        {
            "time_window_hours": 24,
            "max_episodes": 1000
        }

        Response:
        {
            "task_id": "abc-123-def",
            "status": "pending",
            "message": "Consolidation task started"
        }
        """
        try:
            data = await request.json() if request.body_exists else {}
            time_window_hours = data.get("time_window_hours", 24)
            max_episodes = data.get("max_episodes")

            # Trigger async task
            task = consolidate_episodes_task.delay(
                time_window_hours=time_window_hours,
                max_episodes=max_episodes
            )

            logger.info(
                "Consolidation task triggered",
                task_id=task.id,
                time_window=time_window_hours
            )

            return web.json_response({
                "task_id": task.id,
                "status": "pending",
                "message": "Consolidation task started",
                "time_window_hours": time_window_hours,
            })

        except Exception as e:
            logger.error("Error triggering consolidation", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def consolidate_sync(self, request: web.Request) -> web.Response:
        """
        Run consolidation synchronously (blocks until complete).

        Request body:
        {
            "time_window_hours": 24,
            "max_episodes": 1000
        }
        """
        try:
            data = await request.json() if request.body_exists else {}
            time_window_hours = data.get("time_window_hours", 24)
            max_episodes = data.get("max_episodes")

            logger.info("Starting synchronous consolidation")

            # Run consolidation directly
            consolidator = Consolidator(self.config)
            result = await consolidator.consolidate(
                time_window_hours=time_window_hours,
                max_episodes=max_episodes
            )
            await consolidator.close()

            return web.json_response({
                "status": "completed",
                **result
            })

        except Exception as e:
            logger.error("Error in synchronous consolidation", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_task_status(self, request: web.Request) -> web.Response:
        """
        Get status of a consolidation task.

        URL: /tasks/{task_id}
        """
        task_id = request.match_info['task_id']

        try:
            from tasks import app as celery_app
            from celery.result import AsyncResult

            result = AsyncResult(task_id, app=celery_app)

            response = {
                "task_id": task_id,
                "status": result.state,
            }

            if result.ready():
                if result.successful():
                    response["result"] = result.result
                else:
                    response["error"] = str(result.info)
            elif result.state == 'PROGRESS':
                response["progress"] = result.info

            return web.json_response(response)

        except Exception as e:
            logger.error("Error getting task status", task_id=task_id, error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def list_tasks(self, request: web.Request) -> web.Response:
        """
        List recent consolidation tasks.

        Query params:
        - limit: Max tasks to return (default: 10)
        - status: Filter by status
        """
        try:
            from tasks import app as celery_app

            limit = int(request.query.get('limit', 10))
            status_filter = request.query.get('status')

            inspect = celery_app.control.inspect()

            # Get active tasks
            active = inspect.active()
            scheduled = inspect.scheduled()
            reserved = inspect.reserved()

            tasks = []

            # Collect active tasks
            if active:
                for worker, task_list in active.items():
                    for task in task_list[:limit]:
                        if not status_filter or status_filter == 'active':
                            tasks.append({
                                "task_id": task['id'],
                                "name": task['name'],
                                "status": "active",
                                "worker": worker,
                            })

            # Collect scheduled tasks
            if scheduled:
                for worker, task_list in scheduled.items():
                    for task in task_list[:limit]:
                        if not status_filter or status_filter == 'scheduled':
                            tasks.append({
                                "task_id": task['request']['id'],
                                "name": task['request']['name'],
                                "status": "scheduled",
                                "worker": worker,
                            })

            return web.json_response({
                "tasks": tasks[:limit],
                "count": len(tasks[:limit]),
            })

        except Exception as e:
            logger.error("Error listing tasks", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def trigger_cleanup(self, request: web.Request) -> web.Response:
        """
        Trigger cleanup task.

        Request body:
        {
            "days_old": 90
        }
        """
        try:
            data = await request.json() if request.body_exists else {}
            days_old = data.get("days_old", 90)

            task = cleanup_old_episodes_task.delay(days_old=days_old)

            return web.json_response({
                "task_id": task.id,
                "status": "pending",
                "message": f"Cleanup task started for episodes older than {days_old} days",
            })

        except Exception as e:
            logger.error("Error triggering cleanup", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def trigger_analysis(self, request: web.Request) -> web.Response:
        """Trigger cluster analysis task."""
        try:
            task = analyze_clusters_task.delay()

            return web.json_response({
                "task_id": task.id,
                "status": "pending",
                "message": "Cluster analysis task started",
            })

        except Exception as e:
            logger.error("Error triggering analysis", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_metrics(self, request: web.Request) -> web.Response:
        """Get consolidation metrics."""
        try:
            from tasks import app as celery_app

            inspect = celery_app.control.inspect()
            stats = inspect.stats()

            metrics = {
                "workers": len(stats) if stats else 0,
                "scheduler_enabled": self.config.scheduling.enable_scheduler,
            }

            return web.json_response({"metrics": metrics})

        except Exception as e:
            logger.error("Error getting metrics", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_stats(self, request: web.Request) -> web.Response:
        """Get consolidation statistics."""
        # This would query semantic memory for principle stats
        # and episodic memory for consolidation history

        stats = {
            "total_consolidations": "N/A",
            "total_principles_generated": "N/A",
            "avg_episodes_per_consolidation": "N/A",
            "avg_principles_per_consolidation": "N/A",
        }

        return web.json_response({"statistics": stats})

    def run(self):
        """Run the service."""
        logger.info(
            "Starting Consolidation Service",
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
    service = ConsolidationService()
    service.run()


if __name__ == "__main__":
    main()
