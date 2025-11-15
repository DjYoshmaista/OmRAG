# Consolidation Service

**Background service for clustering similar episodes and synthesizing principles.**

The Consolidation Service uses machine learning to identify patterns across task execution episodes, then uses LLMs to synthesize reusable principles that can guide future tasks.

---

## Overview

The consolidation process bridges **Episodic Memory** (individual task executions) and **Semantic Memory** (abstracted patterns):

```
Episodic Memory → Clustering → LLM Synthesis → Semantic Memory
  (Episodes)      (Patterns)   (Principles)    (Knowledge)
```

### Key Features

- ✅ **Automated Clustering**: HDBSCAN, K-means, or DBSCAN algorithms
- ✅ **LLM-Powered Synthesis**: OpenAI or Anthropic APIs for principle generation
- ✅ **Celery Background Tasks**: Asynchronous processing with scheduling
- ✅ **Flexible Scheduling**: Hourly, daily, or on-demand consolidation
- ✅ **Template Fallback**: Works even without LLM API access
- ✅ **Zig Integration Ready**: Can use Zig-optimized similarity computation

---

## Architecture

### Components

1. **Consolidator** (`consolidator.py`):
   - Orchestrates the consolidation workflow
   - Fetches episodes from Episodic Memory
   - Triggers clustering and synthesis

2. **EpisodeClusterer** (`consolidator.py`):
   - Clusters episodes by embedding similarity
   - Supports HDBSCAN, K-means, DBSCAN

3. **PrincipleSynthesizer** (`consolidator.py`):
   - Generates principles from episode clusters
   - Calls LLM APIs (OpenAI/Anthropic)
   - Falls back to template-based generation

4. **Celery Tasks** (`tasks.py`):
   - `consolidate_episodes_task`: Main consolidation task
   - `cleanup_old_episodes_task`: Archive old episodes
   - `analyze_clusters_task`: Quality analysis

5. **HTTP API** (`main.py`):
   - Trigger consolidation on-demand
   - Monitor task status
   - View metrics and statistics

---

## API Endpoints

### Health Check

```bash
GET /health
```

**Response**:
```json
{
  "service": "consolidation",
  "version": "0.1.0",
  "status": "healthy",
  "celery_connected": true,
  "scheduler_enabled": true
}
```

---

### Trigger Consolidation (Async)

Triggers a Celery background task.

```bash
POST /consolidate
```

**Request**:
```json
{
  "time_window_hours": 24,
  "max_episodes": 1000
}
```

**Response**:
```json
{
  "task_id": "abc-123-def-456",
  "status": "pending",
  "message": "Consolidation task started",
  "time_window_hours": 24
}
```

---

### Consolidate Synchronously

Runs consolidation inline (blocks until complete).

```bash
POST /consolidate/sync
```

**Request**:
```json
{
  "time_window_hours": 24,
  "max_episodes": 500
}
```

**Response**:
```json
{
  "status": "completed",
  "success": true,
  "episodes_fetched": 150,
  "clusters_found": 12,
  "principles_generated": 10,
  "principles_stored": 10,
  "cluster_sizes": {
    "0": 15,
    "1": 12,
    "2": 18,
    ...
  }
}
```

---

### Get Task Status

```bash
GET /tasks/{task_id}
```

**Response**:
```json
{
  "task_id": "abc-123-def-456",
  "status": "SUCCESS",
  "result": {
    "episodes_fetched": 200,
    "clusters_found": 15,
    "principles_generated": 12,
    "principles_stored": 12
  }
}
```

**Task States**:
- `PENDING`: Task waiting to start
- `STARTED`: Task in progress
- `SUCCESS`: Task completed successfully
- `FAILURE`: Task failed
- `RETRY`: Task being retried

---

### List Tasks

```bash
GET /tasks?limit=10&status=active
```

**Query Parameters**:
- `limit`: Max tasks to return (default: 10)
- `status`: Filter by status (active, scheduled)

