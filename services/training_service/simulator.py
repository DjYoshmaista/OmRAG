import asyncio
import random
import math
from typing import Callable, Awaitable
from models import TrainingMetrics
import structlog

logger = structlog.get_logger()

class TrainingSimulator:
    """
    Simulates a model training loop with realistic metric progression.
    Used for prototyping the Training Service API without requiring GPUs.
    """
    
    def __init__(self):
        self.running_tasks = {}

    async def start_simulation(self, job_id: str, epochs: int, callback: Callable[[str, TrainingMetrics], Awaitable[None]]):
        """
        Starts an async simulation task for a specific job.
        """
        task = asyncio.create_task(self._simulation_loop(job_id, epochs, callback))
        self.running_tasks[job_id] = task
        return task

    async def cancel_simulation(self, job_id: str):
        """Cancels a running simulation."""
        if job_id in self.running_tasks:
            self.running_tasks[job_id].cancel()
            del self.running_tasks[job_id]
            return True
        return False

    async def _simulation_loop(self, job_id: str, epochs: int, callback: Callable[[str, TrainingMetrics], Awaitable[None]]):
        logger.info("simulation_started", job_id=job_id, epochs=epochs)
        
        # Initial metrics
        current_loss = 2.5
        current_accuracy = 0.10
        
        try:
            for epoch in range(1, epochs + 1):
                # Simulate processing time (1-3 seconds per epoch)
                await asyncio.sleep(random.uniform(1.0, 3.0))
                
                # Simulate metric improvement
                # Loss decays, Accuracy increases (logarithmic-ish)
                improvement_factor = 1.0 / (epoch + 0.5)
                noise = random.uniform(-0.05, 0.05)
                
                current_loss = max(0.1, current_loss * 0.85 + noise)
                current_accuracy = min(0.98, current_accuracy + (1 - current_accuracy) * 0.15 + noise)
                
                # Validation metrics slightly worse than train
                val_loss = current_loss * random.uniform(1.05, 1.2)
                val_accuracy = current_accuracy * random.uniform(0.9, 0.98)
                
                metrics = TrainingMetrics(
                    epoch=epoch,
                    loss=round(current_loss, 4),
                    accuracy=round(current_accuracy, 4),
                    val_loss=round(val_loss, 4),
                    val_accuracy=round(val_accuracy, 4)
                )
                
                await callback(job_id, metrics)
                logger.debug("simulation_epoch_completed", job_id=job_id, epoch=epoch, loss=metrics.loss)
            
            if job_id in self.running_tasks:
                del self.running_tasks[job_id]
                
        except asyncio.CancelledError:
            logger.info("simulation_cancelled", job_id=job_id)
            raise
        except Exception as e:
            logger.error("simulation_failed", job_id=job_id, error=str(e))
            if job_id in self.running_tasks:
                del self.running_tasks[job_id]
            raise
