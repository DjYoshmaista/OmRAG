/**
 * AI Configuration & Management Clients
 * - LLM Config Service (Port 8014)
 * - Training Service (Port 8015)
 * - Knowledge Base Service (Port 8016)
 * - Agent Management Service (Port 8017)
 */

import { BaseClient, type ClientConfig } from '../lib/base-client';
import type {
  HealthResponse,
  LLMProvider,
  LLMModel,
  LLMConfig,
  SaveLLMConfigRequest,
  TestLLMConfigRequest,
  TestLLMConfigResponse,
  TrainingDataset,
  RegisterDatasetRequest,
  TrainingJob,
  CreateTrainingJobRequest,
  KBDocument,
  CreateDocumentRequest,
  UpdateDocumentRequest,
  SearchDocumentsRequest,
  DocumentSearchResult,
  BulkUploadRequest,
  BulkUploadResponse,
  Agent,
  CreateAgentRequest,
  UpdateAgentRequest,
  ExecuteAgentRequest,
  AgentExecutionResult,
  AgentListFilters,
  AgentStatistics,
} from '@omrag/types';

// ============================================================================
// LLM Config Client (Port 8014)
// ============================================================================

export class LLMConfigClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8014',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async listProviders(): Promise<LLMProvider[]> {
    return this.get<LLMProvider[]>('api/v1/llm/providers');
  }

  async getProviderModels(providerId: string): Promise<LLMModel[]> {
    return this.get<LLMModel[]>(`api/v1/llm/providers/${providerId}/models`);
  }

  async getConfig(userId: string): Promise<LLMConfig> {
    const url = this.buildUrl('api/v1/llm/config', { user_id: userId });
    return this.get<LLMConfig>(url);
  }

  async saveConfig(request: SaveLLMConfigRequest): Promise<LLMConfig> {
    return this.post<LLMConfig>('api/v1/llm/config', request);
  }

  async testConfig(request: TestLLMConfigRequest): Promise<TestLLMConfigResponse> {
    return this.post<TestLLMConfigResponse>('api/v1/llm/test', request);
  }
}

// ============================================================================
// Training Service Client (Port 8015)
// ============================================================================

export class TrainingClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8015',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async registerDataset(request: RegisterDatasetRequest): Promise<TrainingDataset> {
    return this.post<TrainingDataset>('api/v1/datasets', request);
  }

  async getDataset(datasetId: string): Promise<TrainingDataset> {
    return this.get<TrainingDataset>(`api/v1/datasets/${datasetId}`);
  }

  async listDatasets(params?: { offset?: number; limit?: number }): Promise<TrainingDataset[]> {
    const url = this.buildUrl('api/v1/datasets', params);
    return this.get<TrainingDataset[]>(url);
  }

  async deleteDataset(datasetId: string): Promise<{ message: string }> {
    return this.delete<{ message: string }>(`api/v1/datasets/${datasetId}`);
  }

  async createTrainingJob(request: CreateTrainingJobRequest): Promise<TrainingJob> {
    return this.post<TrainingJob>('api/v1/training/jobs', request);
  }

  async getTrainingJob(jobId: string): Promise<TrainingJob> {
    return this.get<TrainingJob>(`api/v1/training/jobs/${jobId}`);
  }

  async listTrainingJobs(params?: {
    status?: string;
    offset?: number;
    limit?: number;
  }): Promise<TrainingJob[]> {
    const url = this.buildUrl('api/v1/training/jobs', params);
    return this.get<TrainingJob[]>(url);
  }

  async cancelTrainingJob(jobId: string): Promise<{ message: string }> {
    return this.post<{ message: string }>(`api/v1/training/jobs/${jobId}/cancel`);
  }
}

// ============================================================================
// Knowledge Base Client (Port 8016)
// ============================================================================

export class KnowledgeBaseClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8016',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async createDocument(request: CreateDocumentRequest): Promise<KBDocument> {
    return this.post<KBDocument>('api/v1/documents', request);
  }

  async getDocument(docId: string): Promise<KBDocument> {
    return this.get<KBDocument>(`api/v1/documents/${docId}`);
  }

  async updateDocument(docId: string, request: UpdateDocumentRequest): Promise<KBDocument> {
    return this.put<KBDocument>(`api/v1/documents/${docId}`, request);
  }

  async deleteDocument(docId: string): Promise<{ message: string }> {
    return this.delete<{ message: string }>(`api/v1/documents/${docId}`);
  }

  async searchDocuments(request: SearchDocumentsRequest): Promise<DocumentSearchResult[]> {
    return this.post<DocumentSearchResult[]>('api/v1/documents/search', request);
  }

  async listDocuments(params?: {
    source?: string;
    status?: string;
    offset?: number;
    limit?: number;
  }): Promise<KBDocument[]> {
    const url = this.buildUrl('api/v1/documents', params);
    return this.get<KBDocument[]>(url);
  }

  async bulkUpload(request: BulkUploadRequest): Promise<BulkUploadResponse> {
    return this.post<BulkUploadResponse>('api/v1/documents/bulk', request);
  }
}

// ============================================================================
// Agent Management Client (Port 8017)
// ============================================================================

export class AgentManagementClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8017',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  async createAgent(request: CreateAgentRequest): Promise<Agent> {
    return this.post<Agent>('api/v1/agents', request);
  }

  async getAgent(agentId: string): Promise<Agent> {
    return this.get<Agent>(`api/v1/agents/${agentId}`);
  }

  async updateAgent(agentId: string, request: UpdateAgentRequest): Promise<Agent> {
    return this.put<Agent>(`api/v1/agents/${agentId}`, request);
  }

  async deleteAgent(agentId: string): Promise<{ message: string }> {
    return this.delete<{ message: string }>(`api/v1/agents/${agentId}`);
  }

  async listAgents(filters?: AgentListFilters): Promise<Agent[]> {
    const url = this.buildUrl('api/v1/agents', filters as Record<string, unknown>);
    return this.get<Agent[]>(url);
  }

  async executeAgent(
    agentId: string,
    request: ExecuteAgentRequest
  ): Promise<AgentExecutionResult> {
    return this.post<AgentExecutionResult>(`api/v1/agents/${agentId}/execute`, request);
  }

  async getStatistics(): Promise<AgentStatistics> {
    return this.get<AgentStatistics>('api/v1/agents/statistics');
  }

  async pauseAgent(agentId: string): Promise<Agent> {
    return this.post<Agent>(`api/v1/agents/${agentId}/pause`);
  }

  async resumeAgent(agentId: string): Promise<Agent> {
    return this.post<Agent>(`api/v1/agents/${agentId}/resume`);
  }
}
