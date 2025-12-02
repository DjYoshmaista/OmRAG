/**
 * @omrag/types
 *
 * TypeScript type definitions for all O-RAG backend services
 *
 * Services covered (17 total):
 * - Port 8001: Vector Store
 * - Port 8002: Embedding
 * - Port 8003: Working Memory
 * - Port 8004: Episodic Memory
 * - Port 8005: Semantic Memory
 * - Port 8006: Caching
 * - Port 8007: Memory Manager
 * - Port 8008: Consolidation
 * - Port 8009: Distillation
 * - Port 8010: Meta Planner
 * - Port 8011: Executor
 * - Port 8012: Monitoring Aggregator
 * - Port 8013: Auth
 * - Port 8014: LLM Config
 * - Port 8015: Training
 * - Port 8016: Knowledge Base
 * - Port 8017: Agent Management
 */

// Common types
export type {
  HealthResponse,
  ErrorResponse,
  PaginationParams,
  PaginatedResponse,
  Timestamps,
  Metadata,
  ServiceStatus,
  BaseFilters,
} from './common';

// Auth types (Port 8013)
export type {
  UserRole,
  User,
  RegisterRequest,
  LoginRequest,
  TokenResponse,
  RefreshTokenRequest,
  ServiceTokenRequest,
  ValidateTokenRequest,
  ValidateTokenResponse,
  ChangePasswordRequest,
  UpdateUserRequest,
} from './auth';

// Memory types (Ports 8003-8008)
export type {
  // Working Memory
  WorkingMemoryItem,
  SetWorkingMemoryRequest,
  // Episodic Memory
  Episode,
  ExecutionStep,
  CreateEpisodeRequest,
  SearchEpisodesRequest,
  EpisodeFilters,
  SearchResult,
  // Semantic Memory
  Principle,
  CreatePrincipleRequest,
  SearchPrinciplesRequest,
  // Caching
  CacheEntry,
  SetCacheRequest,
  CacheStats,
  BatchCacheRequest,
  BatchCacheResponse,
  // Memory Manager
  MemoryState,
  UpdateMemoryStateRequest,
  PredictActionRequest,
  PredictActionResponse,
  MemoryAction,
  // Consolidation
  ConsolidationRequest,
  ConsolidationResponse,
  ConsolidationStatus,
  ConsolidationStatusResponse,
} from './memory';

// Planning & Execution types (Ports 8009-8011)
export type {
  // Meta Planner
  Plan,
  Subtask,
  SubtaskStatus,
  CreatePlanRequest,
  ValidatePlanRequest,
  ValidatePlanResponse,
  RefinePlanRequest,
  // Executor
  ExecutionRequest,
  ExecutionResponse,
  ExecutionStatus,
  ExecutionResult,
  SubtaskResult,
  Tool,
  ToolParameter,
  ExecuteToolRequest,
  ExecuteToolResponse,
  // Distillation
  DistillationRequest,
  RankingMethod,
  Document,
  RankedDocument,
  DistillationResponse,
} from './planning';

// AI Configuration types (Ports 8014-8017)
export type {
  // LLM Config
  LLMProvider,
  LLMModel,
  LLMConfig,
  SaveLLMConfigRequest,
  TestLLMConfigRequest,
  TestLLMConfigResponse,
  // Training
  TrainingDataset,
  DatasetFormat,
  RegisterDatasetRequest,
  TrainingJob,
  TrainingJobStatus,
  Hyperparameters,
  TrainingMetrics,
  CreateTrainingJobRequest,
  // Knowledge Base
  KBDocument,
  DocumentStatus,
  CreateDocumentRequest,
  UpdateDocumentRequest,
  SearchDocumentsRequest,
  DocumentFilters,
  DocumentSearchResult,
  BulkUploadRequest,
  BulkUploadResponse,
  ChunkingStrategy,
  ChunkingConfig,
  // Agent Management
  Agent,
  AgentType,
  AgentStatus,
  AgentPriority,
  AgentConfig,
  CreateAgentRequest,
  UpdateAgentRequest,
  ExecuteAgentRequest,
  AgentExecutionResult,
  AgentListFilters,
  AgentStatistics,
} from './ai';

// Monitoring & Infrastructure types (Ports 8001, 8002, 8012)
export type {
  // Monitoring
  ServiceMetrics,
  ServiceTier,
  MetricSnapshot,
  LogEntry,
  LogLevel,
  ActionableEvent,
  EventType,
  EventSeverity,
  QueryMetricsRequest,
  QueryLogsRequest,
  SystemHealth,
  ServiceHealthStatus,
  // Vector Store
  Collection,
  MetricType,
  CreateCollectionRequest,
  Vector,
  InsertVectorsRequest,
  SearchVectorsRequest,
  VectorSearchResult,
  // Embedding
  EmbeddingRequest,
  EmbeddingResponse,
  BatchEmbeddingRequest,
  BatchEmbeddingResponse,
  EmbeddingModel,
} from './monitoring';
