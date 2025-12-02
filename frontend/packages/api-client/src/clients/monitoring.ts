/**
 * Monitoring & Infrastructure Clients
 * - Monitoring Aggregator Service (Port 8012)
 * - Vector Store Service (Port 8001)
 * - Embedding Service (Port 8002)
 */

import { BaseClient, type ClientConfig } from '../lib/base-client';
import type {
  HealthResponse,
  ServiceMetrics,
  LogEntry,
  ActionableEvent,
  QueryMetricsRequest,
  QueryLogsRequest,
  SystemHealth,
  Collection,
  CreateCollectionRequest,
  InsertVectorsRequest,
  SearchVectorsRequest,
  VectorSearchResult,
  EmbeddingRequest,
  EmbeddingResponse,
  BatchEmbeddingRequest,
  BatchEmbeddingResponse,
  EmbeddingModel,
} from '@omrag/types';

// ============================================================================
// Monitoring Aggregator Client (Port 8012)
// ============================================================================

export class MonitoringClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8012',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async getSystemHealth(): Promise<SystemHealth> {
    return this.get<SystemHealth>('api/v1/monitoring/health');
  }

  async queryMetrics(request: QueryMetricsRequest): Promise<ServiceMetrics[]> {
    return this.post<ServiceMetrics[]>('api/v1/monitoring/metrics', request);
  }

  async queryLogs(request: QueryLogsRequest): Promise<LogEntry[]> {
    return this.post<LogEntry[]>('api/v1/monitoring/logs', request);
  }

  async getActionableEvents(params?: {
    severity?: string;
    service?: string;
    limit?: number;
  }): Promise<ActionableEvent[]> {
    const url = this.buildUrl('api/v1/monitoring/events', params);
    return this.get<ActionableEvent[]>(url);
  }

  async getServiceMetrics(serviceName: string): Promise<ServiceMetrics> {
    return this.get<ServiceMetrics>(`api/v1/monitoring/services/${serviceName}/metrics`);
  }
}

// ============================================================================
// Vector Store Client (Port 8001)
// ============================================================================

export class VectorStoreClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8001',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async listCollections(): Promise<Collection[]> {
    return this.get<Collection[]>('api/v1/collections');
  }

  async createCollection(request: CreateCollectionRequest): Promise<Collection> {
    return this.post<Collection>('api/v1/collections', request);
  }

  async getCollection(collectionName: string): Promise<Collection> {
    return this.get<Collection>(`api/v1/collections/${collectionName}`);
  }

  async deleteCollection(collectionName: string): Promise<{ message: string }> {
    return this.delete<{ message: string }>(`api/v1/collections/${collectionName}`);
  }

  async insertVectors(
    collectionName: string,
    request: InsertVectorsRequest
  ): Promise<{ message: string; count: number }> {
    return this.post<{ message: string; count: number }>(
      `api/v1/collections/${collectionName}/vectors`,
      request
    );
  }

  async searchVectors(
    collectionName: string,
    request: SearchVectorsRequest
  ): Promise<VectorSearchResult[]> {
    return this.post<VectorSearchResult[]>(
      `api/v1/collections/${collectionName}/search`,
      request
    );
  }

  async deleteVectors(
    collectionName: string,
    vectorIds: string[]
  ): Promise<{ message: string; count: number }> {
    return this.delete<{ message: string; count: number }>(
      `api/v1/collections/${collectionName}/vectors`,
      { json: { ids: vectorIds } }
    );
  }
}

// ============================================================================
// Embedding Client (Port 8002)
// ============================================================================

export class EmbeddingClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8002',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async embed(request: EmbeddingRequest): Promise<EmbeddingResponse> {
    return this.post<EmbeddingResponse>('api/v1/embed', request);
  }

  async batchEmbed(request: BatchEmbeddingRequest): Promise<BatchEmbeddingResponse> {
    return this.post<BatchEmbeddingResponse>('api/v1/embed/batch', request);
  }

  async listModels(): Promise<EmbeddingModel[]> {
    return this.get<EmbeddingModel[]>('api/v1/embed/models');
  }
}
