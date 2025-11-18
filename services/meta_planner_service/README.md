# Meta-Planner Service

**Intelligent execution plan generation for O-RAG.**

The Meta-Planner Service generates detailed execution plans by retrieving relevant episodes and principles from memory, using LLM to synthesize strategies, and grounding plans in past experience.

---

## Overview

The meta-planning process creates actionable execution plans through intelligent retrieval:

```
Problem → Retrieve Context → Generate Plan → Ground/Validate → Execution Plan
           (Episodes +         (LLM)          (Constraints)
            Principles)
```

### Key Features

- ✅ **LLM-Powered Planning**: OpenAI, Anthropic, or template-based generation
- ✅ **Memory Retrieval**: Retrieve similar episodes and relevant principles
- ✅ **Distillation Integration**: Rank retrieved context for quality
- ✅ **Plan Grounding**: Validate and adjust plans based on constraints
- ✅ **Plan Refinement**: Improve plans based on execution feedback
- ✅ **Flexible Configuration**: Tune retrieval and planning parameters

---

## Architecture

### Components

1. **MemoryRetriever** (`planner.py`):
   - Retrieve similar episodes from Episodic Memory
   - Retrieve principles from Semantic Memory
   - Rank results using Distillation Service
   - Filter by domain, category, success rate

2. **PlanGenerator** (`planner.py`):
   - Build prompts with retrieved context
   - Call LLM APIs (OpenAI, Anthropic)
   - Parse structured plan JSON
   - Fallback to template-based plans

3. **PlanGrounder** (`planner.py`):
   - Validate plan structure
   - Enforce max subtasks limit
   - Check confidence thresholds
   - Ensure required fields present

4. **MetaPlanner** (`planner.py`):
   - Orchestrate retrieval → generation → grounding
   - Manage component lifecycle
   - Track metadata and statistics

5. **HTTP API** (`main.py`):
   - RESTful endpoints
   - Request validation
   - Error handling
   - Health monitoring

---

## Plan Structure

### Plan Object

```json
{
  "problem": "Problem description",
  "strategy": "High-level approach to solving the problem",
  "subtasks": [
    {
      "description": "What to do in this step",
      "tool": "tool_name",
      "parameters": {"key": "value"},
      "expected_output": "What result to expect",
      "timeout": 30.0,
      "retry_count": 3
    }
  ],
  "estimated_duration": 120.0,
  "confidence": 0.85,
  "grounding_context": {
    "grounded": true,
    "adjustments": {
      "subtasks_truncated": false,
      "low_confidence": false
    }
  },
  "metadata": {
    "episodes_retrieved": 5,
    "principles_retrieved": 3,
    "domain": "python",
    "category": "debugging"
  }
}
```

### SubTask Fields

- **description**: Human-readable step description
- **tool**: Tool to use (e.g., `file_read`, `web_search`, `code_execute`, `analyze`)
- **parameters**: Tool-specific parameters as JSON object
- **expected_output**: What the step should produce
- **timeout**: Maximum execution time in seconds (default: 30.0)
- **retry_count**: Number of retry attempts on failure (default: 3)

---

## API Endpoints

### Health Check

```bash
GET /health
```

**Response**:
```json
{
  "service": "meta-planner",
  "version": "0.1.0",
  "status": "healthy",
  "llm_provider": "openai",
  "retrieval_enabled": {
    "episodes": true,
    "principles": true
  },
  "grounding_enabled": true
}
```

---

### Get Configuration

```bash
GET /config
```

**Response**:
```json
{
  "llm": {
    "provider": "openai",
    "model": "gpt-4-turbo-preview",
    "max_tokens": 2048,
    "temperature": 0.7
  },
  "planning": {
    "max_subtasks": 10,
    "min_confidence": 0.3,
    "retrieve_episodes": true,
    "retrieve_principles": true,
    "episodes_top_k": 5,
    "principles_top_k": 3,
    "use_distillation": true,
    "grounding_enabled": true
  },
  "memory": {
    "episodic_memory_url": "http://localhost:8004",
    "semantic_memory_url": "http://localhost:8005",
    "distillation_url": "http://localhost:8009",
    "embedding_url": "http://localhost:8001"
  }
}
```

