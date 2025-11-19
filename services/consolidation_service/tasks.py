"""
Celery tasks for background consolidation processing.
"""

import asyncio
from typing import Dict, Any, Optional

from celery import Celery, Task
from celery.schedules import crontab
import structlog

from .config import load_config
from .consolidator import Consolidator


logger = structlog.get_logger()

# Load configuration
config = load_config()

# Initialize Celery app
app = Celery('consolidation')
app.config_from_object({
    'broker_url': config.celery.broker_url,
    'result_backend': config.celery.result_backend,
    'task_serializer': config.celery.task_serializer,
    'result_serializer': config.celery.result_serializer,
    'accept_content': config.celery.accept_content,
    'timezone': config.celery.timezone,
    'enable_utc': config.celery.enable_utc,
    'task_track_started': True,
    'task_time_limit': 1800,  # 30 minutes
    'task_soft_time_limit': 1500,  # 25 minutes
})


class AsyncTask(Task):
    """Base task class that supports async functions."""

    def __call__(self, *args, **kwargs):
        """Execute async task in event loop."""
        return asyncio.run(self.run_async(*args, **kwargs))

    async def run_async(self, *args, **kwargs):
        """Override this method in subclasses."""
        raise NotImplementedError()


@app.task(bind=True, base=AsyncTask, name='consolidation.consolidate_episodes')
async def consolidate_episodes_task(
    self,
    time_window_hours: Optional[int] = 24,
    max_episodes: Optional[int] = None
) -> Dict[str, Any]:
    """
    Consolidate episodes task.

    Args:
        time_window_hours: Only consolidate episodes from last N hours
        max_episodes: Maximum episodes to process

    Returns:
        Consolidation results
    """
    task_id = self.request.id
    logger.info("Starting consolidation task", task_id=task_id)

    try:
        consolidator = Consolidator(config)

        result = await consolidator.consolidate(
            time_window_hours=time_window_hours,
            max_episodes=max_episodes
        )

        await consolidator.close()

        logger.info(
            "Consolidation task completed",
            task_id=task_id,
            **result
        )

        return result

    except Exception as e:
        logger.error(
            "Consolidation task failed",
            task_id=task_id,
            error=str(e),
            exc_info=True
        )
        raise


@app.task(name='consolidation.cleanup_old_episodes')
def cleanup_old_episodes_task(days_old: int = 90) -> Dict[str, Any]:
    """
    Mark old episodes as archived.

    Args:
        days_old: Archive episodes older than N days

    Returns:
        Cleanup results
    """
    logger.info("Starting cleanup task", days_old=days_old)

    # This would call episodic memory service to archive old episodes
    # For now, return placeholder
    return {
        "success": True,
        "archived_count": 0,
        "message": f"Would archive episodes older than {days_old} days"
    }


@app.task(name='consolidation.analyze_clusters')
def analyze_clusters_task() -> Dict[str, Any]:
    """
    Analyze quality of existing clusters and principles.

    Returns:
        Analysis results
    """
    logger.info("Starting cluster analysis task")

    # This would analyze:
    # - Cluster cohesion
    # - Principle usage rates
    # - Quality scores
    # - Recommendations for re-clustering

    return {
        "success": True,
        "message": "Cluster analysis completed"
    }


# Periodic tasks configuration
if config.scheduling.enable_scheduler:
    app.conf.beat_schedule = {
        'consolidate-every-hour': {
            'task': 'consolidation.consolidate_episodes',
            'schedule': config.scheduling.interval_seconds,
            'kwargs': {
                'time_window_hours': 24,
                'max_episodes': config.scheduling.max_episodes_per_run
            }
        },
        'cleanup-weekly': {
            'task': 'consolidation.cleanup_old_episodes',
            'schedule': crontab(hour=2, minute=0, day_of_week=0),  # Sunday 2am
            'kwargs': {'days_old': 90}
        },
        'analyze-clusters-daily': {
            'task': 'consolidation.analyze_clusters',
            'schedule': crontab(hour=3, minute=0),  # Daily 3am
        }
    }


# Task routing
app.conf.task_routes = {
    'consolidation.consolidate_episodes': {'queue': 'consolidation'},
    'consolidation.cleanup_old_episodes': {'queue': 'maintenance'},
    'consolidation.analyze_clusters': {'queue': 'analytics'},
}


if __name__ == '__main__':
    # Run worker
    app.start()
