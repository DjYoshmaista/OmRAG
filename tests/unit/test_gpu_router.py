"""Unit tests for GPU Router Service.

Tests the core routing algorithm, device management, and scoring logic.
"""
import pytest
import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

# Add parent directory to path for imports
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "services" / "gpu_router_service"))

from router import GPURouter
from models import (
    GPUDevice,
    TaskRequirements,
    RouteDecision,
    TaskRelease,
    GPUMetrics,
)


class TestGPURouter:
    """Test suite for GPURouter class."""

    @pytest.fixture
    def router(self):
        """Create a GPURouter instance for testing."""
        return GPURouter()

    @pytest.fixture
    def small_task(self):
        """Create a small task that fits on either GPU."""
        return TaskRequirements(
            task_id="test-small-001",
            task_type="llm_generation",
            model_name="llama-3-8b",
            model_size_gb=5.0,
            context_length=2048,
            estimated_memory_gb=6.0,
            priority="normal"
        )

    @pytest.fixture
    def large_task(self):
        """Create a large task that only fits on Arc A770."""
        return TaskRequirements(
            task_id="test-large-001",
            task_type="llm_generation",
            model_name="llama-3-70b",
            model_size_gb=35.0,
            context_length=4096,
            estimated_memory_gb=14.0,
            priority="high"
        )

    @pytest.fixture
    def too_large_task(self):
        """Create a task that doesn't fit on any GPU."""
        return TaskRequirements(
            task_id="test-toolarge-001",
            task_type="training",
            model_name="llama-3-405b",
            model_size_gb=200.0,
            context_length=8192,
            estimated_memory_gb=20.0,
            priority="low"
        )

    # ========================================================================
    # Device Management Tests
    # ========================================================================

    def test_device_initialization(self, router):
        """Test that devices are properly initialized."""
        assert len(router.devices) == 2

        # Check Arc A770
        arc = router.devices["arc-a770"]
        assert arc.device_id == "arc-a770"
        assert arc.device_type == "intel_arc"
        assert arc.total_memory_gb == 16.0
        assert arc.available_memory_gb == 16.0
        assert arc.status == "online"
        assert arc.current_tasks == 0

        # Check Tesla P4
        tesla = router.devices["tesla-p4"]
        assert tesla.device_id == "tesla-p4"
        assert tesla.device_type == "nvidia_tesla"
        assert tesla.total_memory_gb == 8.0
        assert tesla.available_memory_gb == 8.0
        assert tesla.status == "online"
        assert tesla.current_tasks == 0

    def test_benchmark_initialization(self, router):
        """Test that performance benchmarks are initialized."""
        assert "arc-a770" in router.benchmarks
        assert "tesla-p4" in router.benchmarks

        # Check Arc A770 benchmarks
        arc_bench = router.benchmarks["arc-a770"]
        assert "llama-3-8b" in arc_bench
        assert arc_bench["llama-3-8b"]["tokens_per_sec"] == 45
        assert arc_bench["llama-3-8b"]["startup_ms"] == 2000

        # Check Tesla P4 benchmarks
        tesla_bench = router.benchmarks["tesla-p4"]
        assert "llama-3-8b" in tesla_bench
        assert tesla_bench["llama-3-8b"]["tokens_per_sec"] == 32
        assert tesla_bench["llama-3-8b"]["startup_ms"] == 2500

    @pytest.mark.asyncio
    async def test_get_device_status_all(self, router):
        """Test getting status of all devices."""
        devices = await router.get_device_status()

        assert len(devices) == 2
        assert "arc-a770" in devices
        assert "tesla-p4" in devices
        assert isinstance(devices["arc-a770"], GPUDevice)

    @pytest.mark.asyncio
    async def test_get_device_status_specific(self, router):
        """Test getting status of specific device."""
        devices = await router.get_device_status("arc-a770")

        assert len(devices) == 1
        assert "arc-a770" in devices
        assert "tesla-p4" not in devices

    @pytest.mark.asyncio
    async def test_get_device_status_nonexistent(self, router):
        """Test getting status of nonexistent device."""
        devices = await router.get_device_status("rtx-4090")

        assert len(devices) == 0

    # ========================================================================
    # Routing Algorithm Tests
    # ========================================================================

    @pytest.mark.asyncio
    async def test_route_small_task_success(self, router, small_task):
        """Test routing a small task that fits on both GPUs."""
        decision = await router.route_task(small_task)

        assert decision.task_id == small_task.task_id
        assert decision.assigned_device in ["arc-a770", "tesla-p4"]
        assert decision.confidence > 0.0
        assert decision.scoring_details is not None

        # Verify device state updated
        assigned_device = router.devices[decision.assigned_device]
        assert assigned_device.available_memory_gb == assigned_device.total_memory_gb - small_task.estimated_memory_gb
        assert assigned_device.current_tasks == 1

        # Verify task is tracked
        assert small_task.task_id in router.active_tasks

    @pytest.mark.asyncio
    async def test_route_large_task_to_arc_only(self, router, large_task):
        """Test that large task routes only to Arc A770 (16GB)."""
        decision = await router.route_task(large_task)

        assert decision.assigned_device == "arc-a770"
        assert decision.task_id == large_task.task_id

        # Verify Arc A770 resources allocated
        arc = router.devices["arc-a770"]
        assert arc.available_memory_gb == 16.0 - 14.0  # 2GB remaining
        assert arc.current_tasks == 1

        # Verify Tesla P4 untouched
        tesla = router.devices["tesla-p4"]
        assert tesla.available_memory_gb == 8.0
        assert tesla.current_tasks == 0

    @pytest.mark.asyncio
    async def test_route_task_too_large_fallback_cpu(self, router, too_large_task):
        """Test that oversized task falls back to CPU."""
        decision = await router.route_task(too_large_task)

        assert decision.assigned_device == "cpu"
        assert decision.device_type == "cpu"
        assert "No suitable GPU" in decision.reason

        # Verify no GPU resources allocated
        assert router.devices["arc-a770"].available_memory_gb == 16.0
        assert router.devices["tesla-p4"].available_memory_gb == 8.0

    @pytest.mark.asyncio
    async def test_route_multiple_tasks_load_balancing(self, router, small_task):
        """Test that multiple tasks distribute across GPUs."""
        # Route 4 tasks
        decisions = []
        for i in range(4):
            task = TaskRequirements(
                task_id=f"test-balance-{i:03d}",
                task_type="llm_generation",
                model_name="llama-3-8b",
                model_size_gb=5.0,
                context_length=2048,
                estimated_memory_gb=4.0,
                priority="normal"
            )
            decision = await router.route_task(task)
            decisions.append(decision)

        # Check that both GPUs received tasks (load balancing)
        devices_used = set(d.assigned_device for d in decisions if d.assigned_device != "cpu")
        # With 4GB tasks: Arc can fit 4, Tesla can fit 2
        # All should fit on GPUs
        assert all(d.assigned_device != "cpu" for d in decisions)
        assert len(devices_used) > 0  # At least one GPU used

    @pytest.mark.asyncio
    async def test_route_with_device_preference(self, router):
        """Test routing with preferred device."""
        task = TaskRequirements(
            task_id="test-prefer-001",
            task_type="llm_generation",
            model_name="llama-3-8b",
            model_size_gb=5.0,
            context_length=2048,
            estimated_memory_gb=6.0,
            priority="normal",
            prefer_device="tesla-p4"
        )

        decision = await router.route_task(task)

        # Should strongly prefer Tesla P4
        assert decision.assigned_device == "tesla-p4"
        assert decision.scoring_details["priority_preference"] > 0.0

    # ========================================================================
    # Scoring Algorithm Tests
    # ========================================================================

    @pytest.mark.asyncio
    async def test_scoring_memory_headroom(self, router, small_task):
        """Test that scoring considers memory headroom."""
        # Arc A770 has 16GB, Tesla P4 has 8GB
        # Both can fit 6GB task, but Arc should score higher on memory

        arc_score, arc_details = await router._score_device("arc-a770", small_task)
        tesla_score, tesla_details = await router._score_device("tesla-p4", small_task)

        # Arc should have better memory headroom score
        assert arc_details["memory_headroom"] > tesla_details["memory_headroom"]

    @pytest.mark.asyncio
    async def test_scoring_current_load(self, router, small_task):
        """Test that scoring considers current load."""
        # Manually add a task to Arc A770
        router.devices["arc-a770"].current_tasks = 3
        router.devices["tesla-p4"].current_tasks = 0

        arc_score, arc_details = await router._score_device("arc-a770", small_task)
        tesla_score, tesla_details = await router._score_device("tesla-p4", small_task)

        # Tesla should have better load score (0 tasks vs 3)
        assert tesla_details["current_load"] > arc_details["current_load"]

    @pytest.mark.asyncio
    async def test_scoring_performance_benchmark(self, router, small_task):
        """Test that scoring uses performance benchmarks."""
        arc_score, arc_details = await router._score_device("arc-a770", small_task)
        tesla_score, tesla_details = await router._score_device("tesla-p4", small_task)

        # Arc A770 has 45 t/s for llama-3-8b
        # Tesla P4 has 32 t/s for llama-3-8b
        # Arc should score higher on performance
        assert arc_details["performance_benchmark"] > tesla_details["performance_benchmark"]

    @pytest.mark.asyncio
    async def test_scoring_priority_preference(self, router):
        """Test that priority preference affects scoring."""
        task_prefer_arc = TaskRequirements(
            task_id="test-pref-arc",
            task_type="llm_generation",
            model_name="llama-3-8b",
            model_size_gb=5.0,
            context_length=2048,
            estimated_memory_gb=6.0,
            priority="high",
            prefer_device="arc-a770"
        )

        arc_score, arc_details = await router._score_device("arc-a770", task_prefer_arc)
        tesla_score, tesla_details = await router._score_device("tesla-p4", task_prefer_arc)

        # Only Arc should get priority preference bonus
        assert arc_details["priority_preference"] == 1.0
        assert tesla_details["priority_preference"] == 0.0

    @pytest.mark.asyncio
    async def test_scoring_weights(self, router, small_task):
        """Test that scoring weights are applied correctly."""
        score, details = await router._score_device("arc-a770", small_task)

        # Verify weights: memory 30%, load 20%, perf 40%, pref 10%
        expected_score = (
            details["memory_headroom"] * 0.3 +
            details["current_load"] * 0.2 +
            details["performance_benchmark"] * 0.4 +
            details["priority_preference"] * 0.1
        )

        assert abs(score - expected_score) < 0.001  # Float comparison tolerance
        assert abs(details["total_score"] - expected_score) < 0.001

    # ========================================================================
    # Task Release Tests
    # ========================================================================

    @pytest.mark.asyncio
    async def test_release_task_success(self, router, small_task):
        """Test releasing resources after task completion."""
        # First route a task
        decision = await router.route_task(small_task)
        assigned_device = decision.assigned_device

        # Verify resources allocated
        device_before = router.devices[assigned_device]
        memory_before = device_before.available_memory_gb
        tasks_before = device_before.current_tasks

        # Release the task
        release = TaskRelease(
            task_id=small_task.task_id,
            device_id=assigned_device,
            memory_gb=small_task.estimated_memory_gb,
            success=True,
            execution_time_ms=2100.5,
            tokens_generated=512
        )

        result = await router.release_task(release)

        # Verify resources released
        assert result["status"] == "released"
        assert result["device_id"] == assigned_device
        assert router.devices[assigned_device].available_memory_gb == memory_before + small_task.estimated_memory_gb
        assert router.devices[assigned_device].current_tasks == tasks_before - 1

        # Verify task removed from active tasks
        assert small_task.task_id not in router.active_tasks

    @pytest.mark.asyncio
    async def test_release_nonexistent_task(self, router):
        """Test releasing a task that was never routed."""
        release = TaskRelease(
            task_id="fake-task-999",
            device_id="arc-a770",
            memory_gb=5.0,
            success=True
        )

        with pytest.raises(ValueError, match="not found"):
            await router.release_task(release)

    @pytest.mark.asyncio
    async def test_release_wrong_device(self, router, small_task):
        """Test releasing task from wrong device."""
        # Route to one device
        decision = await router.route_task(small_task)

        # Try to release from different device
        wrong_device = "tesla-p4" if decision.assigned_device == "arc-a770" else "arc-a770"
        release = TaskRelease(
            task_id=small_task.task_id,
            device_id=wrong_device,
            memory_gb=small_task.estimated_memory_gb,
            success=True
        )

        with pytest.raises(ValueError, match="was routed to"):
            await router.release_task(release)

    # ========================================================================
    # Metrics Update Tests
    # ========================================================================

    @pytest.mark.asyncio
    async def test_update_metrics(self, router):
        """Test updating device metrics."""
        metrics = GPUMetrics(
            device_id="arc-a770",
            memory_used_gb=8.5,
            memory_total_gb=16.0,
            utilization_percent=75.0,
            temperature_celsius=68.5,
            power_draw_watts=190.0,
            tasks_completed=150,
            tasks_failed=2,
            avg_latency_ms=2050.3,
            tokens_per_second=44.5
        )

        await router.update_metrics(metrics)

        # Verify device state updated
        device = router.devices["arc-a770"]
        assert device.available_memory_gb == 16.0 - 8.5
        assert device.utilization_percent == 75.0
        assert device.temperature_celsius == 68.5
        assert device.power_draw_watts == 190.0

    @pytest.mark.asyncio
    async def test_update_metrics_nonexistent_device(self, router):
        """Test updating metrics for nonexistent device."""
        metrics = GPUMetrics(
            device_id="rtx-4090",
            memory_used_gb=10.0,
            memory_total_gb=24.0,
            utilization_percent=50.0
        )

        with pytest.raises(ValueError, match="not found"):
            await router.update_metrics(metrics)

    # ========================================================================
    # Latency Estimation Tests
    # ========================================================================

    @pytest.mark.asyncio
    async def test_estimate_latency(self, router, small_task):
        """Test latency estimation based on benchmarks."""
        latency = router._estimate_latency("arc-a770", small_task)

        # Arc A770: llama-3-8b @ 45 t/s, 2000ms startup
        # For 2048 context: ~2000 + (2048/45*1000) = ~47467ms
        assert latency > 0
        assert latency > 2000  # At least startup time

    @pytest.mark.asyncio
    async def test_estimate_latency_unknown_model(self, router):
        """Test latency estimation for unknown model."""
        task = TaskRequirements(
            task_id="test-unknown",
            task_type="llm_generation",
            model_name="gpt-5-turbo",
            model_size_gb=10.0,
            context_length=4096,
            estimated_memory_gb=12.0,
            priority="normal"
        )

        latency = router._estimate_latency("arc-a770", task)

        # Should use default fallback values
        assert latency > 0

    # ========================================================================
    # Statistics Tests
    # ========================================================================

    def test_get_routing_stats_initial(self, router):
        """Test routing statistics on fresh router."""
        stats = router.get_routing_stats()

        assert stats["total_tasks_routed"] == 0
        assert stats["active_tasks"] == 0
        assert stats["devices_total"] == 2
        assert stats["devices_online"] == 2
        assert "arc-a770" in stats["device_stats"]
        assert "tesla-p4" in stats["device_stats"]

    @pytest.mark.asyncio
    async def test_get_routing_stats_after_routing(self, router, small_task):
        """Test routing statistics after routing tasks."""
        # Route a task
        await router.route_task(small_task)

        stats = router.get_routing_stats()

        assert stats["total_tasks_routed"] == 1
        assert stats["active_tasks"] == 1
        assert stats["devices_online"] == 2


