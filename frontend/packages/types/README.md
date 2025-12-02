# @omrag/types

TypeScript type definitions for all O-RAG backend services.

## 📦 Installation

```bash
pnpm add @omrag/types
```

## 🚀 Usage

```typescript
import type { User, Plan, Agent, Episode } from '@omrag/types';

// Or import from specific modules
import type { User, LoginRequest } from '@omrag/types/auth';
import type { Plan, CreatePlanRequest } from '@omrag/types/planning';
import type { Agent, CreateAgentRequest } from '@omrag/types/ai';
```

## 📚 Available Types

### Common Types
- `HealthResponse` - Standard health check response
- `ErrorResponse` - Standard error response
- `PaginationParams` - Pagination parameters
- `PaginatedResponse<T>` - Paginated response wrapper
- `Timestamps` - Created/updated timestamps
- `Metadata` - Key-value metadata

### Auth Types (Port 8013)
- `User` - User entity
- `UserRole` - User role enum
- `LoginRequest` - Login request
- `RegisterRequest` - Registration request
- `TokenResponse` - JWT token response
- And more...

### Memory Types (Ports 8003-8008)
- `Episode` - Episodic memory episode
- `Principle` - Semantic memory principle
- `WorkingMemoryItem` - Working memory item
- `CacheEntry` - Cache entry
- `MemoryState` - Memory system state
- `ConsolidationRequest` - Consolidation request
- And more...

### Planning & Execution Types (Ports 8009-8011)
- `Plan` - Execution plan
- `Subtask` - Plan subtask
- `ExecutionResult` - Execution result
- `Tool` - Tool definition
- `Document` - Document for ranking
- And more...

### AI Configuration Types (Ports 8014-8017)
- `LLMProvider` - LLM provider
- `LLMModel` - LLM model
- `LLMConfig` - LLM configuration
- `TrainingJob` - Training job
- `KBDocument` - Knowledge base document
- `Agent` - Agent definition
- And more...

### Monitoring Types (Ports 8001, 8002, 8012)
- `ServiceMetrics` - Service metrics
- `LogEntry` - Log entry
- `ActionableEvent` - Actionable event
- `SystemHealth` - System health status
- `Collection` - Vector collection
- `EmbeddingRequest` - Embedding request
- And more...

## 🔧 Service Mapping

| Service | Port | Type Module |
|---------|------|-------------|
| Vector Store | 8001 | `monitoring.ts` |
| Embedding | 8002 | `monitoring.ts` |
| Working Memory | 8003 | `memory.ts` |
| Episodic Memory | 8004 | `memory.ts` |
| Semantic Memory | 8005 | `memory.ts` |
| Caching | 8006 | `memory.ts` |
| Memory Manager | 8007 | `memory.ts` |
| Consolidation | 8008 | `memory.ts` |
| Distillation | 8009 | `planning.ts` |
| Meta Planner | 8010 | `planning.ts` |
| Executor | 8011 | `planning.ts` |
| Monitoring Aggregator | 8012 | `monitoring.ts` |
| Auth | 8013 | `auth.ts` |
| LLM Config | 8014 | `ai.ts` |
| Training | 8015 | `ai.ts` |
| Knowledge Base | 8016 | `ai.ts` |
| Agent Management | 8017 | `ai.ts` |

## 📄 License

MIT
