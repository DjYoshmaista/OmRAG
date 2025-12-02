/**
 * Auth Service Client (Port 8013)
 * JWT-based authentication and user management
 */

import { BaseClient, type ClientConfig } from '../lib/base-client';
import type {
  HealthResponse,
  User,
  RegisterRequest,
  LoginRequest,
  TokenResponse,
  RefreshTokenRequest,
  ServiceTokenRequest,
  ValidateTokenRequest,
  ValidateTokenResponse,
  ChangePasswordRequest,
  UpdateUserRequest,
} from '@omrag/types';

export class AuthClient extends BaseClient {
  constructor(config?: Partial<ClientConfig>) {
    super({
      baseUrl: config?.baseUrl || 'http://localhost:8013',
      ...config,
    });
  }

  /**
   * Check service health
   */
  async health(): Promise<HealthResponse> {
    return this.get<HealthResponse>('health');
  }

  /**
   * Register a new user
   */
  async register(request: RegisterRequest): Promise<User> {
    return this.post<User>('api/v1/auth/register', request);
  }

  /**
   * Login and get tokens
   */
  async login(request: LoginRequest): Promise<TokenResponse> {
    const response = await this.post<TokenResponse>('api/v1/auth/login', request);
    // Automatically set the access token for future requests
    this.setAccessToken(response.access_token);
    return response;
  }

  /**
   * Logout (blacklist tokens)
   */
  async logout(): Promise<{ message: string }> {
    const result = await this.post<{ message: string }>('api/v1/auth/logout');
    // Clear the access token
    this.setAccessToken(undefined);
    return result;
  }

  /**
   * Refresh access token
   */
  async refreshToken(request: RefreshTokenRequest): Promise<TokenResponse> {
    const response = await this.post<TokenResponse>('api/v1/auth/refresh', request);
    // Update the access token
    this.setAccessToken(response.access_token);
    return response;
  }

  /**
   * Get service token (for service-to-service auth)
   */
  async getServiceToken(request: ServiceTokenRequest): Promise<TokenResponse> {
    return this.post<TokenResponse>('api/v1/auth/service-token', request);
  }

  /**
   * Validate a token
   */
  async validateToken(request: ValidateTokenRequest): Promise<ValidateTokenResponse> {
    return this.post<ValidateTokenResponse>('api/v1/auth/validate', request);
  }

  /**
   * Get current user
   */
  async getCurrentUser(): Promise<User> {
    return this.get<User>('api/v1/auth/me');
  }

  /**
   * Change password
   */
  async changePassword(request: ChangePasswordRequest): Promise<{ message: string }> {
    return this.post<{ message: string }>('api/v1/auth/change-password', request);
  }

  /**
   * Get user by ID (admin only)
   */
  async getUser(userId: string): Promise<User> {
    return this.get<User>(`api/v1/users/${userId}`);
  }

  /**
   * List all users (admin only)
   */
  async listUsers(params?: { offset?: number; limit?: number }): Promise<User[]> {
    const url = this.buildUrl('api/v1/users', params);
    return this.get<User[]>(url);
  }

  /**
   * Update user (admin only)
   */
  async updateUser(userId: string, request: UpdateUserRequest): Promise<User> {
    return this.put<User>(`api/v1/users/${userId}`, request);
  }

  /**
   * Delete user (admin only)
   */
  async deleteUser(userId: string): Promise<{ message: string }> {
    return this.delete<{ message: string }>(`api/v1/users/${userId}`);
  }
}