**Response**:
```json
{
  "tasks": [
    {
      "task_id": "abc-123",
      "name": "consolidation.consolidate_episodes",
      "status": "active",
      "worker": "worker1@hostname"
    }
  ],
  "count": 1
}
```

---

### Trigger Cleanup

Archive old episodes.

```bash
POST /cleanup
```

**Request**:
```json
{
  "days_old": 90
}
```

**Response**:
```json
{
  "task_id": "def-456",
  "status": "pending",
  "message": "Cleanup task started for episodes older than 90 days"
}
```

---

### Trigger Analysis

Analyze cluster quality.

```bash
POST /analyze
```

**Response**:
```json
{
  "task_id": "ghi-789",
  "status": "pending",
  "message": "Cluster analysis task started"
}
```

---

### Get Metrics

```bash
GET /metrics
```

**Response**:
```json
{
  "metrics": {
    "workers": 3,
    "scheduler_enabled": true
  }
}
```

---

### Get Statistics

```bash
GET /stats
```

**Response**:
```json
{
  "statistics": {
    "total_consolidations": 45,
    "total_principles_generated": 120,
    "avg_episodes_per_consolidation": 150,
    "avg_principles_per_consolidation": 8
  }
}
```

---

## Configuration

Environment variables (prefix: `CONSOLIDATION_`):

```bash
# Service
CONSOLIDATION_HOST=0.0.0.0
CONSOLIDATION_PORT=8008

# Clustering
CONSOLIDATION_CLUSTERING__ALGORITHM=hdbscan  # hdbscan, kmeans, dbscan
CONSOLIDATION_CLUSTERING__MIN_CLUSTER_SIZE=3
CONSOLIDATION_CLUSTERING__SIMILARITY_THRESHOLD=0.75
CONSOLIDATION_CLUSTERING__USE_ZIG_SIMILARITY=true

# LLM
CONSOLIDATION_LLM__PROVIDER=openai  # openai, anthropic, local
CONSOLIDATION_LLM__MODEL=gpt-4
CONSOLIDATION_LLM__API_KEY=sk-...
CONSOLIDATION_LLM__MAX_TOKENS=1000
CONSOLIDATION_LLM__TEMPERATURE=0.7

# Scheduling
CONSOLIDATION_SCHEDULING__ENABLE_SCHEDULER=true
CONSOLIDATION_SCHEDULING__INTERVAL_SECONDS=3600  # 1 hour
CONSOLIDATION_SCHEDULING__MIN_EPISODES=10
CONSOLIDATION_SCHEDULING__MAX_EPISODES_PER_RUN=1000

# Memory Services
CONSOLIDATION_MEMORY_SERVICES__EPISODIC_MEMORY_URL=http://localhost:8004
CONSOLIDATION_MEMORY_SERVICES__SEMANTIC_MEMORY_URL=http://localhost:8005

# Celery
CONSOLIDATION_CELERY__BROKER_URL=redis://localhost:6379/1
CONSOLIDATION_CELERY__RESULT_BACKEND=redis://localhost:6379/2

# Logging
CONSOLIDATION_LOG_LEVEL=INFO
```

---

## Running the Service

### Prerequisites

1. **Redis** (for Celery broker)
2. **Episodic Memory Service** (source of episodes)
3. **Semantic Memory Service** (target for principles)
4. **LLM API Key** (OpenAI or Anthropic) - optional with template fallback

### Install Dependencies

```bash
cd services/consolidation_service
pip install -r requirements.txt
```

### Start Celery Worker

```bash
# Terminal 1: Start Celery worker
celery -A tasks worker --loglevel=info --queues=consolidation,maintenance,analytics

# Terminal 2: Start Celery beat (scheduler)
celery -A tasks beat --loglevel=info
```

### Start HTTP Service

```bash
# Terminal 3: Start HTTP API
python main.py
```

