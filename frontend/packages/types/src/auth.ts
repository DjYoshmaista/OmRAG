/**
 * Auth Service Types (Port 8013)
 * JWT-based authentication and user management
 */

import { Timestamps } from './common';

/**
 * User roles
 */
export type UserRole = 'admin' | 'user' | 'service';

/**
 * User entity
 */
export interface User extends Timestamps {
  user_id: string;
  username: string;
  email: string;
  roles: UserRole[];
  is_active: boolean;
}

/**
 * User registration request
 */
export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
  roles?: UserRole[];
}

/**
 * Login request
 */
export interface LoginRequest {
  username: string;
  password: string;
}

/**
 * Token response
 */
export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

/**
 * Refresh token request
 */
export interface RefreshTokenRequest {
  refresh_token: string;
}

/**
 * Service token request
 */
export interface ServiceTokenRequest {
  service_name: string;
  service_secret: string;
}

/**
 * Token validation request
 */
export interface ValidateTokenRequest {
  token: string;
}

/**
 * Token validation response
 */
export interface ValidateTokenResponse {
  valid: boolean;
  user_id?: string;
  username?: string;
  roles?: UserRole[];
  exp?: number;
}

/**
 * Password change request
 */
export interface ChangePasswordRequest {
  old_password: string;
  new_password: string;
}

/**
 * User update request
 */
export interface UpdateUserRequest {
  email?: string;
  roles?: UserRole[];
  is_active?: boolean;
}
