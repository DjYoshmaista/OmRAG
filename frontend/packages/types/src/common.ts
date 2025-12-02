/**
 * Common types shared across all O-RAG services
 */

/**
 * Standard health check response
 */
export interface HealthResponse {
  status: 'healthy' | 'degraded' | 'unhealthy';
  service: string;
  version: string;
  timestamp?: string;
  dependencies?: Record<string, string>;
}

/**
 * Standard error response
 */
export interface ErrorResponse {
  error: string;
  detail?: string;
  status_code: number;
  timestamp: string;
}

/**
 * Pagination parameters
 */
export interface PaginationParams {
  offset?: number;
  limit?: number;
}

/**
 * Paginated response wrapper
 */
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  offset: number;
  limit: number;
  has_more: boolean;
}

/**
 * Timestamp fields
 */
export interface Timestamps {
  created_at: string;
  updated_at: string;
}

/**
 * Common metadata
 */
export interface Metadata {
  [key: string]: string | number | boolean | null;
}

/**
 * Service status
 */
export type ServiceStatus = 'active' | 'inactive' | 'error' | 'pending';

/**
 * Common filters
 */
export interface BaseFilters {
  created_after?: string;
  created_before?: string;
  updated_after?: string;
  updated_before?: string;
}
