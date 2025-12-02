/**
 * Memory Services Clients
 * - Working Memory (Port 8003)
 * - Episodic Memory (Port 8004)
 * - Semantic Memory (Port 8005)
 * - Caching Service (Port 8006)
 * - Memory Manager (Port 8007)
 * - Consolidation Service (Port 8008)
 */

import { BaseClient, type ClientConfig } from '../lib/base-client';
import type {
  HealthResponse,
  WorkingMemoryItem,
  SetWorkingMemoryRequest,
  Episode,
  CreateEpisodeRequest,
  SearchEpisodesRequest,
  SearchResult,
  Principle,
  CreatePrincipleRequest,
  SearchPrinciplesRequest,
  CacheEntry,
  SetCacheRequest,
  CacheStats,
  BatchCacheRequest,
  BatchCacheResponse,
  MemoryState,
  UpdateMemoryStateRequest,
  PredictActionRequest,
  PredictActionResponse,
  ConsolidationRequest,
  ConsolidationResponse,
  ConsolidationStatusResponse,
} from '@omrag/types';

// ============================================================================
// Working Memory Client (Port 8003)
// ============================================================================

export class WorkingMemoryClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8003',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async set(request: SetWorkingMemoryRequest): Promise<{ message: string }> {
    return this.post<{ message: string }>('api/v1/working-memory', request);
  }

  async getItem(key: string): Promise<WorkingMemoryItem> {
    return super.get<WorkingMemoryItem>(`api/v1/working-memory/${key}`);
  }

  async deleteItem(key: string): Promise<{ message: string }> {
    return super.delete<{ message: string }>(`api/v1/working-memory/${key}`);
  }

  async list(params?: { offset?: number; limit?: number }): Promise<WorkingMemoryItem[]> {
    const url = this.buildUrl('api/v1/working-memory', params);
    return super.get<WorkingMemoryItem[]>(url);
  }
}

// ============================================================================
// Episodic Memory Client (Port 8004)
// ============================================================================

export class EpisodicMemoryClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8004',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async createEpisode(request: CreateEpisodeRequest): Promise<Episode> {
    return this.post<Episode>('api/v1/episodes', request);
  }

  async getEpisode(episodeId: string): Promise<Episode> {
    return this.get<Episode>(`api/v1/episodes/${episodeId}`);
  }

  async searchEpisodes(request: SearchEpisodesRequest): Promise<SearchResult[]> {
    return this.post<SearchResult[]>('api/v1/episodes/search', request);
  }

  async listEpisodes(params?: {
    userId?: string;
    offset?: number;
    limit?: number;
  }): Promise<Episode[]> {
    const url = this.buildUrl('api/v1/episodes', params);
    return this.get<Episode[]>(url);
  }

  async deleteEpisode(episodeId: string): Promise<{ message: string }> {
    return this.delete<{ message: string }>(`api/v1/episodes/${episodeId}`);
  }
}

// ============================================================================
// Semantic Memory Client (Port 8005)
// ============================================================================

export class SemanticMemoryClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8005',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async createPrinciple(request: CreatePrincipleRequest): Promise<Principle> {
    return this.post<Principle>('api/v1/principles', request);
  }

  async getPrinciple(principleId: string): Promise<Principle> {
    return this.get<Principle>(`api/v1/principles/${principleId}`);
  }

  async searchPrinciples(request: SearchPrinciplesRequest): Promise<SearchResult[]> {
    return this.post<SearchResult[]>('api/v1/principles/search', request);
  }

  async listPrinciples(params?: {
    userId?: string;
    category?: string;
    offset?: number;
    limit?: number;
  }): Promise<Principle[]> {
    const url = this.buildUrl('api/v1/principles', params);
    return this.get<Principle[]>(url);
  }

  async deletePrinciple(principleId: string): Promise<{ message: string }> {
    return this.delete<{ message: string }>(`api/v1/principles/${principleId}`);
  }
}

// ============================================================================
// Caching Service Client (Port 8006)
// ============================================================================

export class CachingClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8006',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async set(request: SetCacheRequest): Promise<{ message: string }> {
    return this.post<{ message: string }>('api/v1/cache', request);
  }

  async getEntry(key: string): Promise<CacheEntry> {
    return super.get<CacheEntry>(`api/v1/cache/${key}`);
  }

  async deleteItem(key: string): Promise<{ message: string }> {
    return super.delete<{ message: string }>(`api/v1/cache/${key}`);
  }

  async batchGet(request: BatchCacheRequest): Promise<BatchCacheResponse> {
    return this.post<BatchCacheResponse>('api/v1/cache/batch', request);
  }

  async stats(): Promise<CacheStats> {
    return super.get<CacheStats>('api/v1/cache/stats');
  }

  async clear(): Promise<{ message: string }> {
    return this.post<{ message: string }>('api/v1/cache/clear');
  }
}

// ============================================================================
// Memory Manager Client (Port 8007)
// ============================================================================

export class MemoryManagerClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8007',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async getState(): Promise<MemoryState> {
    return this.get<MemoryState>('api/v1/memory/state');
  }

  async updateState(request: UpdateMemoryStateRequest): Promise<MemoryState> {
    return this.post<MemoryState>('api/v1/memory/state', request);
  }

  async predictAction(request: PredictActionRequest): Promise<PredictActionResponse> {
    return this.post<PredictActionResponse>('api/v1/memory/predict-action', request);
  }
}

// ============================================================================
// Consolidation Service Client (Port 8008)
// ============================================================================

export class ConsolidationClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8008',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async triggerConsolidation(request: ConsolidationRequest): Promise<ConsolidationResponse> {
    return this.post<ConsolidationResponse>('api/v1/consolidation/trigger', request);
  }

  async getStatus(taskId: string): Promise<ConsolidationStatusResponse> {
    return this.get<ConsolidationStatusResponse>(`api/v1/consolidation/status/${taskId}`);
  }
}