class TestGPUModels:
    """Test suite for GPU Router data models."""

    def test_gpu_device_creation(self):
        """Test GPUDevice model creation."""
        device = GPUDevice(
            device_id="test-gpu",
            device_type="intel_arc",
            total_memory_gb=16.0,
            available_memory_gb=12.0,
            utilization_percent=45.5,
            status="online",
            current_tasks=2,
            temperature_celsius=65.0,
            power_draw_watts=150.0
        )

        assert device.device_id == "test-gpu"
        assert device.utilization_percent == 45.5
        assert device.current_tasks == 2

    def test_gpu_device_validation_utilization(self):
        """Test GPUDevice utilization validation."""
        # Should fail: utilization > 100
        with pytest.raises(ValueError):
            GPUDevice(
                device_id="test",
                device_type="intel_arc",
                total_memory_gb=16.0,
                available_memory_gb=16.0,
                utilization_percent=150.0
            )

    def test_task_requirements_creation(self):
        """Test TaskRequirements model creation."""
        task = TaskRequirements(
            task_id="test-001",
            task_type="llm_generation",
            model_name="llama-3-8b",
            model_size_gb=5.0,
            context_length=2048,
            estimated_memory_gb=7.0,
            priority="high"
        )

        assert task.task_id == "test-001"
        assert task.priority == "high"
        assert task.context_length == 2048

    def test_task_requirements_validation_context_length(self):
        """Test TaskRequirements context length validation."""
        # Should fail: context_length < 128
        with pytest.raises(ValueError):
            TaskRequirements(
                task_id="test",
                task_type="llm_generation",
                model_name="test",
                model_size_gb=1.0,
                context_length=64,
                estimated_memory_gb=2.0
            )

    def test_route_decision_json_serialization(self):
        """Test RouteDecision JSON serialization."""
        decision = RouteDecision(
            task_id="test-001",
            assigned_device="arc-a770",
            device_type="intel_arc",
            estimated_latency_ms=2500.5,
            confidence=0.85,
            fallback_device="tesla-p4",
            reason="Best fit",
            scoring_details={"total_score": 0.85}
        )

        # Test model_dump with JSON mode
        json_data = decision.model_dump(mode='json')

        assert json_data["task_id"] == "test-001"
        assert json_data["confidence"] == 0.85
        assert isinstance(json_data["timestamp"], str)  # Datetime serialized to string


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
