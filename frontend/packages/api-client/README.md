# @omrag/api-client

TypeScript HTTP clients for all 17 OmRAG backend services. Built on [ky](https://github.com/sindresorhus/ky) with automatic retry logic, error handling, and JWT authentication.

## Features

- ✅ **17 Service Clients** - Complete coverage of all backend services
- ✅ **Type Safety** - Full TypeScript support with `@omrag/types`
- ✅ **Auto Retry** - Automatic retries for network failures (408, 429, 5xx)
- ✅ **Error Handling** - Custom error classes for different HTTP status codes
- ✅ **Auth Management** - Automatic JWT token management
- ✅ **Tree Shakeable** - Import only the clients you need

## Installation

```bash
pnpm add @omrag/api-client
```

## Quick Start

### Option 1: Factory Function (Recommended)

Create all clients with shared configuration:

```typescript
import { createClients } from '@omrag/api-client';

const clients = createClients({
  baseUrl: 'http://localhost', // Base URL for all services
  timeout: 30000,              // 30s timeout
  retries: 3,                  // 3 retry attempts
});

// Login
const { user, access_token } = await clients.auth.login({
  username: 'admin',
  password: 'secure-password',
});

// Create a plan
const plan = await clients.metaPlanner.createPlan({
  user_id: user.user_id,
  problem: 'Build a web scraper',
  goal: 'Extract product data from e-commerce site',
});

// Execute the plan
const execution = await clients.executor.executePlan({
  plan_id: plan.plan_id,
  user_id: user.user_id,
});
```

### Option 2: Individual Clients

Import and configure specific clients:

```typescript
import { AuthClient, MetaPlannerClient } from '@omrag/api-client';

const authClient = new AuthClient({
  baseUrl: 'http://localhost:8013',
  timeout: 10000,
});

const plannerClient = new MetaPlannerClient({
  baseUrl: 'http://localhost:8010',
});

const { access_token } = await authClient.login({
  username: 'admin',
  password: 'password',
});

// Set token for authenticated requests
plannerClient.setAccessToken(access_token);
```

## Service Clients

### Authentication (Port 8013)

```typescript
import { AuthClient } from '@omrag/api-client';

const auth = new AuthClient();

// Register new user
const user = await auth.register({
  username: 'john',
  email: 'john@example.com',
  password: 'secure-pass',
});

// Login
const tokens = await auth.login({
  username: 'john',
  password: 'secure-pass',
});

// Get current user
const currentUser = await auth.getCurrentUser();

// Refresh token
const newTokens = await auth.refreshToken({
  refresh_token: tokens.refresh_token,
});

// Logout
await auth.logout();
```

### Memory Services

#### Working Memory (Port 8003)

```typescript
import { WorkingMemoryClient } from '@omrag/api-client';

const workingMemory = new WorkingMemoryClient();

// Set working memory
await workingMemory.set({
  key: 'current_task',
  value: { task_id: '123', status: 'in_progress' },
  ttl: 3600,
});

// Get working memory
const item = await workingMemory.get('current_task');

// List all items
const items = await workingMemory.list({ limit: 10 });
```

#### Episodic Memory (Port 8004)

```typescript
import { EpisodicMemoryClient } from '@omrag/api-client';

const episodicMemory = new EpisodicMemoryClient();

// Create episode
const episode = await episodicMemory.createEpisode({
  user_id: 'user-123',
  problem: 'Debug authentication issue',
  plan: 'Check logs, verify JWT tokens',
  trajectory: [
    { tool: 'log_viewer', input: { service: 'auth' }, output: 'Found expired token' },
  ],
  outcome: 'Fixed by refreshing token',
  success: true,
});

// Search episodes
const results = await episodicMemory.searchEpisodes({
  user_id: 'user-123',
  query: 'authentication',
  limit: 5,
});
```

#### Semantic Memory (Port 8005)

```typescript
import { SemanticMemoryClient } from '@omrag/api-client';

const semanticMemory = new SemanticMemoryClient();

// Create principle
const principle = await semanticMemory.createPrinciple({
  user_id: 'user-123',
  description: 'Always validate input before processing',
  category: 'security',
  source_episodes: ['episode-1', 'episode-2'],
  confidence: 0.95,
});

// Search principles
const principles = await semanticMemory.searchPrinciples({
  user_id: 'user-123',
  query: 'security best practices',
  limit: 10,
});
```

#### Caching Service (Port 8006)

```typescript
import { CachingClient } from '@omrag/api-client';

const cache = new CachingClient();

// Set cache entry
await cache.set({
  key: 'user:123:profile',
  value: { name: 'John', email: 'john@example.com' },
  ttl: 3600,
});

// Get cache entry
const entry = await cache.get('user:123:profile');

// Get cache stats
const stats = await cache.stats();

// Clear cache
await cache.clear();
```

### Planning & Execution

#### Meta Planner (Port 8010)

```typescript
import { MetaPlannerClient } from '@omrag/api-client';

const planner = new MetaPlannerClient();

// Create plan
const plan = await planner.createPlan({
  user_id: 'user-123',
  problem: 'Build REST API',
  goal: 'Create CRUD endpoints for users',
  context: 'Using FastAPI and PostgreSQL',
});

// Validate plan
const validation = await planner.validatePlan({
  plan_id: plan.plan_id,
});

// Refine plan
const refinedPlan = await planner.refinePlan(plan.plan_id, {
  feedback: 'Add authentication middleware',
});
```

#### Executor (Port 8011)

```typescript
import { ExecutorClient } from '@omrag/api-client';

const executor = new ExecutorClient();

// Execute plan
const execution = await executor.executePlan({
  plan_id: 'plan-123',
  user_id: 'user-123',
});

// Get execution status
const result = await executor.getExecution(execution.execution_id);

// List available tools
const tools = await executor.listTools();

// Execute single tool
const toolResult = await executor.executeTool({
  tool_name: 'code_executor',
  input: { code: 'print("Hello")' },
});
```

### AI Configuration

#### LLM Config (Port 8014)

```typescript
import { LLMConfigClient } from '@omrag/api-client';

const llmConfig = new LLMConfigClient();

// List providers
const providers = await llmConfig.listProviders();

// Get provider models
const models = await llmConfig.getProviderModels('openai');

// Save config
const config = await llmConfig.saveConfig({
  user_id: 'user-123',
  provider_id: 'openai',
  model_id: 'gpt-4',
  temperature: 0.7,
  max_tokens: 2048,
});

// Test config
const test = await llmConfig.testConfig({
  config_id: config.config_id,
  prompt: 'What is 2+2?',
});
```

#### Agent Management (Port 8017)

```typescript
import { AgentManagementClient } from '@omrag/api-client';

const agentMgmt = new AgentManagementClient();

// Create agent
const agent = await agentMgmt.createAgent({
  name: 'Code Reviewer',
  description: 'Reviews code for best practices',
  type: 'autonomous',
  capabilities: ['code_analysis', 'security_check'],
  config: {
    model: 'gpt-4',
    temperature: 0.3,
  },
});

// Execute agent
const result = await agentMgmt.executeAgent(agent.agent_id, {
  task: 'Review this code',
  input: { code: 'function add(a, b) { return a + b; }' },
});

// Get statistics
const stats = await agentMgmt.getStatistics();
```

### Monitoring & Infrastructure

#### Monitoring Aggregator (Port 8012)

```typescript
import { MonitoringClient } from '@omrag/api-client';

const monitoring = new MonitoringClient();

// Get system health
const health = await monitoring.getSystemHealth();

// Query metrics
const metrics = await monitoring.queryMetrics({
  service_names: ['auth_service', 'meta_planner_service'],
  metric_names: ['request_count', 'error_rate'],
  start_time: new Date(Date.now() - 3600000).toISOString(),
  end_time: new Date().toISOString(),
});

// Query logs
const logs = await monitoring.queryLogs({
  service_name: 'executor_service',
  level: 'ERROR',
  limit: 50,
});

// Get actionable events
const events = await monitoring.getActionableEvents({
  severity: 'critical',
  limit: 10,
});
```

#### Vector Store (Port 8001)

```typescript
import { VectorStoreClient } from '@omrag/api-client';

const vectorStore = new VectorStoreClient();

// Create collection
const collection = await vectorStore.createCollection({
  collection_name: 'documents',
  dimension: 768,
  metric_type: 'cosine',
});

// Insert vectors
await vectorStore.insertVectors('documents', {
  vectors: [
    {
      id: 'doc-1',
      vector: [0.1, 0.2, ...], // 768-dimensional vector
      metadata: { title: 'Introduction', author: 'John' },
    },
  ],
});

// Search vectors
const results = await vectorStore.searchVectors('documents', {
  query_vector: [0.15, 0.25, ...],
  limit: 10,
  filter: { author: 'John' },
});
```

#### Embedding Service (Port 8002)

```typescript
import { EmbeddingClient } from '@omrag/api-client';

const embedding = new EmbeddingClient();

// Embed text
const result = await embedding.embed({
  text: 'Hello, world!',
  model: 'sentence-transformers/all-MiniLM-L6-v2',
});

// Batch embed
const batchResult = await embedding.batchEmbed({
  texts: ['Text 1', 'Text 2', 'Text 3'],
  model: 'sentence-transformers/all-MiniLM-L6-v2',
});

// List models
const models = await embedding.listModels();
```

## Error Handling

All clients throw custom error classes for better error handling:

```typescript
import {
  ApiError,
  AuthError,
  NotFoundError,
  ValidationError,
  AuthClient,
} from '@omrag/api-client';

const auth = new AuthClient();

try {
  await auth.login({ username: 'invalid', password: 'wrong' });
} catch (error) {
  if (error instanceof AuthError) {
    console.error('Authentication failed:', error.message);
    // Error has errorResponse with details
    console.error('Details:', error.errorResponse);
  } else if (error instanceof ValidationError) {
    console.error('Validation error:', error.message);
  } else if (error instanceof NotFoundError) {
    console.error('Resource not found:', error.message);
  } else if (error instanceof ApiError) {
    console.error('API error:', error.statusCode, error.message);
  }
}
```

## Authentication Flow

```typescript
import { createClients } from '@omrag/api-client';

const clients = createClients();

// 1. Login
const { access_token, refresh_token } = await clients.auth.login({
  username: 'admin',
  password: 'password',
});

// 2. Token is automatically set in auth client
// All other clients need token manually
clients.metaPlanner.setAccessToken(access_token);
clients.executor.setAccessToken(access_token);

// 3. Make authenticated requests
const plans = await clients.metaPlanner.listPlans({ userId: 'user-123' });

// 4. Refresh token when needed
const newTokens = await clients.auth.refreshToken({ refresh_token });
clients.metaPlanner.setAccessToken(newTokens.access_token);

// 5. Logout
await clients.auth.logout();
```

## Configuration

Each client accepts these configuration options:

```typescript
interface ClientConfig {
  baseUrl: string;      // Service base URL (e.g., 'http://localhost:8013')
  timeout?: number;     // Request timeout in ms (default: 30000)
  retries?: number;     // Number of retry attempts (default: 3)
}
```

Default ports for each service:

| Service | Port | Client |
|---------|------|--------|
| Vector Store | 8001 | `VectorStoreClient` |
| Embedding | 8002 | `EmbeddingClient` |
| Working Memory | 8003 | `WorkingMemoryClient` |
| Episodic Memory | 8004 | `EpisodicMemoryClient` |
| Semantic Memory | 8005 | `SemanticMemoryClient` |
| Caching | 8006 | `CachingClient` |
| Memory Manager | 8007 | `MemoryManagerClient` |
| Consolidation | 8008 | `ConsolidationClient` |
| Distillation | 8009 | `DistillationClient` |
| Meta Planner | 8010 | `MetaPlannerClient` |
| Executor | 8011 | `ExecutorClient` |
| Monitoring | 8012 | `MonitoringClient` |
| Auth | 8013 | `AuthClient` |
| LLM Config | 8014 | `LLMConfigClient` |
| Training | 8015 | `TrainingClient` |
| Knowledge Base | 8016 | `KnowledgeBaseClient` |
| Agent Management | 8017 | `AgentManagementClient` |

## Development

```bash
# Type check
pnpm type-check

# Build
pnpm build

# Watch mode
pnpm dev
```

## License

MIT
