/**
 * Planning & Execution Types
 * - Meta Planner Service (Port 8010)
 * - Executor Service (Port 8011)
 * - Distillation Service (Port 8009)
 */

import { Timestamps, Metadata } from './common';

// ============================================================================
// Meta Planner Types (Port 8010)
// ============================================================================

export interface Plan extends Timestamps {
  plan_id: string;
  user_id: string;
  problem: string;
  goal: string;
  subtasks: Subtask[];
  estimated_duration?: number;
  metadata?: Metadata;
}

export interface Subtask {
  subtask_id: string;
  description: string;
  tool: string;
  parameters: Record<string, unknown>;
  dependencies: string[];
  estimated_duration?: number;
  status?: SubtaskStatus;
}

export type SubtaskStatus = 'pending' | 'running' | 'completed' | 'failed' | 'skipped';

export interface CreatePlanRequest {
  problem: string;
  user_id: string;
  context?: string;
  constraints?: string[];
  max_subtasks?: number;
  retrieve_similar?: boolean;
}

export interface ValidatePlanRequest {
  plan: Plan;
}

export interface ValidatePlanResponse {
  valid: boolean;
  errors?: string[];
  warnings?: string[];
}

export interface RefinePlanRequest {
  plan: Plan;
  feedback: string;
  preserve_completed?: boolean;
}

// ============================================================================
// Executor Types (Port 8011)
// ============================================================================

export interface ExecutionRequest {
  plan_id: string;
  user_id: string;
  plan?: Plan;
  retry_failed?: boolean;
}

export interface ExecutionResponse {
  execution_id: string;
  plan_id: string;
  status: ExecutionStatus;
  started_at: string;
}

export type ExecutionStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';

export interface ExecutionResult extends Timestamps {
  execution_id: string;
  plan_id: string;
  user_id: string;
  status: ExecutionStatus;
  subtask_results: SubtaskResult[];
  final_output?: string;
  error?: string;
  started_at: string;
  completed_at?: string;
}

export interface SubtaskResult {
  subtask_id: string;
  status: SubtaskStatus;
  tool: string;
  input: Record<string, unknown>;
  output?: string;
  error?: string;
  duration_ms?: number;
  started_at: string;
  completed_at?: string;
}

export interface Tool {
  name: string;
  description: string;
  parameters: ToolParameter[];
  returns: string;
}

export interface ToolParameter {
  name: string;
  type: string;
  description: string;
  required: boolean;
  default?: unknown;
}

export interface ExecuteToolRequest {
  tool: string;
  parameters: Record<string, unknown>;
  user_id?: string;
}

export interface ExecuteToolResponse {
  success: boolean;
  output?: string;
  error?: string;
  duration_ms: number;
}

// ============================================================================
// Distillation Types (Port 8009)
// ============================================================================

export interface DistillationRequest {
  query: string;
  documents: Document[];
  top_k?: number;
  method?: RankingMethod;
}

export type RankingMethod = 'bm25' | 'semantic' | 'hybrid';

export interface Document {
  doc_id: string;
  content: string;
  metadata?: Metadata;
  embedding?: number[];
}

export interface RankedDocument {
  document: Document;
  score: number;
  rank: number;
  relevance_explanation?: string;
}

export interface DistillationResponse {
  ranked_documents: RankedDocument[];
  query: string;
  method: RankingMethod;
  total_documents: number;
}
