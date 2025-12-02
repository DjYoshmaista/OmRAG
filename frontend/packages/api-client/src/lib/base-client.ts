/**
 * Base HTTP client with error handling, retries, and authentication
 */

import ky, { type KyInstance, type Options } from 'ky';
import type { ErrorResponse } from '@omrag/types';

/**
 * API client configuration
 */
export interface ClientConfig {
  baseUrl: string;
  timeout?: number;
  retries?: number;
  headers?: Record<string, string>;
  onError?: (error: ApiError) => void;
}

/**
 * API error class
 */
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public response?: ErrorResponse
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

/**
 * Authentication error
 */
export class AuthError extends ApiError {
  constructor(message: string, response?: ErrorResponse) {
    super(message, 401, response);
    this.name = 'AuthError';
  }
}

/**
 * Not found error
 */
export class NotFoundError extends ApiError {
  constructor(message: string, response?: ErrorResponse) {
    super(message, 404, response);
    this.name = 'NotFoundError';
  }
}

/**
 * Validation error
 */
export class ValidationError extends ApiError {
  constructor(message: string, response?: ErrorResponse) {
    super(message, 400, response);
    this.name = 'ValidationError';
  }
}

/**
 * Base HTTP client
 */
export class BaseClient {
  protected client: KyInstance;
  private accessToken?: string;

  constructor(private config: ClientConfig) {
    this.client = ky.create({
      prefixUrl: config.baseUrl,
      timeout: config.timeout || 30000,
      retry: {
        limit: config.retries || 3,
        methods: ['get', 'post', 'put', 'delete'],
        statusCodes: [408, 429, 500, 502, 503, 504],
      },
      headers: {
        'Content-Type': 'application/json',
        ...config.headers,
      },
      hooks: {
        beforeRequest: [
          (request) => {
            // Add authentication token if available
            if (this.accessToken) {
              request.headers.set('Authorization', `Bearer ${this.accessToken}`);
            }
          },
        ],
        afterResponse: [
          async (_request, _options, response) => {
            // Handle error responses
            if (!response.ok) {
              let errorResponse: ErrorResponse | undefined;
              try {
                errorResponse = await response.json();
              } catch {
                // Response is not JSON
              }

              const message = errorResponse?.error || response.statusText;

              // Create specific error types
              let error: ApiError;
              if (response.status === 401) {
                error = new AuthError(message, errorResponse);
              } else if (response.status === 404) {
                error = new NotFoundError(message, errorResponse);
              } else if (response.status === 400) {
                error = new ValidationError(message, errorResponse);
              } else {
                error = new ApiError(message, response.status, errorResponse);
              }

              // Call error handler if provided
              if (this.config.onError) {
                this.config.onError(error);
              }

              throw error;
            }

            return response;
          },
        ],
      },
    });
  }

  /**
   * Set access token for authenticated requests
   */
  setAccessToken(token: string | undefined): void {
    this.accessToken = token;
  }

  /**
   * Get current access token
   */
  getAccessToken(): string | undefined {
    return this.accessToken;
  }

  /**
   * Make a GET request
   */
  protected async get<T>(url: string, options?: Options): Promise<T> {
    return this.client.get(url, options).json<T>();
  }

  /**
   * Make a POST request
   */
  protected async post<T>(url: string, body?: unknown, options?: Options): Promise<T> {
    return this.client.post(url, { json: body, ...options }).json<T>();
  }

  /**
   * Make a PUT request
   */
  protected async put<T>(url: string, body?: unknown, options?: Options): Promise<T> {
    return this.client.put(url, { json: body, ...options }).json<T>();
  }

  /**
   * Make a DELETE request
   */
  protected async delete<T>(url: string, options?: Options): Promise<T> {
    return this.client.delete(url, options).json<T>();
  }

  /**
   * Make a PATCH request
   */
  protected async patch<T>(url: string, body?: unknown, options?: Options): Promise<T> {
    return this.client.patch(url, { json: body, ...options }).json<T>();
  }

  /**
   * Build URL with query parameters
   */
  protected buildUrl(path: string, params?: Record<string, unknown>): string {
    if (!params) return path;

    const searchParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        searchParams.append(key, String(value));
      }
    });

    const query = searchParams.toString();
    return query ? `${path}?${query}` : path;
  }
}
