# GPU Router Service: Complete Implementation Specification

**Version:** 1.0
**Date:** January 15, 2026
**Status:** Design Complete - Ready for Implementation

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Architecture Overview](#architecture-overview)
3. [Core Components](#core-components)
4. [Routing Algorithm](#routing-algorithm)
5. [API Specification](#api-specification)
6. [Integration Points](#integration-points)
7. [Testing Strategy](#testing-strategy)
8. [Deployment & Operations](#deployment--operations)

---

## Executive Summary

### Problem Statement

OmRAG currently uses OpenAI/Anthropic APIs for LLM inference. This approach:
- Incurs per-token API costs
- Requires internet connectivity
- Has rate limits and potential latency
- Doesn't leverage local GPU resources (Intel Arc A770 16GB + NVIDIA Tesla P4 8GB)

### Solution

Implement a **GPU Router Service** that:
1. **Intelligently routes** LLM tasks to optimal GPU based on:
   - Memory requirements (model size + context)
   - Current GPU utilization and availability
   - Performance benchmarks (tokens/second)
   - Task priority (high/normal/low)

2. **Provides abstraction** allowing services to request LLM inference without knowing which GPU/device will handle it

3. **Enables hybrid usage** - keep OpenAI/Anthropic as fallback, add local llama.cpp as third option

### Key Benefits

| Benefit | Impact |
|---------|--------|
| **Cost Reduction** | $0 per token for local inference |
| **GPU Utilization** | 100% usage of idle Arc A770 (16GB) + Tesla P4 (8GB) |
| **Low Latency** | Local inference ~50-100ms vs API 200-500ms |
| **Privacy** | Sensitive data never leaves local system |
| **Reliability** | No dependency on external API availability |

---

## Architecture Overview

### System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     LLM-Consuming Services                       │
│  (Meta-Planner, Consolidation, future services)                 │
└───────────┬─────────────────────────────────────────────────────┘
            │ HTTP POST /route
            │ {task_id, model_name, estimated_memory_gb, priority}
            │
┌───────────▼──────────────────────────────────────────────────────┐
│                     GPU Router Service (Port 8015)                │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  Routing Algorithm                                         │  │
│  │  1. Filter by memory availability                         │  │
│  │  2. Score candidates (memory, load, performance, priority)│  │
│  │  3. Select best device + fallback                         │  │
│  └────────────────┬───────────────────────────────────────────┘  │
│                   │                                               │
│   ┌───────────────▼────────────┐                                 │
│   │  Device State Management   │                                 │
│   │  - GPU memory tracking     │                                 │
│   │  - Task assignment history │                                 │
│   │  - Performance benchmarks  │                                 │
│   └────────────────────────────┘                                 │
└───┬────────────────────────────────────────────────┬─────────────┘
    │ Route Decision                                  │
    │ {assigned_device: "arc-a770",                  │
    │  fallback_device: "tesla-p4"}                  │
    │                                                 │
┌───▼──────────────────────┐              ┌──────────▼─────────────┐
│  llama.cpp Service       │              │  llama.cpp Service     │
│  (Intel Arc A770)        │              │  (NVIDIA Tesla P4)     │
│  Port 8016               │              │  Port 8017             │
│                          │              │                        │
│  ┌────────────────────┐  │              │  ┌──────────────────┐ │
│  │  llama-server      │  │              │  │  llama-server    │ │
│  │  --device intel    │  │              │  │  --device cuda   │ │
│  │  --n-gpu-layers 99 │  │              │  │  --n-gpu-layers  │ │
│  └────────────────────┘  │              │  └──────────────────┘ │
│                          │              │                        │
│  Memory: 16GB            │              │  Memory: 8GB           │
│  Performance: ~45 t/s    │              │  Performance: ~32 t/s  │
└──────────────────────────┘              └────────────────────────┘
```

### Data Flow

1. **Request Arrival** → Meta-planner needs LLM generation
2. **Route Request** → POST to GPU Router with task requirements
3. **Device Selection** → Router scores available GPUs
4. **Assignment** → Router returns best device + fallback
5. **Execution** → Service calls assigned llama.cpp instance
6. **Cleanup** → Service notifies router when task completes
7. **Resource Release** → Router updates device availability

---

## Core Components

### Component 1: GPU Router Service

**Location:** `services/gpu_router_service/`

**Responsibilities:**
- Maintain state of available GPUs (Arc A770, Tesla P4)
- Accept routing requests via HTTP API
- Score and select optimal GPU for each task
- Track resource allocation (memory, concurrent tasks)
- Provide fallback recommendations
- Expose Prometheus metrics

**Technology Stack:**
- **Language:** Python 3.13
- **Framework:** aiohttp (async HTTP server)
- **Base Image:** omrag-base-standard (216MB)
- **Dependencies:** pydantic (models), prometheus-client (metrics)

**Resource Requirements:**
- **CPU:** Minimal (~5% single core)
- **RAM:** ~100MB
- **Network:** HTTP on port 8015

---

### Component 2: llama.cpp Service

**Location:** `services/llama_cpp_service/`

**Responsibilities:**
- Wrap user's pre-built llama.cpp binary
- Load GGUF models from Docker volume
- Execute inference on assigned GPU
- Provide HTTP API for generation
- Integrate with GPU Router for device assignment

**Technology Stack:**
- **Binary:** llama.cpp (user's custom build with Arc + CUDA support)
- **Wrapper:** Python 3.13 + aiohttp
- **Base Image:** nvidia/cuda:12.8.0-runtime-ubuntu22.04 + Intel oneAPI
- **GPU Support:** Intel Arc A770 (SYCL) + NVIDIA Tesla P4 (CUDA)

**Resource Requirements:**
- **CPU:** 4-8 cores for inference
- **RAM:** 4-8GB (depends on model)
- **GPU VRAM:** Varies by model (4-14GB)
- **Network:** HTTP on port 8016 (Arc) / 8017 (P4)

---

### Component 3: LocalLLMProvider

**Location:** `shared/utils/python/local_llm_provider.py`

**Responsibilities:**
- Provide async interface for local LLM inference
- Abstract away GPU routing details from calling services
- Match OpenAI/Anthropic provider interface for easy switching
- Handle retries and failover

**API Design:**
```python
class LocalLLMProvider:
    async def generate(
        self,
        prompt: str,
        max_tokens: int = 512,
        temperature: float = 0.7,
        model: str = "llama-3-8b",
        **kwargs
    ) -> str:
        # 1. Request GPU routing
        # 2. Load model on assigned device
        # 3. Generate text
        # 4. Release resources
        # 5. Return result
```

---

## Routing Algorithm

### Phase 1: Filtering (Feasibility)

**Goal:** Eliminate GPUs that cannot handle the task

```python
def filter_by_memory(task: TaskRequirements) -> List[str]:
    """Return GPUs with sufficient available memory."""
    candidates = []
    for device_id, device in devices.items():
        if (device.status == "online" and
            device.available_memory_gb >= task.estimated_memory_gb):
            candidates.append(device_id)
    return candidates
```

**Filtering Criteria:**
- GPU status must be "online" (not offline/error)
- Available memory >= task.estimated_memory_gb
- Device not in maintenance mode

**Example:**
```
Task: llama-3-70b (14GB model + 2GB context = 16GB required)

Arc A770: 16GB total, 2GB used → 14GB available ✗ (too close to limit)
Tesla P4: 8GB total, 1GB used → 7GB available ✗ (insufficient)

Result: No GPU available → fallback to CPU or queue
```

### Phase 2: Scoring (Optimization)

**Goal:** Rank feasible GPUs by suitability

```python
async def score_device(device_id: str, task: TaskRequirements) -> float:
    """
    Score device for task (0.0-1.0, higher is better).

    Weighted factors:
    - Memory headroom: 30%
    - Current load: 20%
    - Performance benchmark: 40%
    - Priority preference: 10%
    """
    device = devices[device_id]
    score = 0.0

    # Factor 1: Memory headroom (30%)
    memory_utilization = (device.total_memory_gb - device.available_memory_gb) / device.total_memory_gb
    memory_score = 1.0 - memory_utilization  # Higher available = better
    score += memory_score * 0.3

    # Factor 2: Current load (20%)
    load_score = 1.0 / (1.0 + device.current_tasks)  # Fewer tasks = better
    score += load_score * 0.2

    # Factor 3: Performance benchmark (40%)
    if task.task_type == "llm_generation":
        benchmark = benchmarks.get(device_id, {}).get(task.model_name)
        if benchmark:
            # Normalize tokens/sec to 0-1 range (assume max 60 t/s)
            perf_score = min(benchmark["tokens_per_sec"] / 60.0, 1.0)
            score += perf_score * 0.4

    # Factor 4: Priority preference (10%)
    if task.prefer_device == device_id:
        score += 0.1

    return min(score, 1.0)
```

**Scoring Example:**

```
Task: llama-3-8b generation (7GB required, normal priority)

Arc A770 Scoring:
- Memory: 14GB available / 16GB total = 12.5% used → score 0.875 × 0.3 = 0.263
- Load: 2 current tasks → score 0.33 × 0.2 = 0.066
- Performance: 45 t/s → score 0.75 × 0.4 = 0.300
- Priority: no preference → score 0.0 × 0.1 = 0.000
Total: 0.629

Tesla P4 Scoring:
- Memory: 7GB available / 8GB total = 12.5% used → score 0.875 × 0.3 = 0.263
- Load: 0 current tasks → score 1.0 × 0.2 = 0.200
- Performance: 32 t/s → score 0.53 × 0.4 = 0.213
- Priority: no preference → score 0.0 × 0.1 = 0.000
Total: 0.676

Winner: Tesla P4 (0.676 > 0.629) - less loaded despite lower performance
```

### Phase 3: Selection & Fallback

```python
async def route_task(task: TaskRequirements) -> RouteDecision:
    # 1. Filter by memory
    candidates = filter_by_memory(task)

    if not candidates:
        return RouteDecision(
            assigned_device="cpu",  # Fallback to CPU
            confidence=0.3,
            reason="No GPU with sufficient memory"
        )

    # 2. Score all candidates
    scored = [(device_id, await score_device(device_id, task))
              for device_id in candidates]
    scored.sort(key=lambda x: x[1], reverse=True)  # Highest score first

    # 3. Select best + fallback
    best_device, best_score = scored[0]
    fallback_device = scored[1][0] if len(scored) > 1 else None

    # 4. Allocate resources
    devices[best_device].available_memory_gb -= task.estimated_memory_gb
    devices[best_device].current_tasks += 1

    return RouteDecision(
        task_id=task.task_id,
        assigned_device=best_device,
        fallback_device=fallback_device,
        confidence=best_score,
        estimated_latency_ms=estimate_latency(best_device, task)
    )
```

---

## API Specification

### GPU Router Service Endpoints

#### POST /route
**Description:** Request GPU routing for LLM task

**Request:**
```json
{
  "task_id": "meta-planner-12345",
  "task_type": "llm_generation",
  "model_name": "llama-3-8b",
  "model_size_gb": 5.0,
  "context_length": 4096,
  "estimated_memory_gb": 7.0,
  "priority": "normal",
  "prefer_device": null
}
```

**Response (200 OK):**
```json
{
  "task_id": "meta-planner-12345",
  "assigned_device": "arc-a770",
  "device_type": "intel_arc",
  "estimated_latency_ms": 2500,
  "confidence": 0.85,
  "fallback_device": "tesla-p4",
  "reason": "Best fit: 0.85 score, 14.5GB available",
  "timestamp": "2026-01-15T12:00:00Z"
}
```

**Response (503 Service Unavailable):**
```json
{
  "task_id": "meta-planner-12345",
  "assigned_device": "cpu",
  "confidence": 0.2,
  "reason": "No GPU available, fallback to CPU"
}
```

#### POST /release
**Description:** Release GPU resources after task completion

**Request:**
```json
{
  "task_id": "meta-planner-12345",
  "device_id": "arc-a770",
  "memory_gb": 7.0
}
```

**Response (200 OK):**
```json
{
  "status": "released",
  "device_id": "arc-a770",
  "available_memory_gb": 14.5
}
```

#### GET /devices
**Description:** Get status of all GPUs

**Response (200 OK):**
```json
{
  "arc-a770": {
    "device_id": "arc-a770",
    "device_type": "intel_arc",
    "total_memory_gb": 16.0,
    "available_memory_gb": 14.5,
    "utilization_percent": 35.0,
    "status": "online",
    "current_tasks": 2
  },
  "tesla-p4": {
    "device_id": "tesla-p4",
    "device_type": "nvidia_tesla",
    "total_memory_gb": 8.0,
    "available_memory_gb": 7.2,
    "utilization_percent": 10.0,
    "status": "online",
    "current_tasks": 0
  }
}
```

#### POST /metrics
**Description:** Update GPU metrics (called by monitoring agents)

**Request:**
```json
{
  "device_id": "arc-a770",
  "memory_used_gb": 1.5,
  "memory_total_gb": 16.0,
  "utilization_percent": 35.0,
  "temperature_celsius": 65,
  "power_draw_watts": 120
}
```

#### GET /health
**Description:** Health check

**Response (200 OK):**
```json
{
  "status": "healthy",
  "service": "gpu-router",
  "devices": 2,
  "uptime_seconds": 3600
}
```

### llama.cpp Service Endpoints

#### POST /load_model
**Description:** Load GGUF model with GPU routing

**Request:**
```json
{
  "model_name": "llama-3-8b",
  "context_size": 4096,
  "n_gpu_layers": 99
}
```

**Response (200 OK):**
```json
{
  "status": "loaded",
  "model": "llama-3-8b",
  "device": "arc-a770",
  "context_size": 4096,
  "estimated_latency_ms": 2500
}
```

#### POST /generate
**Description:** Generate text using loaded model

**Request:**
```json
{
  "prompt": "What is quantum computing? Explain in detail:",
  "max_tokens": 512,
  "temperature": 0.7,
  "top_p": 0.9,
  "stop": ["<|end|>", "\n\n\n"]
}
```

**Response (200 OK):**
```json
{
  "text": "Quantum computing is a revolutionary computational paradigm...",
  "tokens": 487,
  "device": "arc-a770",
  "generation_time_ms": 10800,
  "tokens_per_second": 45.1
}
```

---

## Integration Points

### Meta-Planner Service Integration

**Location:** `services/meta_planner_service/planner.py`

**Add after line 431 (_call_anthropic method):**

```python
async def _call_local_llm(self, prompt: str) -> Dict[str, Any]:
    """Call local llama.cpp LLM via GPU Router."""
    from shared.utils.python.local_llm_provider import LocalLLMProvider

    provider = LocalLLMProvider(
        gpu_router_url=os.getenv("GPU_ROUTER_URL", "http://gpu-router:8015"),
        llama_service_url=os.getenv("LLAMA_SERVICE_URL", "http://llama-cpp-service:8016"),
        model_name=self.config.llm.model,  # e.g., "llama-3-8b"
        timeout=self.config.llm.timeout
    )

    try:
        # Provider handles routing internally
        response_text = await provider.generate(
            prompt=prompt,
            max_tokens=self.config.llm.max_tokens,
            temperature=self.config.llm.temperature
        )

        # Parse JSON response
        return self._parse_plan_json(response_text)

    except Exception as e:
        logger.error("local_llm_error", error=str(e))
        raise
    finally:
        await provider.close()
```

**Update generate_plan() method (line ~155):**

```python
async def generate_plan(self, problem: str, user_id: str) -> Dict[str, Any]:
    """Generate execution plan with LLM or template."""
    # ... existing code for retrieval ...

    # Call appropriate LLM provider
    if self.config.llm.provider == "openai":
        plan = await self._call_openai(prompt)
    elif self.config.llm.provider == "anthropic":
        plan = await self._call_anthropic(prompt)
    elif self.config.llm.provider == "local":  # NEW
        plan = await self._call_local_llm(prompt)
    else:
        logger.warning("unknown_provider_fallback", provider=self.config.llm.provider)
        plan = self._template_plan(problem, episodes)

    # ... rest of method ...
```

### Consolidation Service Integration

**Location:** `services/consolidation_service/consolidator.py`

**Add after line 282 (_call_anthropic method):**

```python
async def _call_local_llm(self, prompt: str) -> str:
    """Call local llama.cpp LLM."""
    from shared.utils.python.local_llm_provider import LocalLLMProvider

    provider = LocalLLMProvider(
        gpu_router_url=os.getenv("GPU_ROUTER_URL", "http://gpu-router:8015"),
        llama_service_url=os.getenv("LLAMA_SERVICE_URL", "http://llama-cpp-service:8016"),
        model_name=self.llm_config.model,
        timeout=60.0
    )

    try:
        return await provider.generate(
            prompt=prompt,
            max_tokens=self.llm_config.max_tokens,
            temperature=self.llm_config.temperature
        )
    finally:
        await provider.close()
```

### LLM Config Service Integration

**Location:** `services/llm_config_service/llm_manager.py`

**Add after line 192 (existing model registry):**

```python
# Register llama.cpp models
llama_models = [
    LLMModel(
        model_id="llama-3-8b",
        provider_id="local",
        name="Llama 3 8B (Local)",
        description="Meta's Llama 3 8B model (GGUF Q5_K_M quantization)",
        context_window=8192,
        max_output_tokens=4096,
        supports_streaming=True,
        supports_function_calling=False,
        cost_per_1k_input_tokens=0.0,  # Local = free
        cost_per_1k_output_tokens=0.0,
        status="active",
        metadata={
            "quantization": "Q5_K_M",
            "size_gb": 5.0,
            "recommended_vram_gb": 7.0,
            "avg_tokens_per_second": 42
        }
    ),
    LLMModel(
        model_id="llama-3-70b",
        provider_id="local",
        name="Llama 3 70B (Local)",
        description="Meta's Llama 3 70B model (GGUF Q4_K_M quantization)",
        context_window=8192,
        max_output_tokens=4096,
        supports_streaming=True,
        supports_function_calling=False,
        cost_per_1k_input_tokens=0.0,
        cost_per_1k_output_tokens=0.0,
        status="active",
        metadata={
            "quantization": "Q4_K_M",
            "size_gb": 42.0,
            "recommended_vram_gb": 48.0,
            "avg_tokens_per_second": 12,
            "note": "Requires Arc A770 or distributed inference"
        }
    ),
    LLMModel(
        model_id="mistral-7b-instruct",
        provider_id="local",
        name="Mistral 7B Instruct (Local)",
        description="Mistral 7B Instruct v0.2 (GGUF Q5_K_M quantization)",
        context_window=8192,
        max_output_tokens=4096,
        supports_streaming=True,
        supports_function_calling=False,
        cost_per_1k_input_tokens=0.0,
        cost_per_1k_output_tokens=0.0,
        status="active",
        metadata={
            "quantization": "Q5_K_M",
            "size_gb": 4.5,
            "recommended_vram_gb": 6.0,
            "avg_tokens_per_second": 48
        }
    )
]

models.extend(llama_models)
```

---

## Testing Strategy

### Unit Tests

**GPU Router Service:**
```python
# tests/unit/test_gpu_router.py

@pytest.mark.asyncio
async def test_filter_by_memory():
    """Test memory filtering."""
    router = GPURouter()
    task = TaskRequirements(
        task_id="test",
        task_type="llm_generation",
        model_name="llama-3-8b",
        model_size_gb=5.0,
        estimated_memory_gb=7.0
    )

    candidates = router._filter_by_memory(task)
    assert "arc-a770" in candidates  # 16GB > 7GB
    assert "tesla-p4" in candidates  # 8GB > 7GB

@pytest.mark.asyncio
async def test_score_device():
    """Test device scoring."""
    router = GPURouter()
    task = TaskRequirements(
        task_id="test",
        task_type="llm_generation",
        model_name="llama-3-8b",
        model_size_gb=5.0,
        estimated_memory_gb=7.0
    )

    score = await router._score_device("arc-a770", task)
    assert 0.0 <= score <= 1.0

@pytest.mark.asyncio
async def test_route_large_model():
    """Test routing large model (requires Arc A770)."""
    router = GPURouter()
    task = TaskRequirements(
        task_id="test-large",
        task_type="llm_generation",
        model_name="llama-3-70b",
        model_size_gb=42.0,
        estimated_memory_gb=48.0
    )

    decision = await router.route_task(task)
    # Should fail - neither GPU has 48GB
    assert decision.assigned_device == "cpu"
    assert decision.confidence < 0.5
```

### Integration Tests

**End-to-End Routing:**
```python
# tests/integration/test_gpu_routing_e2e.py

@pytest.mark.asyncio
async def test_gpu_router_api():
    """Test GPU router HTTP API."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8015/route",
            json={
                "task_id": "test-1",
                "task_type": "llm_generation",
                "model_name": "llama-3-8b",
                "model_size_gb": 5.0,
                "estimated_memory_gb": 7.0
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["assigned_device"] in ["arc-a770", "tesla-p4"]

@pytest.mark.asyncio
async def test_llama_cpp_generation():
    """Test llama.cpp generation with GPU routing."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        # Load model
        load_response = await client.post(
            "http://localhost:8016/load_model",
            json={"model_name": "llama-3-8b"}
        )
        assert load_response.status_code == 200

        # Generate text
        gen_response = await client.post(
            "http://localhost:8016/generate",
            json={
                "prompt": "What is 2+2? Answer:",
                "max_tokens": 50
            }
        )
        assert gen_response.status_code == 200
        data = gen_response.json()
        assert "text" in data
        assert data["device"] in ["arc-a770", "tesla-p4"]

@pytest.mark.asyncio
async def test_meta_planner_local_llm():
    """Test meta-planner using local LLM."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            "http://localhost:8010/plan",
            json={
                "problem": "Calculate factorial of 5",
                "user_id": "test_user"
            },
            headers={"X-LLM-Provider": "local"}
        )
        assert response.status_code == 200
        plan = response.json()
        assert "subtasks" in plan
```

### Performance Benchmarks

```python
# tests/benchmarks/test_gpu_performance.py

@pytest.mark.benchmark
async def test_arc_a770_throughput():
    """Benchmark Arc A770 generation speed."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        start = time.time()
        response = await client.post(
            "http://localhost:8016/generate",
            json={
                "prompt": "Explain quantum computing in 500 words:",
                "max_tokens": 512
            }
        )
        elapsed = time.time() - start

        data = response.json()
        tokens_per_sec = data["tokens"] / elapsed

        print(f"Arc A770: {tokens_per_sec:.2f} tokens/sec")
        assert tokens_per_sec > 40  # Expect >40 t/s

@pytest.mark.benchmark
async def test_routing_latency():
    """Benchmark routing decision latency."""
    async with httpx.AsyncClient() as client:
        start = time.time()
        await client.post(
            "http://localhost:8015/route",
            json={
                "task_id": "benchmark",
                "task_type": "llm_generation",
                "model_name": "llama-3-8b",
                "model_size_gb": 5.0,
                "estimated_memory_gb": 7.0
            }
        )
        latency_ms = (time.time() - start) * 1000

        print(f"Routing latency: {latency_ms:.2f}ms")
        assert latency_ms < 100  # <100ms for routing decision
```

---

## Deployment & Operations

### Docker Compose Configuration

```yaml
services:
  gpu-router:
    build:
      context: .
      dockerfile: services/gpu_router_service/Dockerfile
    container_name: orag-gpu-router
    environment:
      - GPU_ROUTER_HOST=0.0.0.0
      - GPU_ROUTER_PORT=8015
    ports:
      - "8015:8015"
    volumes:
      - ./services/gpu_router_service:/app
      - ./shared:/app/shared
    networks:
      - orag-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import httpx; httpx.get('http://localhost:8015/health')"]
      interval: 30s
      timeout: 10s
      retries: 3

  llama-cpp-arc:
    build:
      context: .
      dockerfile: services/llama_cpp_service/Dockerfile
    container_name: orag-llama-arc
    depends_on:
      - gpu-router
    environment:
      - GPU_ROUTER_URL=http://gpu-router:8015
      - DEVICE_TYPE=intel_arc
      - DEVICE_ID=arc-a770
    ports:
      - "8016:8016"
    volumes:
      - llama_models:/models/llama
    devices:
      - /dev/dri:/dev/dri  # Intel Arc A770
    networks:
      - orag-network
    restart: unless-stopped

  llama-cpp-tesla:
    build:
      context: .
      dockerfile: services/llama_cpp_service/Dockerfile
    container_name: orag-llama-tesla
    depends_on:
      - gpu-router
    environment:
      - GPU_ROUTER_URL=http://gpu-router:8015
      - DEVICE_TYPE=nvidia_tesla
      - DEVICE_ID=tesla-p4
    ports:
      - "8017:8017"
    volumes:
      - llama_models:/models/llama
    runtime: nvidia  # NVIDIA Tesla P4
    networks:
      - orag-network
    restart: unless-stopped
```

### Monitoring & Alerts

**Prometheus Metrics:**
```yaml
# GPU Router metrics
gpu_router_tasks_routed_total{device, task_type}  # Counter
gpu_router_tasks_failed_total                     # Counter
gpu_router_device_memory_available_gb{device}     # Gauge
gpu_router_device_utilization_percent{device}     # Gauge
gpu_router_routing_latency_seconds                # Histogram

# llama.cpp metrics
llama_cpp_generation_time_seconds{device, model}  # Histogram
llama_cpp_tokens_generated_total{device, model}   # Counter
llama_cpp_tokens_per_second{device}              # Gauge
```

**Alert Rules:**
```yaml
- alert: GPUMemoryLow
  expr: gpu_router_device_memory_available_gb < 2
  for: 5m
  annotations:
    summary: "GPU {{ $labels.device }} low memory"

- alert: GPUOffline
  expr: up{job="gpu-router"} == 0
  for: 2m
  annotations:
    summary: "GPU Router service down"

- alert: RoutingLatencyHigh
  expr: histogram_quantile(0.95, gpu_router_routing_latency_seconds) > 0.1
  for: 5m
  annotations:
    summary: "95th percentile routing latency >100ms"
```

### Operational Procedures

**Starting Services:**
```bash
# 1. Ensure base images are built
./shared/docker/build-base-images.sh

# 2. Build GPU services
docker-compose build gpu-router llama-cpp-arc llama-cpp-tesla

# 3. Download models (first time only)
docker run --rm -v llama_models:/models alpine mkdir -p /models/llama
# Copy GGUF models to /models/llama

# 4. Start services
docker-compose up -d gpu-router llama-cpp-arc llama-cpp-tesla

# 5. Verify health
curl http://localhost:8015/health
curl http://localhost:8016/health
curl http://localhost:8017/health
```

**Troubleshooting:**
```bash
# Check GPU detection
docker exec orag-llama-arc ls /dev/dri  # Intel Arc
docker exec orag-llama-tesla nvidia-smi  # NVIDIA P4

# Check model loading
docker exec orag-llama-arc ls /models/llama

# Test routing
curl -X POST http://localhost:8015/route \
  -H "Content-Type: application/json" \
  -d '{"task_id":"test", "task_type":"llm_generation", "model_name":"llama-3-8b", "model_size_gb":5.0, "estimated_memory_gb":7.0}'

# View logs
docker logs orag-gpu-router
docker logs orag-llama-arc
```

---

## Summary

### Implementation Checklist

- [ ] **Phase 2.1:** GPU Router Service (models.py, router.py, main.py, Dockerfile)
- [ ] **Phase 2.2:** llama.cpp Service (Dockerfile, main.py, GPU passthrough)
- [ ] **Phase 2.3:** LocalLLMProvider (shared/utils/python/local_llm_provider.py)
- [ ] **Phase 2.4:** Integration (meta-planner, consolidation, llm-config)
- [ ] **Phase 2.5:** Testing (unit, integration, performance benchmarks)
- [ ] **Phase 2.6:** Documentation (README updates, deployment guide)

### Expected Outcomes

| Metric | Target | How to Verify |
|--------|--------|---------------|
| **Routing Latency** | <100ms | `pytest tests/benchmarks/test_gpu_performance.py::test_routing_latency` |
| **Arc A770 Throughput** | >40 t/s | `pytest tests/benchmarks/test_gpu_performance.py::test_arc_a770_throughput` |
| **Tesla P4 Throughput** | >30 t/s | Similar benchmark |
| **Memory Routing** | Large models → Arc only | `test_route_large_model()` |
| **Failover** | CPU fallback works | `test_route_no_gpu_available()` |

### Next Steps

1. **Review this specification** - Ensure understanding of all components
2. **Prepare llama.cpp build** - Ensure custom binary supports both GPUs
3. **Download GGUF models** - llama-3-8b, mistral-7b-instruct (Q5_K_M quantization)
4. **Begin implementation** - Start with Phase 2.1 (GPU Router Service)

---

*Implementation Guide Version 1.0 - Ready for Development*
