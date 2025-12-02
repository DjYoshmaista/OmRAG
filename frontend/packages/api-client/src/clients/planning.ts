/**
 * Planning & Execution Clients
 * - Meta Planner Service (Port 8010)
 * - Executor Service (Port 8011)
 * - Distillation Service (Port 8009)
 */

import { BaseClient, type ClientConfig } from '../lib/base-client';
import type {
  HealthResponse,
  Plan,
  CreatePlanRequest,
  ValidatePlanRequest,
  ValidatePlanResponse,
  RefinePlanRequest,
  ExecutionRequest,
  ExecutionResponse,
  ExecutionResult,
  Tool,
  ExecuteToolRequest,
  ExecuteToolResponse,
  DistillationRequest,
  DistillationResponse,
} from '@omrag/types';

// ============================================================================
// Meta Planner Client (Port 8010)
// ============================================================================

export class MetaPlannerClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8010',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  /**
   * Create a new plan
   */
  async createPlan(request: CreatePlanRequest): Promise<Plan> {
    return this.post<Plan>('api/v1/plans', request);
  }

  /**
   * Get plan by ID
   */
  async getPlan(planId: string): Promise<Plan> {
    return this.get<Plan>(`api/v1/plans/${planId}`);
  }

  /**
   * Validate a plan
   */
  async validatePlan(request: ValidatePlanRequest): Promise<ValidatePlanResponse> {
    return this.post<ValidatePlanResponse>('api/v1/plans/validate', request);
  }

  /**
   * Refine an existing plan
   */
  async refinePlan(planId: string, request: RefinePlanRequest): Promise<Plan> {
    return this.post<Plan>(`api/v1/plans/${planId}/refine`, request);
  }

  /**
   * List plans for a user
   */
  async listPlans(params?: {
    userId?: string;
    offset?: number;
    limit?: number;
  }): Promise<Plan[]> {
    const url = this.buildUrl('api/v1/plans', params);
    return this.get<Plan[]>(url);
  }

  /**
   * Delete a plan
   */
  async deletePlan(planId: string): Promise<{ message: string }> {
    return this.delete<{ message: string }>(`api/v1/plans/${planId}`);
  }
}

// ============================================================================
// Executor Client (Port 8011)
// ============================================================================

export class ExecutorClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8011',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  /**
   * Execute a plan
   */
  async executePlan(request: ExecutionRequest): Promise<ExecutionResponse> {
    return this.post<ExecutionResponse>('api/v1/execute', request);
  }

  /**
   * Get execution result
   */
  async getExecution(executionId: string): Promise<ExecutionResult> {
    return this.get<ExecutionResult>(`api/v1/execute/${executionId}`);
  }

  /**
   * Cancel an execution
   */
  async cancelExecution(executionId: string): Promise<{ message: string }> {
    return this.post<{ message: string }>(`api/v1/execute/${executionId}/cancel`);
  }

  /**
   * List available tools
   */
  async listTools(): Promise<Tool[]> {
    return this.get<Tool[]>('api/v1/tools');
  }

  /**
   * Get tool details
   */
  async getTool(toolName: string): Promise<Tool> {
    return this.get<Tool>(`api/v1/tools/${toolName}`);
  }

  /**
   * Execute a single tool
   */
  async executeTool(request: ExecuteToolRequest): Promise<ExecuteToolResponse> {
    return this.post<ExecuteToolResponse>('api/v1/tools/execute', request);
  }

  /**
   * List executions
   */
  async listExecutions(params?: {
    userId?: string;
    status?: string;
    offset?: number;
    limit?: number;
  }): Promise<ExecutionResult[]> {
    const url = this.buildUrl('api/v1/execute', params);
    return this.get<ExecutionResult[]>(url);
  }
}

// ============================================================================
// Distillation Client (Port 8009)
// ============================================================================

export class DistillationClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8009',
      ...config,
    });
  }

  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  /**
   * Rank documents for a query
   */
  async rankDocuments(request: DistillationRequest): Promise<DistillationResponse> {
    return this.post<DistillationResponse>('api/v1/distillation/rank', request);
  }
}
