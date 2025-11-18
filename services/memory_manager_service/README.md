# Memory Manager Service

**Reinforcement Learning-powered intelligent memory management for Omega-RAG.**

The Memory Manager Service uses a PPO (Proximal Policy Optimization) RL agent to learn optimal memory management policies, including:
- When to consolidate episodes into principles
- Retrieval parameter optimization (K value tuning)
- Cache warming strategies
- Memory cleanup policies

---

## Features

- **RL-Powered Decision Making**: PPO agent learns from system feedback
- **Multi-Service Integration**: Polls Working, Episodic, and Semantic memory services
- **Training API**: Train, save, and load RL models
- **State Management**: Track and update system state from real metrics
- **Action Recommendations**: Actionable guidance based on RL decisions

---

## State Space (7 dimensions)

1. **Working Memory Usage** (0-100%): Current working memory utilization
2. **Episodic Memory Size** (0-1M): Number of stored episodes
3. **Semantic Memory Size** (0-100K): Number of stored principles
4. **Cache Hit Rate** (0.0-1.0): Recent cache performance
5. **Task Success Rate** (0.0-1.0): Recent task execution success
6. **Time Since Consolidation** (seconds): Time since last consolidation
7. **Average Episode Quality** (0.0-1.0): Quality score of recent episodes

---

## Action Space (6 discrete actions)

| Action | Name | Description |
|--------|------|-------------|
| 0 | `no_action` | System is optimal, wait |
| 1 | `trigger_consolidation` | Cluster episodes and generate principles |
| 2 | `increase_retrieval_k` | Increase K for better context |
| 3 | `decrease_retrieval_k` | Decrease K for faster retrieval |
| 4 | `warm_cache` | Prefetch frequently accessed data |
| 5 | `clear_old_working_memory` | Clean up expired sessions |

---

## API Endpoints

### Health Check
```bash
GET /health
```

**Response**:
```json
{
  "service": "memory_manager",
  "version": "0.1.0",
  "status": "healthy",
  "agent_initialized": true,
  "current_state": [10.0, 15.0, 3.0, 0.75, 0.8, 120.0, 0.85],
  "last_action": 1,
  "last_action_time": "2025-11-13T12:34:56.789Z"
}
```

---

### Predict Action

Get RL agent's recommended action given current state.

```bash
POST /action/predict
```

**Request**:
```json
{
  "state": [25.5, 150.0, 12.0, 0.68, 0.72, 3600.0, 0.65]
}
```

**Response**:
```json
{
  "action": 1,
  "action_name": "trigger_consolidation",
  "state": [25.5, 150.0, 12.0, 0.68, 0.72, 3600.0, 0.65],
  "timestamp": "2025-11-13T12:34:56.789Z"
}
```

---

### Auto-Decide

Automatically fetch metrics from all memory services and make decision.

```bash
POST /decide
```

**Response**:
```json
{
  "action": 1,
  "action_name": "trigger_consolidation",
  "state": [15.2, 120.0, 8.0, 0.72, 0.75, 4200.0, 0.7],
  "timestamp": "2025-11-13T12:34:56.789Z",
  "recommendations": {
    "action": "Trigger consolidation",
    "description": "Cluster similar episodes and generate principles",
    "api_call": "http://localhost:8004/consolidate"
  }
}
```

---

### Update State

Update state from real system metrics.

```bash
POST /state/update
```

**Request**:
```json
{
  "working_memory_usage": 35.5,
  "episodic_memory_size": 250,
  "semantic_memory_size": 18,
  "cache_hit_rate": 0.75,
  "task_success_rate": 0.82,
  "time_since_consolidation": 7200.0,
  "avg_episode_quality": 0.78
}
```

**Response**:
```json
{
  "success": true,
  "state": [35.5, 250.0, 18.0, 0.75, 0.82, 7200.0, 0.78]
}
```

---

### Get Current State

```bash
GET /state/current
```

**Response**:
```json
{
  "state": [35.5, 250.0, 18.0, 0.75, 0.82, 7200.0, 0.78],
  "last_action": 1,
  "last_action_name": "trigger_consolidation",
  "last_action_time": "2025-11-13T12:34:56.789Z"
}
```

---

### Provide Feedback

Submit reward feedback for RL training.

```bash
POST /feedback
```

**Request**:
```json
{
  "state": [35.5, 250.0, 18.0, 0.75, 0.82, 7200.0, 0.78],
  "action": 1,
  "reward": 5.5,
  "next_state": [32.0, 245.0, 22.0, 0.78, 0.85, 0.0, 0.82],
  "done": false
}
```