Service will start on `http://localhost:8008`.

---

## Consolidation Workflow

### Step-by-Step Process

1. **Fetch Episodes**:
   - Query Episodic Memory Service for recent episodes
   - Filter by time window (e.g., last 24 hours)
   - Limit to max episodes (e.g., 1000)

2. **Extract Embeddings**:
   - Get embedding vectors from episodes
   - Shape: (N episodes, D dimensions)

3. **Cluster Episodes**:
   - Compute pairwise similarities
   - Apply clustering algorithm (HDBSCAN/K-means/DBSCAN)
   - Group similar episodes into clusters

4. **Synthesize Principles**:
   - For each cluster:
     - Build LLM prompt with episode summaries
     - Call LLM API (OpenAI/Anthropic)
     - Parse JSON response into principle structure
     - Fall back to template if LLM fails

5. **Store Principles**:
   - Send principles to Semantic Memory Service
   - Principles include:
     - Name and description
     - Applicable conditions
     - Implementation steps
     - Source episode IDs
     - Confidence score

---

## Clustering Algorithms

### HDBSCAN (Recommended)

**Pros**:
- Finds arbitrary-shaped clusters
- No need to specify number of clusters
- Handles noise (outliers)
- Works well with varying density

**Cons**:
- Slower than K-means
- Requires more tuning

**When to Use**: Default choice for most cases

### K-Means

**Pros**:
- Fast and scalable
- Simple and predictable

**Cons**:
- Must specify K (number of clusters)
- Assumes spherical clusters
- Sensitive to outliers

**When to Use**: Large datasets where speed matters

### DBSCAN

**Pros**:
- Finds arbitrary-shaped clusters
- Handles noise well

**Cons**:
- Requires epsilon parameter tuning
- Struggles with varying density

**When to Use**: When you know approximate density

---

## LLM Integration

### Prompt Structure

The service builds prompts like:

```
You are an expert at identifying patterns in task execution data.

Below are 10 similar task execution episodes. Your job is to:
1. Identify the common pattern across these episodes
2. Extract a reusable principle or strategy
3. Describe when this principle applies
4. Provide implementation steps

Episodes:
Episode 1:
- Problem: Debug Python import error
- Category: debugging
- Domain: python
- Success: true
- Result: Fixed circular import by refactoring modules

Episode 2:
...

Generate a principle in the following JSON format:
{
  "name": "Brief, descriptive name for the principle",
  "description": "Detailed description of the pattern and strategy",
  "category": "Category (e.g., coding, debugging, research)",
  "domain": "Domain (e.g., python, web, data)",
  "applicable_conditions": ["Condition 1", "Condition 2", ...],
  "implementation_steps": ["Step 1", "Step 2", ...],
  "confidence": 0.0-1.0
}

Respond with ONLY the JSON, no additional text.
```

### Template Fallback

If LLM API fails or is not configured, uses template:

```python
{
  "name": "Debugging Pattern",
  "description": "Common pattern found in 10 similar debugging tasks in python domain. Success rate: 85%",
  "category": "debugging",
  "domain": "python",
  "applicable_conditions": [
    "Task category is debugging",
    "Domain is python"
  ],
  "implementation_steps": [
    "Analyze problem requirements",
    "Apply domain-specific knowledge",
    "Execute solution steps",
    "Validate results"
  ],
  "confidence": 0.6
}
```

---

## Celery Tasks

### Main Consolidation Task

```python
from tasks import consolidate_episodes_task

# Trigger async
result = consolidate_episodes_task.delay(
    time_window_hours=24,
    max_episodes=1000
)

# Get result
print(result.get(timeout=1800))  # 30 min timeout
```

### Scheduled Tasks

With `CONSOLIDATION_SCHEDULING__ENABLE_SCHEDULER=true`:

- **Hourly**: Consolidate episodes from last 24 hours
- **Daily**: Analyze cluster quality (3am)
- **Weekly**: Cleanup old episodes (Sunday 2am)

