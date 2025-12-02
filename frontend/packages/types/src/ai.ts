/**
 * AI Configuration & Management Types
 * - LLM Config Service (Port 8014)
 * - Training Service (Port 8015)
 * - Knowledge Base Service (Port 8016)
 * - Agent Management Service (Port 8017)
 */

import { Timestamps, Metadata, PaginationParams } from './common';

// ============================================================================
// LLM Config Types (Port 8014)
// ============================================================================

export interface LLMProvider {
  provider_id: string;
  name: string;
  description: string;
  supported_models: string[];
  requires_api_key: boolean;
  base_url?: string;
}

export interface LLMModel {
  model_id: string;
  provider_id: string;
  name: string;
  description: string;
  context_window: number;
  max_tokens: number;
  supports_streaming: boolean;
  cost_per_1k_tokens?: number;
}

export interface LLMConfig extends Timestamps {
  config_id: string;
  user_id: string;
  provider_id: string;
  model_id: string;
  temperature?: number;
  max_tokens?: number;
  top_p?: number;
  frequency_penalty?: number;
  presence_penalty?: number;
  stop_sequences?: string[];
}

export interface SaveLLMConfigRequest {
  user_id: string;
  provider_id: string;
  model_id: string;
  temperature?: number;
  max_tokens?: number;
  top_p?: number;
  frequency_penalty?: number;
  presence_penalty?: number;
  stop_sequences?: string[];
}

export interface TestLLMConfigRequest {
  config: LLMConfig;
  prompt: string;
}

export interface TestLLMConfigResponse {
  success: boolean;
  output?: string;
  error?: string;
  latency_ms: number;
  tokens_used?: number;
}

// ============================================================================
// Training Service Types (Port 8015)
// ============================================================================

export interface TrainingDataset extends Timestamps {
  dataset_id: string;
  name: string;
  description: string;
  size_bytes: number;
  num_examples: number;
  format: DatasetFormat;
  s3_path: string;
  metadata?: Metadata;
}

export type DatasetFormat = 'jsonl' | 'csv' | 'parquet';

export interface RegisterDatasetRequest {
  name: string;
  description: string;
  format: DatasetFormat;
  s3_path: string;
  metadata?: Metadata;
}

export interface TrainingJob extends Timestamps {
  job_id: string;
  name: string;
  dataset_id: string;
  model_type: string;
  status: TrainingJobStatus;
  hyperparameters: Hyperparameters;
  progress?: number;
  current_epoch?: number;
  total_epochs?: number;
  metrics?: TrainingMetrics;
  error?: string;
  started_at?: string;
  completed_at?: string;
}

export type TrainingJobStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';

export interface Hyperparameters {
  learning_rate: number;
  batch_size: number;
  epochs: number;
  optimizer?: string;
  weight_decay?: number;
  warmup_steps?: number;
  [key: string]: unknown;
}

export interface TrainingMetrics {
  loss: number;
  accuracy?: number;
  precision?: number;
  recall?: number;
  f1_score?: number;
  perplexity?: number;
  [key: string]: number | undefined;
}

export interface CreateTrainingJobRequest {
  name: string;
  dataset_id: string;
  model_type: string;
  hyperparameters: Hyperparameters;
}

// ============================================================================
// Knowledge Base Types (Port 8016)
// ============================================================================

export interface KBDocument extends Timestamps {
  doc_id: string;
  title: string;
  content: string;
  source: string;
  author?: string;
  status: DocumentStatus;
  size_bytes: number;
  num_chunks: number;
  metadata?: Metadata;
}

export type DocumentStatus = 'pending' | 'processing' | 'indexed' | 'failed';

export interface CreateDocumentRequest {
  title: string;
  content: string;
  source: string;
  author?: string;
  metadata?: Metadata;
}

export interface UpdateDocumentRequest {
  title?: string;
  content?: string;
  metadata?: Metadata;
}

export interface SearchDocumentsRequest {
  query: string;
  top_k?: number;
  min_similarity?: number;
  filters?: DocumentFilters;
}

export interface DocumentFilters {
  source?: string;
  author?: string;
  status?: DocumentStatus;
  created_after?: string;
  created_before?: string;
}

export interface DocumentSearchResult {
  document: KBDocument;
  relevance_score: number;
  matched_chunks?: string[];
}

export interface BulkUploadRequest {
  documents: CreateDocumentRequest[];
}

export interface BulkUploadResponse {
  success_count: number;
  failed_count: number;
  document_ids: string[];
  errors?: string[];
}

export type ChunkingStrategy = 'fixed' | 'sentence' | 'paragraph' | 'semantic';

export interface ChunkingConfig {
  strategy: ChunkingStrategy;
  chunk_size?: number;
  chunk_overlap?: number;
}

// ============================================================================
// Agent Management Types (Port 8017)
// ============================================================================

export interface Agent extends Timestamps {
  agent_id: string;
  name: string;
  description: string;
  type: AgentType;
  status: AgentStatus;
  config: AgentConfig;
  capabilities: string[];
  priority: AgentPriority;
  metadata?: Metadata;
  last_active?: string;
}

export type AgentType = 'planner' | 'executor' | 'researcher' | 'analyst' | 'custom';
export type AgentStatus = 'active' | 'idle' | 'busy' | 'paused' | 'error';
export type AgentPriority = 'low' | 'medium' | 'high' | 'critical';

export interface AgentConfig {
  llm_config_id?: string;
  max_concurrent_tasks?: number;
  timeout_seconds?: number;
  retry_attempts?: number;
  tools?: string[];
  [key: string]: unknown;
}

export interface CreateAgentRequest {
  name: string;
  description: string;
  type: AgentType;
  config: AgentConfig;
  capabilities?: string[];
  priority?: AgentPriority;
  metadata?: Metadata;
}

export interface UpdateAgentRequest {
  name?: string;
  description?: string;
  status?: AgentStatus;
  config?: Partial<AgentConfig>;
  priority?: AgentPriority;
  metadata?: Metadata;
}

export interface ExecuteAgentRequest {
  task: string;
  context?: Record<string, unknown>;
  timeout_override?: number;
}

export interface AgentExecutionResult {
  execution_id: string;
  agent_id: string;
  task: string;
  status: 'success' | 'failed' | 'timeout';
  result?: Record<string, unknown>;
  error?: string;
  duration_ms: number;
  started_at: string;
  completed_at: string;
}

export interface AgentListFilters extends PaginationParams {
  type?: AgentType;
  status?: AgentStatus;
  priority?: AgentPriority;
  created_after?: string;
}

export interface AgentStatistics {
  total_agents: number;
  active_agents: number;
  total_executions: number;
  success_rate: number;
  avg_execution_time_ms: number;
  by_type: Record<AgentType, number>;
  by_status: Record<AgentStatus, number>;
}
