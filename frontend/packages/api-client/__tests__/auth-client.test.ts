import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { AuthClient } from '../src/clients/auth';
import type {
  LoginRequest,
  RegisterRequest,
  TokenResponse,
  User,
  RefreshTokenRequest,
  ValidateTokenRequest,
  ValidateTokenResponse,
  ChangePasswordRequest,
} from '@omrag/types';

// Create mock responses that return an object with .json() method
const createMockResponse = (data: any) => ({
  json: vi.fn(async () => data),
});

// Mock ky
vi.mock('ky', () => ({
  default: {
    create: vi.fn(() => ({
      post: vi.fn((url: string, options?: any) => createMockResponse({})),
      get: vi.fn((url: string, options?: any) => createMockResponse({})),
      put: vi.fn((url: string, options?: any) => createMockResponse({})),
      delete: vi.fn((url: string, options?: any) => createMockResponse({})),
    })),
  },
}));

describe('@omrag/api-client - AuthClient', () => {
  let client: AuthClient;
  let mockClient: any;

  beforeEach(() => {
    client = new AuthClient({ baseUrl: 'http://localhost:8013' });
    // Access the internal ky client instance
    mockClient = (client as any).client;
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  describe('register', () => {
    it('should register successfully', async () => {
      const registerReq: RegisterRequest = {
        username: 'newuser',
        email: 'new@example.com',
        password: 'SecurePass123!',
      };

      const mockUser: User = {
        id: 'user-456',
        username: 'newuser',
        email: 'new@example.com',
        role: 'user',
        createdAt: '2025-11-27T00:00:00Z',
      };

      mockClient.post.mockReturnValueOnce(createMockResponse(mockUser));

      const result = await client.register(registerReq);

      expect(mockClient.post).toHaveBeenCalledWith('api/v1/auth/register', {
        json: registerReq,
      });
      expect(result.username).toBe('newuser');
      expect(result.email).toBe('new@example.com');
    });
  });

  describe('login', () => {
    it('should login successfully and set access token', async () => {
      const loginReq: LoginRequest = {
        username: 'testuser',
        password: 'SecurePass123!',
      };

      const mockResponse: TokenResponse = {
        access_token: 'access-token-xyz',
        refresh_token: 'refresh-token-abc',
        token_type: 'Bearer',
        expires_in: 3600,
      };

      mockClient.post.mockReturnValueOnce(createMockResponse(mockResponse));

      const result = await client.login(loginReq);

      expect(mockClient.post).toHaveBeenCalledWith('api/v1/auth/login', {
        json: loginReq,
      });
      expect(result.access_token).toBe('access-token-xyz');
      expect(result.refresh_token).toBe('refresh-token-abc');
    });
  });

  describe('logout', () => {
    it('should logout successfully and clear token', async () => {
      mockClient.post.mockReturnValueOnce(createMockResponse({ message: 'Logged out successfully' }));

      const result = await client.logout();

      expect(mockClient.post).toHaveBeenCalledWith('api/v1/auth/logout', { json: undefined });
      expect(result.message).toBe('Logged out successfully');
    });
  });

  describe('refreshToken', () => {
    it('should refresh token successfully', async () => {
      const refreshReq: RefreshTokenRequest = {
        refresh_token: 'old-refresh-token',
      };

      const mockResponse: TokenResponse = {
        access_token: 'new-access-token',
        refresh_token: 'new-refresh-token',
        token_type: 'Bearer',
        expires_in: 3600,
      };

      mockClient.post.mockReturnValueOnce(createMockResponse(mockResponse));

      const result = await client.refreshToken(refreshReq);

      expect(mockClient.post).toHaveBeenCalledWith('api/v1/auth/refresh', {
        json: refreshReq,
      });
      expect(result.access_token).toBe('new-access-token');
    });
  });

  describe('validateToken', () => {
    it('should validate token successfully', async () => {
      const validateReq: ValidateTokenRequest = {
        token: 'valid-token',
      };

      const mockResponse: ValidateTokenResponse = {
        valid: true,
        user_id: 'user-123',
        username: 'testuser',
        role: 'user',
      };

      mockClient.post.mockReturnValueOnce(createMockResponse(mockResponse));

      const result = await client.validateToken(validateReq);

      expect(mockClient.post).toHaveBeenCalledWith('api/v1/auth/validate', {
        json: validateReq,
      });
      expect(result.valid).toBe(true);
      expect(result.user_id).toBe('user-123');
    });

    it('should return false for invalid token', async () => {
      const validateReq: ValidateTokenRequest = {
        token: 'invalid-token',
      };

      const mockResponse: ValidateTokenResponse = {
        valid: false,
      };

      mockClient.post.mockReturnValueOnce(createMockResponse(mockResponse));

      const result = await client.validateToken(validateReq);

      expect(result.valid).toBe(false);
    });
  });

  describe('getCurrentUser', () => {
    it('should get current user', async () => {
      const mockUser: User = {
        id: 'user-123',
        username: 'testuser',
        email: 'test@example.com',
        role: 'user',
        createdAt: '2025-11-27T00:00:00Z',
      };

      mockClient.get.mockReturnValueOnce(createMockResponse(mockUser));

      const result = await client.getCurrentUser();

      expect(mockClient.get).toHaveBeenCalledWith('api/v1/auth/me', undefined);
      expect(result).toEqual(mockUser);
    });
  });

  describe('changePassword', () => {
    it('should change password successfully', async () => {
      const changeReq: ChangePasswordRequest = {
        current_password: 'OldPass123!',
        new_password: 'NewPass123!',
      };

      mockClient.post.mockReturnValueOnce(createMockResponse({ message: 'Password changed successfully' }));

      const result = await client.changePassword(changeReq);

      expect(mockClient.post).toHaveBeenCalledWith('api/v1/auth/change-password', {
        json: changeReq,
      });
      expect(result.message).toBe('Password changed successfully');
    });
  });

  describe('admin operations', () => {
    it('should get user by ID', async () => {
      const mockUser: User = {
        id: 'user-456',
        username: 'otheruser',
        email: 'other@example.com',
        role: 'user',
        createdAt: '2025-11-27T00:00:00Z',
      };

      mockClient.get.mockReturnValueOnce(createMockResponse(mockUser));

      const result = await client.getUser('user-456');

      expect(mockClient.get).toHaveBeenCalledWith('api/v1/users/user-456', undefined);
      expect(result.id).toBe('user-456');
    });

    it('should list users', async () => {
      const mockUsers: User[] = [
        { id: 'user-1', username: 'user1', email: 'user1@example.com', role: 'user', createdAt: '2025-11-27T00:00:00Z' },
        { id: 'user-2', username: 'user2', email: 'user2@example.com', role: 'admin', createdAt: '2025-11-27T00:00:00Z' },
      ];

      mockClient.get.mockReturnValueOnce(createMockResponse(mockUsers));

      const result = await client.listUsers({ offset: 0, limit: 10 });

      expect(mockClient.get).toHaveBeenCalled();
      expect(result).toHaveLength(2);
    });

    it('should delete user', async () => {
      mockClient.delete.mockReturnValueOnce(createMockResponse({ message: 'User deleted successfully' }));

      const result = await client.deleteUser('user-456');

      expect(mockClient.delete).toHaveBeenCalledWith('api/v1/users/user-456', undefined);
      expect(result.message).toBe('User deleted successfully');
    });
  });
});
