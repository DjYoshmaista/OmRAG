/**
 * Monitoring & Infrastructure Types
 * - Monitoring Aggregator Service (Port 8012)
 * - Vector Store Service (Port 8001)
 * - Embedding Service (Port 8002)
 */

import { Metadata } from './common';

// ============================================================================
// Monitoring Aggregator Types (Port 8012)
// ============================================================================

export interface ServiceMetrics {
  service_name: string;
  tier: ServiceTier;
  metrics: MetricSnapshot[];
  last_updated: string;
}

export type ServiceTier =
  | 'storage'
  | 'ml'
  | 'memory'
  | 'infrastructure'
  | 'orchestration'
  | 'intelligence'
  | 'security'
  | 'monitoring';

export interface MetricSnapshot {
  name: string;
  value: number;
  unit: string;
  timestamp: string;
  labels?: Record<string, string>;
}

export interface LogEntry {
  timestamp: string;
  service: string;
  level: LogLevel;
  message: string;
  event?: string;
  metadata?: Metadata;
}

export type LogLevel = 'debug' | 'info' | 'warning' | 'error' | 'critical';

export interface ActionableEvent {
  event_id: string;
  service: string;
  event_type: EventType;
  severity: EventSeverity;
  message: string;
  details?: Metadata;
  recommended_action?: string;
  timestamp: string;
}

export type EventType =
  | 'health_check_failed'
  | 'high_latency'
  | 'error_spike'
  | 'resource_exhaustion'
  | 'security_event'
  | 'configuration_change';

export type EventSeverity = 'info' | 'warning' | 'critical';

export interface QueryMetricsRequest {
  services?: string[];
  metric_names?: string[];
  start_time?: string;
  end_time?: string;
  tier?: ServiceTier;
}

export interface QueryLogsRequest {
  services?: string[];
  level?: LogLevel;
  start_time?: string;
  end_time?: string;
  search?: string;
  limit?: number;
}

export interface SystemHealth {
  overall_status: 'healthy' | 'degraded' | 'unhealthy';
  services: ServiceHealthStatus[];
  last_updated: string;
}

export interface ServiceHealthStatus {
  service: string;
  status: 'healthy' | 'degraded' | 'unhealthy';
  uptime_seconds?: number;
  error_rate?: number;
  response_time_ms?: number;
}

// ============================================================================
// Vector Store Types (Port 8001)
// ============================================================================

export interface Collection {
  collection_name: string;
  dimension: number;
  metric_type: MetricType;
  num_vectors: number;
  created_at: string;
}

export type MetricType = 'L2' | 'IP' | 'COSINE';

export interface CreateCollectionRequest {
  collection_name: string;
  dimension: number;
  metric_type?: MetricType;
  description?: string;
}

export interface Vector {
  id: string;
  vector: number[];
  metadata?: Metadata;
}

export interface InsertVectorsRequest {
  collection_name: string;
  vectors: Vector[];
}

export interface SearchVectorsRequest {
  collection_name: string;
  query_vector: number[];
  top_k?: number;
  filter?: Metadata;
}

export interface VectorSearchResult {
  id: string;
  distance: number;
  metadata?: Metadata;
}

// ============================================================================
// Embedding Service Types (Port 8002)
// ============================================================================

export interface EmbeddingRequest {
  text: string;
  model?: string;
}

export interface EmbeddingResponse {
  embedding: number[];
  model: string;
  dimension: number;
  tokens_used?: number;
}

export interface BatchEmbeddingRequest {
  texts: string[];
  model?: string;
}

export interface BatchEmbeddingResponse {
  embeddings: number[][];
  model: string;
  dimension: number;
  total_tokens?: number;
}

export interface EmbeddingModel {
  model_id: string;
  name: string;
  dimension: number;
  max_tokens: number;
  description?: string;
}