---

### Create Plan

Generate an execution plan for a problem.

```bash
POST /plan
```

**Request**:
```json
{
  "problem": "How to fix Python circular import between modules A and B?",
  "domain": "python",
  "category": "debugging",
  "metadata": {
    "user_id": "user123",
    "session_id": "sess456"
  }
}
```

**Response**:
```json
{
  "problem": "How to fix Python circular import between modules A and B?",
  "strategy": "Refactor shared dependencies into a separate module to break the circular dependency",
  "subtasks": [
    {
      "description": "Analyze the dependency structure between modules A and B",
      "tool": "analyze_dependencies",
      "parameters": {
        "modules": ["A", "B"]
      },
      "expected_output": "Dependency graph showing circular import",
      "timeout": 30.0,
      "retry_count": 3
    },
    {
      "description": "Identify shared code causing the circular dependency",
      "tool": "find_shared_code",
      "parameters": {
        "module_a": "A",
        "module_b": "B"
      },
      "expected_output": "List of shared functions/classes",
      "timeout": 30.0,
      "retry_count": 3
    },
    {
      "description": "Create a new module C for shared code",
      "tool": "create_module",
      "parameters": {
        "module_name": "C",
        "shared_code": "extracted_code"
      },
      "expected_output": "New module C created",
      "timeout": 60.0,
      "retry_count": 3
    },
    {
      "description": "Update imports in modules A and B to use module C",
      "tool": "update_imports",
      "parameters": {
        "modules": ["A", "B"],
        "new_import": "C"
      },
      "expected_output": "Updated import statements",
      "timeout": 30.0,
      "retry_count": 3
    },
    {
      "description": "Verify circular import is resolved",
      "tool": "verify_imports",
      "parameters": {
        "modules": ["A", "B", "C"]
      },
      "expected_output": "No circular imports detected",
      "timeout": 30.0,
      "retry_count": 3
    }
  ],
  "estimated_duration": 180.0,
  "confidence": 0.87,
  "grounding_context": {
    "grounded": true,
    "adjustments": {
      "subtasks_truncated": false,
      "low_confidence": false
    }
  },
  "metadata": {
    "episodes_retrieved": 5,
    "principles_retrieved": 3,
    "domain": "python",
    "category": "debugging",
    "user_id": "user123",
    "session_id": "sess456"
  }
}
```

---

### Validate Plan

Validate a plan against constraints.

```bash
POST /plan/validate
```

**Request**:
```json
{
  "plan": {
    "strategy": "Fix the bug",
    "subtasks": [
      {
        "description": "Step 1",
        "tool": "debug"
      }
    ],
    "estimated_duration": 60.0,
    "confidence": 0.2
  },
  "problem": "Fix the bug in module X"
}
```

**Response**:
```json
{
  "valid": false,
  "issues": [
    "Subtask 1 missing parameters",
    "Plan confidence below minimum threshold 0.3"
  ],
  "grounding_context": {
    "grounded": true,
    "adjustments": {
      "subtasks_truncated": false,
      "low_confidence": true
    }
  }
}
```

---

### Refine Plan

Improve a plan based on execution feedback.

```bash
POST /plan/refine
```

**Request**:
```json
{
  "original_plan": {
    "strategy": "Original strategy",
    "subtasks": [...],
    "estimated_duration": 120.0,
    "confidence": 0.6
  },
  "feedback": "Step 3 failed because the file path was incorrect. Need to check file existence first.",
  "problem": "Original problem description",
  "domain": "python",
  "category": "file_operations"
}
```

**Response**: Same format as `/plan` endpoint with refined plan

---

## Planning Process

### Step 1: Retrieve Similar Episodes

The planner retrieves episodes from Episodic Memory that are similar to the current problem:

```python
# Query: "How to fix circular imports in Python?"
# Retrieved episodes (top 5):
# 1. "Fixed circular import by creating shared module" (reward: 0.9)
# 2. "Resolved import cycle using lazy imports" (reward: 0.7)
# 3. "Refactored code to remove circular dependency" (reward: 0.85)
```