**Response**:
```json
{
  "success": true,
  "message": "Feedback recorded"
}
```

---

### Train Agent

Trigger RL agent training.

```bash
POST /train
```

**Request**:
```json
{
  "total_timesteps": 10000
}
```

**Response**:
```json
{
  "success": true,
  "message": "Training completed for 10000 timesteps",
  "metrics": {
    "episode_rewards": [12.5, 15.3, 18.7, ...],
    "episode_lengths": [100, 98, 102, ...],
    "total_episodes": 50
  }
}
```

---

### Save Model

```bash
POST /model/save
```

**Request**:
```json
{
  "path": "./models/memory_manager_v2.zip"
}
```

**Response**:
```json
{
  "success": true,
  "path": "./models/memory_manager_v2.zip"
}
```

---

### Load Model

```bash
POST /model/load
```

**Request**:
```json
{
  "path": "./models/memory_manager_v2.zip"
}
```

**Response**:
```json
{
  "success": true,
  "path": "./models/memory_manager_v2.zip"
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
    "episode_rewards": [12.5, 15.3, 18.7, 20.1, 22.5],
    "episode_lengths": [100, 98, 102, 95, 105],
    "total_episodes": 150
  },
  "current_state": [35.5, 250.0, 18.0, 0.75, 0.82, 7200.0, 0.78]
}
```

---

## Configuration

Environment variables (prefix: `MEMORY_MANAGER_`):

```bash
# Service
MEMORY_MANAGER_HOST=0.0.0.0
MEMORY_MANAGER_PORT=8007

# RL Configuration
MEMORY_MANAGER_RL__ALGORITHM=PPO
MEMORY_MANAGER_RL__LEARNING_RATE=0.0003
MEMORY_MANAGER_RL__GAMMA=0.99
MEMORY_MANAGER_RL__BATCH_SIZE=64

# Memory Services
MEMORY_MANAGER_MEMORY_SERVICES__WORKING_MEMORY_URL=http://localhost:8003
MEMORY_MANAGER_MEMORY_SERVICES__EPISODIC_MEMORY_URL=http://localhost:8004
MEMORY_MANAGER_MEMORY_SERVICES__SEMANTIC_MEMORY_URL=http://localhost:8005

# Consolidation
MEMORY_MANAGER_CONSOLIDATION__MIN_EPISODES=10
MEMORY_MANAGER_CONSOLIDATION__SIMILARITY_THRESHOLD=0.8

# Model
MEMORY_MANAGER_MODEL_PATH=./models/memory_manager.zip

# Logging
MEMORY_MANAGER_LOG_LEVEL=INFO
```

---

## Running the Service

### Install Dependencies

```bash
cd services/memory_manager_service
pip install -r requirements.txt
```

### Run Service

```bash
python main.py
```

Service will start on `http://localhost:8007`.

---

## Usage Example

### 1. Check Health

```bash
curl http://localhost:8007/health
```

### 2. Auto-Decide (Recommended)

Let the service fetch metrics and decide:

```bash
curl -X POST http://localhost:8007/decide
```

### 3. Manual State Update + Prediction

```bash
# Update state
curl -X POST http://localhost:8007/state/update \
  -H "Content-Type: application/json" \
  -d '{
    "working_memory_usage": 45.0,
    "episodic_memory_size": 300,
    "semantic_memory_size": 25,
    "cache_hit_rate": 0.68,
    "task_success_rate": 0.75,
    "time_since_consolidation": 9000.0,
    "avg_episode_quality": 0.72
  }'

# Predict action
curl -X POST http://localhost:8007/action/predict \
  -H "Content-Type: application/json" \
  -d '{
    "state": [45.0, 300.0, 25.0, 0.68, 0.75, 9000.0, 0.72]
  }'
```

### 4. Train Agent

```bash
curl -X POST http://localhost:8007/train \
  -H "Content-Type: application/json" \
  -d '{"total_timesteps": 50000}'
```

### 5. Save Trained Model

```bash
curl -X POST http://localhost:8007/model/save \
  -H "Content-Type: application/json" \
  -d '{"path": "./models/memory_manager_trained.zip"}'
```

---

## Reward Function

The RL agent optimizes for:

```
reward = α × consolidation_success
       + β × cache_hit_rate
       + γ × task_success_rate
       - δ × memory_pressure
       - ε × unnecessary_actions
```

