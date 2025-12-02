/**
 * @omrag/api-client
 *
 * HTTP clients for all OmRAG backend services.
 * Built on ky (modern fetch wrapper) with automatic retry logic,
 * error handling, and JWT authentication.
 */

// Re-export all types from @omrag/types for convenience
export type * from '@omrag/types';

// Base client and errors
export { BaseClient, type ClientConfig } from './lib/base-client';
export { ApiError, AuthError, NotFoundError, ValidationError } from './lib/base-client';

// Auth Service (Port 8013)
export { AuthClient } from './clients/auth';

// Memory Services (Ports 8003-8008)
export {
  WorkingMemoryClient,
  EpisodicMemoryClient,
  SemanticMemoryClient,
  CachingClient,
  MemoryManagerClient,
  ConsolidationClient,
} from './clients/memory';

// Planning & Execution Services (Ports 8009-8011)
export {
  MetaPlannerClient,
  ExecutorClient,
  DistillationClient,
} from './clients/planning';

// AI Configuration Services (Ports 8014-8017)
export {
  LLMConfigClient,
  TrainingClient,
  KnowledgeBaseClient,
  AgentManagementClient,
} from './clients/ai';

// Monitoring & Infrastructure Services (Ports 8001, 8002, 8012)
export {
  MonitoringClient,
  VectorStoreClient,
  EmbeddingClient,
} from './clients/monitoring';

/**
 * Factory function to create all clients with shared configuration
 *
 * @example
 * ```typescript
 * import { createClients } from '@omrag/api-client';
 *
 * const clients = createClients({
 *   baseUrl: 'http://localhost',
 *   timeout: 30000,
 * });
 *
 * // Use individual clients
 * const user = await clients.auth.login({ username: 'admin', password: 'pass' });
 * const plans = await clients.metaPlanner.listPlans({ userId: user.user_id });
 * ```
 */
export function createClients(baseConfig?: {
  baseUrl?: string;
  timeout?: number;
  retries?: number;
}) {
  return {
    // Auth
    auth: new AuthClient(baseConfig),

    // Memory
    workingMemory: new WorkingMemoryClient(baseConfig),
    episodicMemory: new EpisodicMemoryClient(baseConfig),
    semanticMemory: new SemanticMemoryClient(baseConfig),
    caching: new CachingClient(baseConfig),
    memoryManager: new MemoryManagerClient(baseConfig),
    consolidation: new ConsolidationClient(baseConfig),

    // Planning & Execution
    metaPlanner: new MetaPlannerClient(baseConfig),
    executor: new ExecutorClient(baseConfig),
    distillation: new DistillationClient(baseConfig),

    // AI Configuration
    llmConfig: new LLMConfigClient(baseConfig),
    training: new TrainingClient(baseConfig),
    knowledgeBase: new KnowledgeBaseClient(baseConfig),
    agentManagement: new AgentManagementClient(baseConfig),

    // Monitoring & Infrastructure
    monitoring: new MonitoringClient(baseConfig),
    vectorStore: new VectorStoreClient(baseConfig),
    embedding: new EmbeddingClient(baseConfig),
  };
}

// Import statements for the factory function
import { AuthClient } from './clients/auth';
import {
  WorkingMemoryClient,
  EpisodicMemoryClient,
  SemanticMemoryClient,
  CachingClient,
  MemoryManagerClient,
  ConsolidationClient,
} from './clients/memory';
import {
  MetaPlannerClient,
  ExecutorClient,
  DistillationClient,
} from './clients/planning';
import {
  LLMConfigClient,
  TrainingClient,
  KnowledgeBaseClient,
  AgentManagementClient,
} from './clients/ai';
import {
  MonitoringClient,
  VectorStoreClient,
  EmbeddingClient,
} from './clients/monitoring';