Filters can be applied:
- **Domain**: "python", "javascript", "database"
- **Category**: "debugging", "refactoring", "optimization"
- **Success**: Only retrieve successful episodes

### Step 2: Retrieve Relevant Principles

The planner retrieves principles from Semantic Memory:

```python
# Query: "How to fix circular imports in Python?"
# Retrieved principles (top 3):
# 1. "Extract shared dependencies into separate modules"
# 2. "Use dependency injection to break circular dependencies"
# 3. "Lazy imports can temporarily resolve circular imports"
```

### Step 3: Rank Retrieved Context (Optional)

If distillation is enabled, results are re-ranked using hybrid BM25 + cosine similarity:

```python
# Hybrid ranking improves relevance
# Cross-encoder reranking for top results
```

### Step 4: Generate Plan with LLM

The planner builds a prompt with:
- Problem description
- Retrieved principles (general strategies)
- Similar episodes (concrete examples)
- Structured output instructions

LLM generates a detailed plan in JSON format.

### Step 5: Ground and Validate

The planner validates the plan:
- Enforce max subtasks limit
- Check confidence threshold
- Validate subtask structure
- Add grounding metadata

---

## Configuration

Environment variables (prefix: `META_PLANNER_`):

```bash
# Service
META_PLANNER_HOST=0.0.0.0
META_PLANNER_PORT=8010

# LLM
META_PLANNER_LLM__PROVIDER=openai  # openai, anthropic, template
META_PLANNER_LLM__MODEL=gpt-4-turbo-preview
META_PLANNER_LLM__API_KEY=sk-...
META_PLANNER_LLM__MAX_TOKENS=2048
META_PLANNER_LLM__TEMPERATURE=0.7
META_PLANNER_LLM__TIMEOUT=30.0

# Planning
META_PLANNER_PLANNING__MAX_SUBTASKS=10
META_PLANNER_PLANNING__MIN_CONFIDENCE=0.3
META_PLANNER_PLANNING__RETRIEVE_EPISODES=true
META_PLANNER_PLANNING__RETRIEVE_PRINCIPLES=true
META_PLANNER_PLANNING__EPISODES_TOP_K=5
META_PLANNER_PLANNING__PRINCIPLES_TOP_K=3
META_PLANNER_PLANNING__USE_DISTILLATION=true
META_PLANNER_PLANNING__GROUNDING_ENABLED=true

# Memory Services
META_PLANNER_MEMORY__EPISODIC_MEMORY_URL=http://localhost:8004
META_PLANNER_MEMORY__SEMANTIC_MEMORY_URL=http://localhost:8005
META_PLANNER_MEMORY__DISTILLATION_URL=http://localhost:8009
META_PLANNER_MEMORY__EMBEDDING_URL=http://localhost:8001

# Logging
META_PLANNER_LOG_LEVEL=INFO
```

---

## Running the Service

### Prerequisites

1. **Python 3.11+**
2. **LLM API Key** (OpenAI or Anthropic, unless using template mode)
3. **Memory Services Running**:
   - Episodic Memory Service (port 8004)
   - Semantic Memory Service (port 8005)
   - Distillation Service (port 8009)

### Install Dependencies

```bash
cd services/meta_planner_service
pip install -r requirements.txt
```

### Start Service

```bash
# With OpenAI
export META_PLANNER_LLM__API_KEY="sk-..."
python main.py

# With Anthropic
export META_PLANNER_LLM__PROVIDER=anthropic
export META_PLANNER_LLM__MODEL=claude-3-opus-20240229
export META_PLANNER_LLM__API_KEY="sk-ant-..."
python main.py

# Template mode (no LLM, basic plans)
export META_PLANNER_LLM__PROVIDER=template
python main.py
```

Service starts on `http://localhost:8010`.

---

## Usage Examples

### Basic Plan Generation

```bash
curl -X POST http://localhost:8010/plan \
  -H "Content-Type: application/json" \
  -d '{
    "problem": "Optimize database query performance for user search",
    "domain": "database",
    "category": "optimization"
  }'
```

### Plan with Metadata