**Positive Rewards**:
- Successful consolidation: +5.0 to +10.0
- High cache hit rate: +0.5
- Efficient waiting: +0.01
- Effective cleanup: +2.0

**Negative Rewards**:
- High memory usage (>90%): -2.0
- Premature consolidation: -1.0
- Unnecessary actions: -0.5

---

## Integration with Other Services

The Memory Manager works as the "brain" of the system:

1. **Working Memory** → Monitors memory pressure, triggers cleanup
2. **Episodic Memory** → Monitors episode accumulation, triggers consolidation
3. **Semantic Memory** → Tracks principle count, guides consolidation frequency
4. **Caching Service** → Optimizes cache warming based on access patterns
5. **Consolidation Service** → Receives consolidation triggers

---

## Training Workflow

### Offline Training (Development)

```python
# Train on simulated environment
curl -X POST http://localhost:8007/train \
  -d '{"total_timesteps": 100000}'

# Save model
curl -X POST http://localhost:8007/model/save
```

### Online Learning (Production)

1. Service makes decisions via `/decide`
2. System executes actions
3. Metrics are collected
4. Feedback is provided via `/feedback`
5. Periodic retraining updates policy

---

## Performance Notes

- **Action Prediction**: <10ms (GPU inference) or <50ms (CPU)
- **Training**: 100K timesteps in ~10 minutes (CPU) or ~2 minutes (GPU)
- **Model Size**: ~2MB (PPO policy network)
- **Memory Usage**: ~500MB (PyTorch + Stable-Baselines3)

---

## Architecture

```
┌─────────────────────────────────────────────┐
│         Memory Manager Service              │
├─────────────────────────────────────────────┤
│  HTTP API (aiohttp)                         │
│  ┌─────────────────────────────────────┐   │
│  │  RLMemoryAgent (PPO)                │   │
│  │  - State: 7D vector                 │   │
│  │  - Actions: 6 discrete              │   │
│  │  - Policy Network (MLP)             │   │
│  └─────────────────────────────────────┘   │
│  ┌─────────────────────────────────────┐   │
│  │  MemoryManagerEnv (Gymnasium)       │   │
│  │  - Observation space                │   │
│  │  - Action space                     │   │
│  │  - Reward function                  │   │
│  └─────────────────────────────────────┘   │
└─────────────────┬───────────────────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
    ▼             ▼             ▼
Working      Episodic      Semantic
Memory       Memory        Memory
Service      Service       Service
```

---

## Monitoring

The Memory Manager Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{service="memory-manager",method,endpoint,status}` - Total requests
- `http_request_duration_seconds{service="memory-manager",method,endpoint}` - Request latency histogram
- `http_requests_in_progress{service="memory-manager",method,endpoint}` - In-progress requests

**Service Health**:
- `service_up{service="memory-manager"}` - Health status (1=healthy, 0=unhealthy)
- `service_info{service="memory-manager",version="1.0.0",tier="orchestration"}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "memory-manager",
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
  "service": "memory-manager",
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
rate(http_requests_total{service="memory-manager"}[5m])

# Error rate
rate(http_requests_total{service="memory-manager",status=~"5.."}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{service="memory-manager"}[5m]))
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for Memory Manager Service
- Orchestration tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get memory-manager metrics
curl http://localhost:8012/api/v1/services/memory-manager

# Get orchestration tier overview
curl http://localhost:8012/api/v1/tiers/orchestration
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All memory-manager logs
{service="memory-manager"}

# Error logs only
{service="memory-manager"} | json | level="ERROR"

# Specific events
{service="memory-manager"} | json | event="request_processed"

# Average latency
avg_over_time({service="memory-manager"} | json | unwrap duration [5m])
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.

## Future Enhancements

- [ ] Multi-agent RL (separate agents per memory tier)
- [ ] Curiosity-driven exploration
- [ ] Meta-learning for quick domain adaptation
- [ ] Distributed training across multiple environments
- [ ] Model ensemble for robust decisions
- [ ] Explainability via attention mechanisms

---

## References

- **PPO**: Schulman et al., "Proximal Policy Optimization Algorithms" (2017)
- **Stable-Baselines3**: https://stable-baselines3.readthedocs.io/
- **Gymnasium**: https://gymnasium.farama.org/

---

**Version**: 0.1.0
**Status**: Production-ready
**Last Updated**: 2025-11-13
