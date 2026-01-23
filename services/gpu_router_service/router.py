"""GPU routing logic and decision engine."""
import structlog
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, deque
import asyncio

from models import (
    GPUDevice,
    TaskRequirements,
    RouteDecision,
    TaskRelease,
    GPUMetrics,
)

logger = structlog.get_logger(__name__)


class GPURouter:
    """Intelligent GPU routing engine with adaptive learning."""

    def __init__(self):
        """Initialize GPU router with device registry and performance benchmarks."""
        # Device state management
        self.devices: Dict[str, GPUDevice] = {
            "arc-a770": GPUDevice(
                device_id="arc-a770",
                device_type="intel_arc",
                total_memory_gb=16.0,
                available_memory_gb=16.0,
                status="online",
            ),
            "tesla-p4": GPUDevice(
                device_id="tesla-p4",
                device_type="nvidia_tesla",
                total_memory_gb=8.0,
                available_memory_gb=8.0,
                status="online",
            ),
        }

        # Performance benchmarks (empirically measured or estimated)
        # Format: device_id -> model_name -> {tokens_per_sec, startup_ms}
        self.benchmarks = {
            "arc-a770": {
                "llama-3-8b": {"tokens_per_sec": 45, "startup_ms": 2000},
                "llama-3-70b": {"tokens_per_sec": 12, "startup_ms": 5000},
                "mistral-7b": {"tokens_per_sec": 50, "startup_ms": 1800},
                "mistral-7b-instruct": {"tokens_per_sec": 50, "startup_ms": 1800},
                "embedding": {"batch_512_ms": 150},
            },
            "tesla-p4": {
                "llama-3-8b": {"tokens_per_sec": 32, "startup_ms": 2500},
                "llama-3-70b": {"tokens_per_sec": 8, "startup_ms": 6000},
                "mistral-7b": {"tokens_per_sec": 35, "startup_ms": 2200},
                "mistral-7b-instruct": {"tokens_per_sec": 35, "startup_ms": 2200},
                "embedding": {"batch_512_ms": 200},
            },
            "cpu": {
                "llama-3-8b": {"tokens_per_sec": 5, "startup_ms": 5000},
                "mistral-7b": {"tokens_per_sec": 6, "startup_ms": 4500},
                "embedding": {"batch_512_ms": 800},
            },
        }

        # Task history for adaptive routing (last 1000 tasks per device)
        self.task_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))

        # Active task tracking
        self.active_tasks: Dict[str, Dict] = {}  # task_id -> {device, start_time, requirements}

        # Performance metrics
        self.routing_latencies: deque = deque(maxlen=100)  # Last 100 routing decisions
        self.total_tasks_routed = 0
        self.total_tasks_failed = 0

        # Start time for uptime tracking
        self.start_time = datetime.utcnow()

        logger.info(
            "gpu_router_initialized",
            devices=list(self.devices.keys()),
            benchmarks_loaded=len(self.benchmarks),
        )

    async def route_task(self, task: TaskRequirements) -> RouteDecision:
        """
        Route task to optimal GPU device.

        Algorithm:
        1. Filter devices by memory availability
        2. Score candidates based on multiple factors
        3. Select best device + fallback
        4. Allocate resources
        5. Return routing decision

        Args:
            task: Task requirements

        Returns:
            RouteDecision with assigned device and metadata
        """
        start_time = datetime.utcnow()
        logger.info(
            "routing_task",
            task_id=task.task_id,
            task_type=task.task_type,
            model=task.model_name,
            required_memory_gb=task.estimated_memory_gb,
        )

        try:
            # Phase 1: Filter by memory availability
            candidates = self._filter_by_memory(task)

            if not candidates:
                logger.warning(
                    "no_devices_available",
                    task_id=task.task_id,
                    required_memory=task.estimated_memory_gb,
                )
                self.total_tasks_failed += 1
                return self._cpu_fallback_decision(task)

            # Phase 2: Score candidates
            scored_candidates: List[Tuple[str, float, Dict]] = []
            for device_id in candidates:
                score, scoring_details = await self._score_device(device_id, task)
                scored_candidates.append((device_id, score, scoring_details))

            # Sort by score (highest first)
            scored_candidates.sort(key=lambda x: x[1], reverse=True)

            # Phase 3: Select best device + fallback
            best_device_id, best_score, scoring_details = scored_candidates[0]
            fallback_device_id = (
                scored_candidates[1][0] if len(scored_candidates) > 1 else "cpu"
            )

            # Phase 4: Allocate resources
            device = self.devices[best_device_id]
            device.available_memory_gb -= task.estimated_memory_gb
            device.current_tasks += 1

            # Track active task
            self.active_tasks[task.task_id] = {
                "device": best_device_id,
                "start_time": datetime.utcnow(),
                "requirements": task,
            }

            # Phase 5: Estimate latency
            estimated_latency = self._estimate_latency(best_device_id, task)

            # Create decision
            decision = RouteDecision(
                task_id=task.task_id,
                assigned_device=best_device_id,
                device_type=device.device_type,
                estimated_latency_ms=estimated_latency,
                confidence=best_score,
                fallback_device=fallback_device_id,
                reason=f"Best fit: {best_score:.3f} score, {device.available_memory_gb:.1f}GB available after allocation",
                scoring_details=scoring_details,
            )

            # Record metrics
            routing_time_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
            self.routing_latencies.append(routing_time_ms)
            self.total_tasks_routed += 1

            logger.info(
                "task_routed",
                task_id=task.task_id,
                assigned_device=best_device_id,
                score=best_score,
                routing_latency_ms=routing_time_ms,
                estimated_task_latency_ms=estimated_latency,
            )

            return decision

        except Exception as e:
            logger.error("routing_error", task_id=task.task_id, error=str(e), exc_info=True)
            self.total_tasks_failed += 1
            return self._cpu_fallback_decision(task, error=str(e))

    def _filter_by_memory(self, task: TaskRequirements) -> List[str]:
        """
        Filter devices with sufficient available memory.

        Args:
            task: Task requirements

        Returns:
            List of device IDs with sufficient memory
        """
        candidates = []
        required_memory = task.estimated_memory_gb

        for device_id, device in self.devices.items():
            # Skip CPU (handled separately as fallback)
            if device.device_type == "cpu":
                continue

            # Check device status and memory
            if (
                device.status == "online"
                and device.available_memory_gb >= required_memory
            ):
                candidates.append(device_id)
                logger.debug(
                    "device_candidate",
                    device_id=device_id,
                    available_memory=device.available_memory_gb,
                    required_memory=required_memory,
                )
            else:
                logger.debug(
                    "device_filtered",
                    device_id=device_id,
                    status=device.status,
                    available_memory=device.available_memory_gb,
                    required_memory=required_memory,
                )

        return candidates

    async def _score_device(
        self, device_id: str, task: TaskRequirements
    ) -> Tuple[float, Dict[str, float]]:
        """
        Score device for task (0.0-1.0, higher is better).

        Weighted factors:
        - Memory headroom: 30%
        - Current load: 20%
        - Performance benchmark: 40%
        - Priority preference: 10%

        Args:
            device_id: Device to score
            task: Task requirements

        Returns:
            Tuple of (total_score, scoring_details_dict)
        """
        device = self.devices[device_id]
        scoring_details = {}

        # Factor 1: Memory headroom (30% weight)
        # More available memory = better score
        memory_utilization = (
            device.total_memory_gb - device.available_memory_gb
        ) / device.total_memory_gb
        memory_score = 1.0 - memory_utilization
        scoring_details["memory_headroom"] = memory_score
        weighted_memory = memory_score * 0.3

        # Factor 2: Current load (20% weight)
        # Fewer concurrent tasks = better score
        load_score = 1.0 / (1.0 + device.current_tasks)
        scoring_details["current_load"] = load_score
        weighted_load = load_score * 0.2

        # Factor 3: Performance benchmark (40% weight)
        # Higher tokens/sec = better score
        perf_score = 0.5  # Default if no benchmark
        if task.task_type == "llm_generation":
            benchmark = self.benchmarks.get(device_id, {}).get(
                task.model_name,
                self.benchmarks.get(device_id, {}).get("llama-3-8b", {}),  # Fallback
            )
            if benchmark and "tokens_per_sec" in benchmark:
                # Normalize to 0-1 range (assume max 60 t/s)
                perf_score = min(benchmark["tokens_per_sec"] / 60.0, 1.0)
        elif task.task_type == "embedding":
            benchmark = self.benchmarks.get(device_id, {}).get("embedding", {})
            if benchmark and "batch_512_ms" in benchmark:
                # Lower latency = better (normalize: 100ms=1.0, 1000ms=0.1)
                perf_score = min(100.0 / benchmark["batch_512_ms"], 1.0)

        scoring_details["performance_benchmark"] = perf_score
        weighted_perf = perf_score * 0.4

        # Factor 4: Priority preference (10% weight)
        pref_score = 0.0
        if task.prefer_device == device_id:
            pref_score = 1.0
        elif task.priority == "high" and device.current_tasks == 0:
            pref_score = 0.5  # Bonus for idle device on high-priority task

        scoring_details["priority_preference"] = pref_score
        weighted_pref = pref_score * 0.1

        # Total score
        total_score = weighted_memory + weighted_load + weighted_perf + weighted_pref
        scoring_details["total_score"] = total_score

        logger.debug(
            "device_scored",
            device_id=device_id,
            task_id=task.task_id,
            total_score=total_score,
            memory=memory_score,
            load=load_score,
            performance=perf_score,
            preference=pref_score,
        )

        return total_score, scoring_details

    def _estimate_latency(self, device_id: str, task: TaskRequirements) -> float:
        """
        Estimate task latency in milliseconds.

        Args:
            device_id: Device to execute on
            task: Task requirements

        Returns:
            Estimated latency in milliseconds
        """
        if task.task_type == "llm_generation":
            benchmark = self.benchmarks.get(device_id, {}).get(
                task.model_name,
                self.benchmarks.get(device_id, {}).get("llama-3-8b", {}),
            )
            if benchmark:
                startup_ms = benchmark.get("startup_ms", 2000)
                tokens_per_sec = benchmark.get("tokens_per_sec", 30)
                # Estimate generating 512 tokens (configurable via task metadata)
                expected_tokens = task.metadata.get("expected_tokens", 512)
                generation_ms = (expected_tokens / tokens_per_sec) * 1000
                return startup_ms + generation_ms

        elif task.task_type == "embedding":
            benchmark = self.benchmarks.get(device_id, {}).get("embedding", {})
            if benchmark:
                return benchmark.get("batch_512_ms", 200)

        # Fallback default
        return 5000.0

    def _cpu_fallback_decision(
        self, task: TaskRequirements, error: Optional[str] = None
    ) -> RouteDecision:
        """
        Create CPU fallback decision when no GPU available.

        Args:
            task: Task requirements
            error: Optional error message

        Returns:
            RouteDecision for CPU execution
        """
        reason = "No GPU available with sufficient memory"
        if error:
            reason += f" (error: {error})"

        return RouteDecision(
            task_id=task.task_id,
            assigned_device="cpu",
            device_type="cpu",
            estimated_latency_ms=self._estimate_latency("cpu", task),
            confidence=0.3,  # Low confidence for CPU fallback
            fallback_device=None,
            reason=reason,
        )

    async def release_task(self, release: TaskRelease) -> Dict:
        """
        Release GPU resources after task completion.

        Args:
            release: Task release information

        Returns:
            Dict with release status
        """
        try:
            device_id = release.device_id

            # Skip if CPU (no resources to release)
            if device_id == "cpu":
                logger.debug("cpu_task_released", task_id=release.task_id)
                return {"status": "released", "device_id": "cpu"}

            # Check if device exists
            if device_id not in self.devices:
                logger.warning(
                    "unknown_device_release", device_id=device_id, task_id=release.task_id
                )
                return {"status": "error", "error": f"Unknown device: {device_id}"}

            # Release memory
            device = self.devices[device_id]
            device.available_memory_gb += release.memory_gb
            device.current_tasks = max(0, device.current_tasks - 1)

            # Update task history
            if release.task_id in self.active_tasks:
                task_info = self.active_tasks[release.task_id]
                execution_time = (
                    datetime.utcnow() - task_info["start_time"]
                ).total_seconds() * 1000

                self.task_history[device_id].append(
                    {
                        "task_id": release.task_id,
                        "success": release.success,
                        "execution_time_ms": release.execution_time_ms or execution_time,
                        "tokens_generated": release.tokens_generated,
                        "timestamp": datetime.utcnow(),
                    }
                )

                del self.active_tasks[release.task_id]

            logger.info(
                "task_released",
                task_id=release.task_id,
                device_id=device_id,
                memory_released_gb=release.memory_gb,
                success=release.success,
                available_memory_gb=device.available_memory_gb,
                current_tasks=device.current_tasks,
            )

            return {
                "status": "released",
                "device_id": device_id,
                "available_memory_gb": device.available_memory_gb,
                "current_tasks": device.current_tasks,
            }

        except Exception as e:
            logger.error(
                "release_error", task_id=release.task_id, error=str(e), exc_info=True
            )
            return {"status": "error", "error": str(e)}

    async def get_device_status(
        self, device_id: Optional[str] = None
    ) -> Dict[str, GPUDevice]:
        """
        Get status of one or all devices.

        Args:
            device_id: Optional specific device ID

        Returns:
            Dict of device_id -> GPUDevice
        """
        if device_id:
            if device_id in self.devices:
                return {device_id: self.devices[device_id]}
            return {}

        return self.devices.copy()

    async def update_metrics(self, metrics: GPUMetrics):
        """
        Update device metrics (called by monitoring agents or GPU services).

        Args:
            metrics: Updated GPU metrics
        """
        try:
            device_id = metrics.device_id

            if device_id not in self.devices:
                logger.warning("metrics_unknown_device", device_id=device_id)
                return

            device = self.devices[device_id]

            # Update device state
            device.available_memory_gb = (
                metrics.memory_total_gb - metrics.memory_used_gb
            )
            device.utilization_percent = metrics.utilization_percent
            device.temperature_celsius = metrics.temperature_celsius
            device.power_draw_watts = metrics.power_draw_watts

            # Update benchmarks if we have performance data
            if metrics.tokens_per_second and metrics.tokens_per_second > 0:
                # Update benchmarks for adaptive routing (simplified - would need model context)
                logger.debug(
                    "performance_update",
                    device_id=device_id,
                    tokens_per_sec=metrics.tokens_per_second,
                    avg_latency_ms=metrics.avg_latency_ms,
                )

            logger.debug(
                "metrics_updated",
                device_id=device_id,
                memory_available_gb=device.available_memory_gb,
                utilization_percent=device.utilization_percent,
            )

        except Exception as e:
            logger.error(
                "metrics_update_error", device_id=metrics.device_id, error=str(e)
            )

    def get_routing_stats(self) -> Dict:
        """
        Get routing statistics for monitoring.

        Returns:
            Dict with routing statistics
        """
        avg_routing_latency = (
            sum(self.routing_latencies) / len(self.routing_latencies)
            if self.routing_latencies
            else 0.0
        )

        uptime_seconds = (datetime.utcnow() - self.start_time).total_seconds()

        return {
            "total_tasks_routed": self.total_tasks_routed,
            "total_tasks_failed": self.total_tasks_failed,
            "active_tasks": len(self.active_tasks),
            "avg_routing_latency_ms": avg_routing_latency,
            "uptime_seconds": uptime_seconds,
            "devices_online": sum(
                1 for d in self.devices.values() if d.status == "online"
            ),
            "devices_total": len(self.devices),
        }