```bash
curl -X POST http://localhost:8010/plan \
  -H "Content-Type: application/json" \
  -d '{
    "problem": "Implement user authentication with JWT",
    "domain": "backend",
    "category": "security",
    "metadata": {
      "priority": "high",
      "user_id": "user123"
    }
  }'
```

### Validate Plan

```bash
curl -X POST http://localhost:8010/plan/validate \
  -H "Content-Type: application/json" \
  -d '{
    "plan": {
      "strategy": "Step-by-step approach",
      "subtasks": [
        {
          "description": "Analyze requirements",
          "tool": "analyze",
          "parameters": {},
          "expected_output": "Analysis report"
        }
      ],
      "estimated_duration": 60.0,
      "confidence": 0.5
    },
    "problem": "Complete the task"
  }'
```

### Refine Plan After Failure

```bash
curl -X POST http://localhost:8010/plan/refine \
  -H "Content-Type: application/json" \
  -d '{
    "original_plan": {...},
    "feedback": "Step 2 failed because the API endpoint returned 404. Need to verify endpoint exists first.",
    "problem": "Integrate with external API",
    "domain": "integration"
  }'
```

---

## LLM Providers

### OpenAI

**Models**: `gpt-4`, `gpt-4-turbo-preview`, `gpt-3.5-turbo`

**Configuration**:
```bash
META_PLANNER_LLM__PROVIDER=openai
META_PLANNER_LLM__MODEL=gpt-4-turbo-preview
META_PLANNER_LLM__API_KEY=sk-...
```

**Pros**:
- High-quality plan generation
- Good understanding of technical tasks
- Fast response times

**Cons**:
- Requires API key and credits
- Rate limits apply

### Anthropic

**Models**: `claude-3-opus-20240229`, `claude-3-sonnet-20240229`

**Configuration**:
```bash
META_PLANNER_LLM__PROVIDER=anthropic
META_PLANNER_LLM__MODEL=claude-3-opus-20240229
META_PLANNER_LLM__API_KEY=sk-ant-...
```

**Pros**:
- Excellent reasoning capabilities
- Good at structured output
- Large context window

**Cons**:
- Requires API key and credits
- Slower than GPT-4 Turbo

### Template Mode

**Configuration**:
```bash
META_PLANNER_LLM__PROVIDER=template
```

**Behavior**:
- Generates basic 3-step plans
- Uses most similar successful episode's strategy
- No API calls, no cost
- Lower quality but fast

**Use cases**:
- Development/testing without API keys
- Fallback when LLM fails
- Simple, predictable tasks

---

## Performance

### Latency Breakdown

**Total**: ~2-5 seconds (with LLM)

1. **Episode Retrieval**: ~200ms
2. **Principle Retrieval**: ~200ms
3. **Distillation Ranking** (optional): ~500ms
4. **LLM Generation**: 1-3 seconds
5. **Grounding**: ~10ms

### Optimization Tips

- **Disable distillation** for faster retrieval (loses quality)
- **Reduce top_k** values (fewer episodes/principles)
- **Use template mode** for instant plans (no LLM call)
- **Cache LLM responses** (future enhancement)

### Resource Usage

- **Memory**: ~500MB base + ~1GB per LLM connection
- **CPU**: Low (mostly waiting on LLM API)
- **Network**: Moderate (HTTP calls to memory services + LLM)

---

## Integration with Other Services

### With Episodic Memory

```python
# Planner automatically retrieves similar episodes
# Filter by domain, category, success
episodes = await retriever.retrieve_episodes(
    query=problem,
    top_k=5,
    filter_params={"domain": "python", "success": True}
)
```

### With Semantic Memory

```python
# Planner retrieves relevant principles
principles = await retriever.retrieve_principles(
    query=problem,
    top_k=3,
    filter_params={"category": "debugging"}
)
```

### With Distillation Service

```python
# Planner ranks retrieved context
ranked_episodes = await retriever.rank_results(
    query=problem,
    documents=episodes,
    algorithm="hybrid"
)
```

### With Executor Service (Future)

```python
# Executor receives plan and executes subtasks
executor_response = await executor_client.post(
    "http://localhost:8011/execute",
    json={"plan": plan_dict}
)
```

---

## Error Handling

### LLM API Failures

If LLM API fails, service falls back to template mode:

