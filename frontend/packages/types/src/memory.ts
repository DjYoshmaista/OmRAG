/**
 * Memory Services Types
 * - Working Memory (Port 8003)
 * - Episodic Memory (Port 8004)
 * - Semantic Memory (Port 8005)
 * - Caching Service (Port 8006)
 * - Memory Manager (Port 8007)
 * - Consolidation Service (Port 8008)
 */

import { Timestamps, Metadata } from './common';

// ============================================================================
// Working Memory Types (Port 8003)
// ============================================================================

export interface WorkingMemoryItem extends Timestamps {
  key: string;
  value: string;
  ttl?: number;
}

export interface SetWorkingMemoryRequest {
  key: string;
  value: string;
  ttl?: number;
}

// ============================================================================
// Episodic Memory Types (Port 8004)
// ============================================================================

export interface Episode extends Timestamps {
  episode_id: string;
  user_id: string;
  problem: string;
  plan: string;
  trajectory: ExecutionStep[];
  outcome: string;
  success: boolean;
  embedding?: number[];
  metadata?: Metadata;
}

export interface ExecutionStep {
  step_id: string;
  tool: string;
  input: Record<string, unknown>;
  output: string;
  success: boolean;
  timestamp: string;
}

export interface CreateEpisodeRequest {
  user_id: string;
  problem: string;
  plan: string;
  trajectory: ExecutionStep[];
  outcome: string;
  success: boolean;
  metadata?: Metadata;
}

export interface SearchEpisodesRequest {
  query_embedding: number[];
  top_k?: number;
  min_similarity?: number;
  filters?: EpisodeFilters;
}

export interface EpisodeFilters {
  user_id?: string;
  success?: boolean;
  created_after?: string;
  created_before?: string;
}

export interface SearchResult {
  episode: Episode;
  similarity: number;
}

// ============================================================================
// Semantic Memory Types (Port 8005)
// ============================================================================

export interface Principle extends Timestamps {
  principle_id: string;
  user_id: string;
  description: string;
  category: string;
  source_episodes: string[];
  confidence: number;
  embedding?: number[];
  metadata?: Metadata;
}

export interface CreatePrincipleRequest {
  user_id: string;
  description: string;
  category: string;
  source_episodes?: string[];
  confidence?: number;
  metadata?: Metadata;
}

export interface SearchPrinciplesRequest {
  query_embedding: number[];
  top_k?: number;
  min_similarity?: number;
  category?: string;
  user_id?: string;
}

// ============================================================================
// Caching Service Types (Port 8006)
// ============================================================================

export interface CacheEntry {
  key: string;
  value: string;
  ttl?: number;
  tier: 'L1' | 'L2';
}

export interface SetCacheRequest {
  key: string;
  value: string;
  ttl?: number;
}

export interface CacheStats {
  l1_size: number;
  l2_size: number;
  hit_rate: number;
  evictions: number;
  hot_keys: string[];
}

export interface BatchCacheRequest {
  keys: string[];
}

export interface BatchCacheResponse {
  entries: Record<string, string | null>;
}

// ============================================================================
// Memory Manager Types (Port 8007)
// ============================================================================

export interface MemoryState {
  working_memory_size: number;
  episodic_memory_count: number;
  semantic_memory_count: number;
  cache_hit_rate: number;
  last_consolidation: string;
}

export interface UpdateMemoryStateRequest {
  state: Partial<MemoryState>;
}

export interface PredictActionRequest {
  state: MemoryState;
}

export interface PredictActionResponse {
  action: MemoryAction;
  confidence: number;
  reasoning?: string;
}

export type MemoryAction =
  | 'consolidate'
  | 'evict_working'
  | 'cache_hot_episodes'
  | 'no_action';

// ============================================================================
// Consolidation Service Types (Port 8008)
// ============================================================================

export interface ConsolidationRequest {
  user_id: string;
  min_episodes?: number;
  force?: boolean;
}

export interface ConsolidationResponse {
  task_id: string;
  status: ConsolidationStatus;
  started_at: string;
}

export type ConsolidationStatus = 'pending' | 'running' | 'completed' | 'failed';

export interface ConsolidationStatusResponse {
  task_id: string;
  status: ConsolidationStatus;
  progress?: number;
  episodes_processed?: number;
  principles_created?: number;
  error?: string;
  started_at: string;
  completed_at?: string;
}
