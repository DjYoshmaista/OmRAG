# Agent Management Service

The Agent Management Service orchestrates agent lifecycle management for the O-RAG system. It provides a complete API for creating, configuring, executing, and monitoring autonomous agents that coordinate with Meta Planner, Executor, and LLM Config services.

**Status**: ✅ Week 4 Complete - Full Implementation
**Port**: 8017
**Tier**: Orchestration
**Dependencies**: Redis (DB 9), Executor Service (8010), LLM Config Service (8014), Meta Planner Service (8009)

---

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [API Endpoints](#api-endpoints)
- [Data Models](#data-models)
- [Agent Types](#agent-types)
- [Configuration](#configuration)
- [Development](#development)
- [Testing](#testing)
- [Monitoring](#monitoring)
- [Integration](#integration)
- [Future Work](#future-work)

---

## ✨ Features

### Core Functionality
- **Agent Lifecycle Management**: Create, configure, execute, pause, resume, terminate agents
- **5 Agent Types**: Planner, Executor, Memory, Retrieval, Custom agents
- **State Management**: Complete agent state tracking with context, variables, checkpoints
- **Execution Coordination**: Integration with Meta Planner and Executor services
- **Metrics Tracking**: Runtime metrics (executions, tokens, duration, error rates)
- **Event Logging**: Complete audit trail of agent lifecycle events
- **Bulk Operations**: Operate on multiple agents simultaneously

### Agent Features
- **Configuration Management**: LLM config integration, timeouts, iteration limits
- **Capability System**: Extensible agent capabilities with versioning
- **Priority Levels**: Low, Normal, High, Critical execution priorities
- **Auto-Checkpointing**: Resume from checkpoints every N iterations
- **Resource Limits**: Per-user agent limits, concurrent execution limits
- **Status Transitions**: 7-state lifecycle (initializing → idle → running → completed/failed)

### Integration (Mock in Week 1-7, Real in Week 8+)
- **Executor Service (8010)**: Task execution with tools
- **LLM Config Service (8014)**: Model configuration retrieval
- **Meta Planner Service (8009)**: Execution plan generation

### Monitoring
- **Prometheus Metrics**: Agent counts, execution metrics, integration call metrics
- **Structured Logging**: JSON logs with structlog
- **Health Checks**: Redis connection monitoring

---

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────────────────┐
│           Agent Management Service (8017)                      │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐      ┌─────────────────────────┐           │
│  │   FastAPI    │─────▶│   AgentManager          │           │
│  │   HTTP API   │      │   - CRUD Operations     │           │
│  └──────────────┘      │   - Lifecycle Control   │           │
│                         │   - Execution           │           │
│                         │   - Statistics          │           │
│                         └─────────────────────────┘           │
│                                      │                         │
│                                      ▼                         │
│                              ┌──────────────┐                 │
│                              │    Redis     │                 │
│                              │    DB 9      │                 │
│                              └──────────────┘                 │
│                                                                 │
│  ┌───────────────── Mock Integration Clients ──────────────┐  │
│  │ ⚠ Week 1-7: Placeholder implementations                │  │
│  │ ✓ Week 8+: Real HTTP clients with httpx                │  │
│  │                                                          │  │
│  │  MockExecutorClient ────▶ Executor Service (8010)      │  │
│  │  MockLLMConfigClient ───▶ LLM Config Service (8014)    │  │
│  │  MockMetaPlannerClient ─▶ Meta Planner Service (8009)  │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

**Agent Execution Flow**:
```
1. User creates agent → Agent in IDLE state
2. User executes agent with task
3. Get LLM config from LLM Config Service
4. Request execution plan from Meta Planner Service
5. Execute task via Executor Service
6. Update agent state, metrics, and status
7. Return execution result to user
```

---

## 🌐 API Endpoints

### Health & Monitoring

#### `GET /health`
Health check endpoint.

**Response (200):**
```json
{
  "status": "healthy",
  "service": "agent-management-service",
  "version": "1.0.0",
  "dependencies": {
    "redis": "healthy"
  }
}
```

#### `GET /metrics`
Prometheus metrics endpoint.

---

### Agent Management

#### `POST /api/v1/agents`
Create a new agent.

**Request Body:**
```json
{
  "user_id": "user-123",
  "agent_type": "executor",
  "name": "My Executor Agent",
  "description": "An agent for executing tasks",
  "priority": "normal",
  "config": {
    "llm_config_id": "config-123",
    "max_iterations": 10,
    "timeout_seconds": 300,
    "temperature": 0.7,
    "max_tokens": 2000,
    "memory_enabled": true,
    "tools_enabled": true,
    "capabilities": [
      {
        "name": "code_execution",
        "version": "1.0",
        "description": "Execute Python code",
        "enabled": true
      }
    ]
  },
  "tags": ["production", "executor"],
  "metadata": {
    "owner": "team-alpha",
    "project": "project-x"
  }
}
```

**Response (201):**
```json
{
  "agent_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user-123",
  "agent_type": "executor",
  "name": "My Executor Agent",
  "description": "An agent for executing tasks",
  "status": "idle",
  "priority": "normal",
  "config": {
    "llm_config_id": "config-123",
    "max_iterations": 10,
    "timeout_seconds": 300,
    "temperature": 0.7,
    "max_tokens": 2000,
    "memory_enabled": true,
    "tools_enabled": true,
    "capabilities": [
      {
        "name": "code_execution",
        "version": "1.0",
        "description": "Execute Python code",
        "parameters": {},
        "enabled": true
      }
    ],
    "custom_parameters": {}
  },
  "state": {
    "current_task_id": null,
    "iteration_count": 0,
    "context": {},
    "variables": {},
    "last_output": null,
    "last_error": null,
    "checkpoint_data": null
  },
  "metrics": {
    "total_executions": 0,
    "successful_executions": 0,
    "failed_executions": 0,
    "average_duration_seconds": 0.0,
    "total_tokens_used": 0,
    "last_execution_time": null,
    "error_rate": 0.0
  },
  "tags": ["production", "executor"],
  "metadata": {
    "owner": "team-alpha",
    "project": "project-x"
  },
  "created_at": "2025-11-26T10:00:00Z",
  "updated_at": "2025-11-26T10:00:00Z",
  "started_at": null,
  "completed_at": null
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8017/api/v1/agents \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-123",
    "agent_type": "executor",
    "name": "Test Agent"
  }'
```

---

#### `GET /api/v1/agents`
List agents with optional filters.

**Query Parameters:**
- `user_id` (optional): Filter by user ID
- `agent_type` (optional): Filter by agent type (planner, executor, memory, retrieval, custom)
- `status` (optional): Filter by status
- `priority` (optional): Filter by priority
- `limit` (default: 50, max: 500): Maximum results
- `offset` (default: 0): Result offset

**Response (200):**
```json
[
  {
    "agent_id": "agent-1",
    "user_id": "user-123",
    "agent_type": "executor",
    "name": "Agent 1",
    "status": "idle",
    "priority": "normal",
    "created_at": "2025-11-26T10:00:00Z"
  },
  {
    "agent_id": "agent-2",
    "user_id": "user-123",
    "agent_type": "planner",
    "name": "Agent 2",
    "status": "running",
    "priority": "high",
    "created_at": "2025-11-26T10:05:00Z"
  }
]
```

---

#### `GET /api/v1/agents/{agent_id}`
Get a specific agent.

**Response (200):**
```json
{
  "agent_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user-123",
  "agent_type": "executor",
  "name": "My Agent",
  "status": "idle",
  "config": { "..." },
  "state": { "..." },
  "metrics": { "..." }
}
```

---

#### `PUT /api/v1/agents/{agent_id}`
Update an agent's configuration.

**Request Body:**
```json
{
  "name": "Updated Name",
  "description": "Updated description",
  "priority": "high",
  "config": {
    "max_iterations": 15,
    "timeout_seconds": 600
  },
  "tags": ["updated", "production"],
  "metadata": {
    "version": "2.0"
  }
}
```

**Response (200):**
Returns the updated agent.

---

#### `DELETE /api/v1/agents/{agent_id}`
Delete an agent and all its associated data.

**Response (204):**
Agent deleted successfully.

---

### Agent Execution

#### `POST /api/v1/agents/{agent_id}/execute`
Execute an agent with a task.

The agent must be in `idle` or `paused` status to execute.

**Request Body:**
```json
{
  "task": "Analyze the sales data and generate a summary report",
  "context": {
    "data_source": "sales_db",
    "time_period": "last_quarter"
  },
  "parameters": {
    "format": "markdown",
    "include_charts": true
  },
  "timeout_override": 600
}
```

**Response (200):**
```json
{
  "execution_id": "exec-550e8400-e29b-41d4-a716-446655440000",
  "agent_id": "550e8400-e29b-41d4-a716-446655440000",
  "task": "Analyze the sales data and generate a summary report",
  "status": "success",
  "output": "# Sales Summary Report\n\nQ4 2025 sales increased by 23%...",
  "error": null,
  "iterations": 5,
  "tokens_used": 1250,
  "duration_seconds": 45.2,
  "context_updates": {
    "report_generated": true,
    "charts_created": 3
  },
  "started_at": "2025-11-26T10:00:00Z",
  "completed_at": "2025-11-26T10:00:45Z"
}
```

**Execution Process**:
1. Agent status changes to `running`
2. Get execution plan from Meta Planner Service
3. Execute task via Executor Service
4. Update agent state and metrics
5. Agent status changes to `completed` or `failed`
6. Return execution result

---

#### `POST /api/v1/agents/{agent_id}/pause`
Pause a running agent.

**Response (200):**
Returns the agent with status `paused`.

---

#### `POST /api/v1/agents/{agent_id}/resume`
Resume a paused agent.

**Response (200):**
Returns the agent with status `idle`.

---

#### `POST /api/v1/agents/{agent_id}/terminate`
Terminate an agent (sets status to `terminated`).

**Response (200):**
Returns the terminated agent.

---

### Statistics

#### `GET /api/v1/agents/stats`
Get agent statistics.

**Query Parameters:**
- `user_id` (optional): Filter by user ID

**Response (200):**
```json
{
  "total_agents": 25,
  "by_type": {
    "planner": 5,
    "executor": 12,
    "memory": 4,
    "retrieval": 3,
    "custom": 1
  },
  "by_status": {
    "idle": 15,
    "running": 3,
    "paused": 2,
    "completed": 4,
    "failed": 1
  },
  "total_executions": 150,
  "success_rate": 0.94,
  "average_duration": 38.5
}
```

---

## 📊 Data Models

### Agent

```python
{
  "agent_id": str,              # Auto-generated UUID
  "user_id": str,               # User identifier
  "agent_type": AgentType,      # planner, executor, memory, retrieval, custom
  "name": str,                  # Agent name (1-200 chars)
  "description": str | null,    # Agent description (max 1000 chars)
  "status": AgentStatus,        # Current status
  "priority": AgentPriority,    # Execution priority
  "config": AgentConfig,        # Agent configuration
  "state": AgentState,          # Current state
  "metrics": AgentMetrics,      # Runtime metrics
  "tags": List[str],            # Agent tags
  "metadata": Dict[str, Any],   # Additional metadata
  "created_at": datetime,
  "updated_at": datetime,
  "started_at": datetime | null,
  "completed_at": datetime | null
}
```

### AgentStatus (Enum)

- `initializing`: Agent is being initialized
- `idle`: Agent is ready for execution
- `running`: Agent is currently executing
- `paused`: Agent execution is paused
- `completed`: Agent completed execution
- `failed`: Agent execution failed
- `terminated`: Agent has been terminated

### AgentType (Enum)

- `planner`: Meta-planning agent
- `executor`: Task execution agent
- `memory`: Memory management agent
- `retrieval`: Information retrieval agent
- `custom`: User-defined agent

### AgentPriority (Enum)

- `low`: Low priority
- `normal`: Normal priority
- `high`: High priority
- `critical`: Critical priority

### AgentConfig

```python
{
  "llm_config_id": str | null,          # Reference to LLM configuration
  "max_iterations": int,                 # Maximum execution iterations (1-100)
  "timeout_seconds": int,                # Execution timeout (10-3600)
  "temperature": float,                  # LLM temperature (0.0-2.0)
  "max_tokens": int,                     # Maximum tokens per response (1-32000)
  "memory_enabled": bool,                # Enable memory integration
  "tools_enabled": bool,                 # Enable tool usage
  "capabilities": List[AgentCapability], # Agent capabilities
  "custom_parameters": Dict[str, Any]    # Custom configuration
}
```

### AgentMetrics

```python
{
  "total_executions": int,              # Total execution count
  "successful_executions": int,         # Successful executions
  "failed_executions": int,             # Failed executions
  "average_duration_seconds": float,    # Average execution duration
  "total_tokens_used": int,             # Total LLM tokens consumed
  "last_execution_time": datetime | null,
  "error_rate": float                   # Error rate (0.0 to 1.0)
}
```

### ExecutionResult

```python
{
  "execution_id": str,                  # Auto-generated UUID
  "agent_id": str,                      # Agent ID
  "task": str,                          # Task that was executed
  "status": str,                        # success, failure, timeout
  "output": str | null,                 # Agent output
  "error": str | null,                  # Error message if failed
  "iterations": int,                    # Number of iterations executed
  "tokens_used": int,                   # Total tokens consumed
  "duration_seconds": float,            # Execution duration
  "context_updates": Dict[str, Any],    # Updated context
  "started_at": datetime,
  "completed_at": datetime | null
}
```

---

## 🤖 Agent Types

### Planner Agent
**Purpose**: Generate execution plans for complex tasks
**Capabilities**: Strategic planning, task decomposition, resource allocation
**LLM Config**: Higher temperature (0.3-0.5) for creative planning

### Executor Agent
**Purpose**: Execute tasks using available tools
**Capabilities**: Code execution, file operations, API calls
**LLM Config**: Lower temperature (0.2-0.3) for deterministic execution

### Memory Agent
**Purpose**: Manage memory consolidation and retrieval
**Capabilities**: Memory indexing, semantic search, consolidation
**LLM Config**: Balanced temperature (0.5-0.7)

### Retrieval Agent
**Purpose**: Retrieve relevant information from knowledge bases
**Capabilities**: Semantic search, document ranking, query expansion
**LLM Config**: Lower temperature (0.1-0.3) for precise retrieval

### Custom Agent
**Purpose**: User-defined agent types
**Capabilities**: User-specified capabilities
**LLM Config**: User-configured

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | HTTP server port | `8017` |
| `HOST` | HTTP server host | `0.0.0.0` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `REDIS_HOST` | Redis hostname | `localhost` |
| `REDIS_PORT` | Redis port | `6379` |
| `REDIS_DB_AGENTS` | Redis DB index | `9` |
| `REDIS_PASSWORD` | Redis password | `` |
| `REDIS_MAX_CONNECTIONS` | Max Redis connections | `10` |
| `DEFAULT_MAX_ITERATIONS` | Default max iterations | `10` |
| `DEFAULT_TIMEOUT_SECONDS` | Default timeout | `300` |
| `MAX_TIMEOUT_SECONDS` | Maximum timeout | `3600` |
| `MAX_CONCURRENT_AGENTS` | Max concurrent agents | `50` |
| `MAX_AGENTS_PER_USER` | Max agents per user | `100` |
| `MAX_CAPABILITIES_PER_AGENT` | Max capabilities per agent | `20` |
| `AGENT_IDLE_TIMEOUT_SECONDS` | Idle timeout | `1800` |
| `ENABLE_MOCK_CLIENTS` | Use mock integration clients | `true` |
| `EXECUTOR_SERVICE_URL` | Executor Service URL | `http://executor-service:8010` |
| `LLM_CONFIG_SERVICE_URL` | LLM Config Service URL | `http://llm-config-service:8014` |
| `META_PLANNER_SERVICE_URL` | Meta Planner Service URL | `http://meta-planner-service:8009` |

### Redis Key Structure

- **Agents**: `agent:instance:{agent_id}`
- **Executions**: `agent:execution:{execution_id}`
- **Events**: `agent:event:{agent_id}:{event_id}`
- **User Agents**: `agent:user_agents:{user_id}` (set)
- **Type Index**: `agent:type_agents:{agent_type}` (set)

---

## 🔧 Development

### Running Locally

```bash
# Install dependencies
pip install -r services/agent_management_service/requirements.txt

# Set environment variables
export REDIS_HOST=localhost
export REDIS_DB_AGENTS=9

# Run the service
python -m services.agent_management_service.main
```

### Docker Build

```bash
# Build image
docker build -t orag-agent-management-service \
  -f services/agent_management_service/Dockerfile .

# Run container
docker run -p 8017:8017 \
  -e REDIS_HOST=redis \
  -e REDIS_DB_AGENTS=9 \
  orag-agent-management-service
```

---

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest services/agent_management_service/tests/

# Run with coverage
pytest services/agent_management_service/tests/ \
  --cov=services/agent_management_service \
  --cov-report=html

# Run specific test file
pytest services/agent_management_service/tests/test_models.py
pytest services/agent_management_service/tests/test_agent_manager.py
pytest services/agent_management_service/tests/test_main.py
```

### Test Structure

- **test_models.py**: Pydantic model validation tests (50+ tests)
- **test_agent_manager.py**: Business logic tests with Redis (30+ tests)
- **test_main.py**: API endpoint integration tests (25+ tests)
- **conftest.py**: Shared fixtures and test infrastructure

### Test Coverage Target
**Goal**: 80%+ coverage across all modules

---

## 📈 Monitoring

### Prometheus Metrics

```python
# Agent Metrics
agents_total{user_id, agent_type, priority}
agents_active{agent_type, status}
agent_status_changes_total{agent_type, from_status, to_status}

# Execution Metrics
agent_executions_total{agent_id, agent_type, status}
agent_execution_duration_seconds{agent_type, status}
agent_execution_iterations{agent_type}
agent_execution_tokens_used{agent_type}

# Performance Metrics
agent_success_rate{agent_id, agent_type}
agent_error_rate{agent_id, agent_type}
agent_average_duration_seconds{agent_id, agent_type}

# Integration Metrics
executor_service_calls_total{operation, status}
llm_config_service_calls_total{operation, status}
meta_planner_service_calls_total{operation, status}

# API Metrics
api_requests_total{method, endpoint, status}
api_request_duration_seconds{method, endpoint}
```

### Example Queries

```promql
# Active agents by type
sum(agents_active) by (agent_type)

# Agent execution success rate
rate(agent_executions_total{status="success"}[5m]) /
rate(agent_executions_total[5m])

# Average execution duration (95th percentile)
histogram_quantile(0.95, agent_execution_duration_seconds_bucket)

# Agents created per hour
rate(agents_total[1h]) * 3600
```

---

## 🔗 Integration

### Mock Clients (Week 1-7)

All integrations use **mock clients** with clear ⚠ MOCK warnings:

- **MockExecutorClient**: Simulates task execution
- **MockLLMConfigClient**: Returns simulated LLM configurations
- **MockMetaPlannerClient**: Returns simulated execution plans

### Real Implementation (Week 8+)

In Week 8, mock clients will be replaced with real HTTP implementations:

```python
# Week 8+: Real Executor Client
class ExecutorClient:
    async def execute_task(self, task, tools, context, timeout):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/execute",
                json={
                    "task": task,
                    "tools": tools,
                    "context": context,
                    "timeout": timeout
                }
            )
            return response.json()
```

### Integration Points

1. **Executor Service** (Port 8010):
   - Execute tasks with tools
   - Get execution status
   - Cancel running executions

2. **LLM Config Service** (Port 8014):
   - Get LLM configurations by ID
   - Get recommended configs by agent type
   - Validate configurations

3. **Meta Planner Service** (Port 8009):
   - Create execution plans
   - Refine plans based on feedback
   - Get plan status

---

## 🚀 Future Work

### Week 8+ (Real Integration)

- [ ] Replace MockExecutorClient with real HTTP client
- [ ] Replace MockLLMConfigClient with real HTTP client
- [ ] Replace MockMetaPlannerClient with real HTTP client
- [ ] Implement retry logic for failed integrations
- [ ] Add circuit breaker for external service calls

### Additional Features

- [ ] Agent collaboration (multi-agent coordination)
- [ ] Agent templates (pre-configured agent types)
- [ ] Execution history and replay
- [ ] Real-time execution streaming
- [ ] Agent performance dashboards
- [ ] Cost tracking (token usage, execution time)
- [ ] Agent versioning and rollback
- [ ] Scheduled agent executions
- [ ] Webhook notifications for agent events
- [ ] Agent skill marketplace

---

## 📚 Additional Resources

- **Main Documentation**: `/documentation/COMPREHENSIVE_REFERENCE.md`
- **Architecture**: `/documentation/ARCHITECTURE.md`
- **Development Roadmap**: `/documentation/DEVELOPMENT_ROADMAP.md`
- **Phases 9-13 Plan**: `/documentation/PHASES_9_13_IMPLEMENTATION_PLAN.md`

---

**Version**: 1.0.0
**Last Updated**: 2025-11-26
**Maintainer**: O-RAG Development Team