```json
{
  "strategy": "Execute task step by step",
  "subtasks": [
    {"description": "Analyze problem", "tool": "analyze", ...},
    {"description": "Execute solution", "tool": "execute", ...},
    {"description": "Verify results", "tool": "verify", ...}
  ],
  "confidence": 0.5
}
```

### Memory Service Unavailable

If memory services are down:
- Planner continues without retrieved context
- LLM generates plan based solely on problem description
- Lower confidence score

### Invalid LLM Response

If LLM returns invalid JSON:
- Service logs error with response preview
- Falls back to template mode
- Returns 500 with error message

---

## Troubleshooting

### LLM API Errors

```
Error: OpenAI API error: Incorrect API key provided
```

**Solution**: Set correct API key:
```bash
export META_PLANNER_LLM__API_KEY="sk-..."
```

### Low Confidence Plans

```
Plan confidence: 0.25 (below threshold 0.3)
```

**Solutions**:
1. Add more successful episodes to Episodic Memory
2. Create relevant principles in Semantic Memory
3. Lower confidence threshold: `META_PLANNER_PLANNING__MIN_CONFIDENCE=0.2`
4. Use better LLM model (GPT-4 vs GPT-3.5)

### Memory Services Connection Failed

```
failed_to_retrieve_episodes: Connection refused
```

**Solution**: Ensure memory services are running:
```bash
# Check services
curl http://localhost:8004/health  # Episodic Memory
curl http://localhost:8005/health  # Semantic Memory
curl http://localhost:8009/health  # Distillation
```

### Plans Exceed Max Subtasks

```
Plan exceeds maximum 10 subtasks
```

**Solutions**:
1. Increase limit: `META_PLANNER_PLANNING__MAX_SUBTASKS=15`
2. Use more specific problem descriptions
3. Break down problem into smaller parts

---

## Monitoring

The Meta Planner Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{service="meta-planner",method,endpoint,status}` - Total requests
- `http_request_duration_seconds{service="meta-planner",method,endpoint}` - Request latency histogram
- `http_requests_in_progress{service="meta-planner",method,endpoint}` - In-progress requests

**Service Health**:
- `service_up{service="meta-planner"}` - Health status (1=healthy, 0=unhealthy)
- `service_info{service="meta-planner",version="1.0.0",tier="orchestration"}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "meta-planner",
  "event": "request_processed",
  "endpoint": "/api/v1/endpoint",
  "duration": 0.045,
  "success": true
}
```

### Actionable Events

Critical events are logged with `actionable=true` for automated response triggers:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "ERROR",
  "service": "meta-planner",
  "event": "critical_error",
  "category": "error",
  "actionable": true,
  "severity": "high"
}
```

Retrieve via Monitoring Aggregator:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
```

### Viewing Metrics

**Prometheus**: `http://localhost:9090`
```promql
# Request rate
rate(http_requests_total{service="meta-planner"}[5m])

# Error rate
rate(http_requests_total{service="meta-planner",status=~"5.."}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{service="meta-planner"}[5m]))
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for Meta Planner Service
- Orchestration tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get meta-planner metrics
curl http://localhost:8012/api/v1/services/meta-planner

# Get orchestration tier overview
curl http://localhost:8012/api/v1/tiers/orchestration
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All meta-planner logs
{service="meta-planner"}

# Error logs only
{service="meta-planner"} | json | level="ERROR"

# Specific events
{service="meta-planner"} | json | event="request_processed"

# Average latency
avg_over_time({service="meta-planner"} | json | unwrap duration [5m])
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.

## Future Enhancements

- [ ] **Plan Caching**: Cache generated plans for similar problems
- [ ] **Multi-Step Refinement**: Iterative plan improvement
- [ ] **Plan Templates**: Domain-specific plan templates
- [ ] **Uncertainty Quantification**: Confidence intervals for subtasks
- [ ] **Tool Validation**: Verify tools exist before planning
- [ ] **Cost Tracking**: Track LLM API costs per plan
- [ ] **A/B Testing**: Compare LLM providers on same problems

---

**Version**: 0.1.0
**Status**: Production-ready
**Last Updated**: 2025-11-15