### Task Queues

- `consolidation`: Main consolidation tasks
- `maintenance`: Cleanup tasks
- `analytics`: Analysis tasks

---

## Monitoring

### Celery Flower (Web UI)

```bash
# Install Flower
pip install flower

# Start Flower
celery -A tasks flower --port=5555
```

Visit: `http://localhost:5555`

### Task Monitoring

```bash
# List active tasks
curl http://localhost:8008/tasks

# Get task status
curl http://localhost:8008/tasks/{task_id}

# Get metrics
curl http://localhost:8008/metrics
```

---

## Performance

### Consolidation Time

- **50 episodes**: ~5 seconds (clustering) + ~10 seconds (LLM per cluster)
- **500 episodes**: ~30 seconds (clustering) + ~60 seconds (LLM)
- **1000 episodes**: ~60 seconds (clustering) + ~120 seconds (LLM)

**Bottleneck**: LLM API calls (can parallelize in future)

### Resource Usage

- **Memory**: ~500MB (Python + scikit-learn + models)
- **CPU**: Clustering is CPU-intensive (can use Zig acceleration)
- **Network**: LLM API calls (depends on prompt size)

---

## Example Usage

### Trigger Consolidation

```bash
# Async (returns immediately)
curl -X POST http://localhost:8008/consolidate \
  -H "Content-Type: application/json" \
  -d '{
    "time_window_hours": 48,
    "max_episodes": 500
  }'

# Response
{
  "task_id": "12345678-1234-1234-1234-123456789012",
  "status": "pending",
  "message": "Consolidation task started"
}

# Check status
curl http://localhost:8008/tasks/12345678-1234-1234-1234-123456789012

# Sync (blocks)
curl -X POST http://localhost:8008/consolidate/sync \
  -H "Content-Type: application/json" \
  -d '{"time_window_hours": 24}'
```

---

## Troubleshooting

### Celery Worker Not Starting

```
Error: Cannot connect to redis://localhost:6379/1
```

**Solution**: Start Redis:
```bash
docker run -d --name redis -p 6379:6379 redis:7-alpine
```

### LLM API Errors

```
openai.error.AuthenticationError: Incorrect API key
```

**Solution**: Set API key:
```bash
export CONSOLIDATION_LLM__API_KEY=sk-your-key-here
```

Or use template fallback:
```bash
export CONSOLIDATION_LLM__PROVIDER=local
```

### Not Enough Episodes

```
{
  "success": true,
  "message": "Insufficient episodes",
  "episodes_fetched": 5
}
```

**Solution**: Lower threshold:
```bash
export CONSOLIDATION_SCHEDULING__MIN_EPISODES=3
```

---

## Integration with Other Services

### Episodic Memory

**Fetch episodes**:
```
GET http://localhost:8004/list?limit=1000&created_after=2025-11-12T00:00:00Z
```

### Semantic Memory

**Store principle**:
```
POST http://localhost:8005/store
{
  "principle": {
    "name": "...",
    "description": "...",
    ...
  }
}
```

---

## Future Enhancements

- [ ] **Parallel LLM Calls**: Synthesize multiple principles concurrently
- [ ] **Incremental Clustering**: Update clusters without full recomputation
- [ ] **Zig Acceleration**: Use Zig libraries for similarity computation
- [ ] **Quality Metrics**: Track principle usage and effectiveness
- [ ] **Auto-tuning**: Optimize clustering parameters based on results
- [ ] **Multi-LLM Ensemble**: Combine outputs from multiple LLMs

---

## References

- **HDBSCAN**: https://hdbscan.readthedocs.io/
- **Celery**: https://docs.celeryq.dev/
- **OpenAI API**: https://platform.openai.com/docs
- **Anthropic API**: https://docs.anthropic.com/

---

**Version**: 0.1.0
**Status**: Production-ready
**Last Updated**: 2025-11-13
