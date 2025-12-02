import { describe, it, expect, beforeEach, vi } from 'vitest';
import { BaseClient, ApiError, AuthError, NotFoundError, ValidationError } from '../src/lib/base-client';
import ky from 'ky';

// Mock ky with a factory function
vi.mock('ky', () => {
  const mockKyInstance = {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  };

  const mockCreate = vi.fn(() => mockKyInstance);

  return {
    default: {
      create: mockCreate,
    },
  };
});

describe('@omrag/api-client - BaseClient', () => {
  let mockCreate: any;

  beforeEach(() => {
    vi.clearAllMocks();
    mockCreate = (ky as any).create;
  });

  it('should create client with baseUrl', () => {
    const client = new BaseClient({ baseUrl: 'http://localhost:8000' });
    expect(client).toBeInstanceOf(BaseClient);
    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        prefixUrl: 'http://localhost:8000',
      })
    );
  });

  it('should create client with custom headers', () => {
    const customHeaders = { 'X-Custom-Header': 'value' };
    new BaseClient({
      baseUrl: 'http://localhost:8000',
      headers: customHeaders,
    });

    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        headers: expect.objectContaining(customHeaders),
      })
    );
  });

  it('should create client with timeout', () => {
    new BaseClient({
      baseUrl: 'http://localhost:8000',
      timeout: 5000,
    });

    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        timeout: 5000,
      })
    );
  });

  it('should set access token', () => {
    const client = new BaseClient({ baseUrl: 'http://localhost:8000' });
    client.setAccessToken('test-token');
    expect(client.getAccessToken()).toBe('test-token');
  });

  it('should clear access token', () => {
    const client = new BaseClient({ baseUrl: 'http://localhost:8000' });
    client.setAccessToken('test-token');
    client.setAccessToken(undefined);
    expect(client.getAccessToken()).toBeUndefined();
  });

  it('should have default content-type header', () => {
    new BaseClient({ baseUrl: 'http://localhost:8000' });

    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        headers: expect.objectContaining({
          'Content-Type': 'application/json',
        }),
      })
    );
  });

  it('should merge custom headers with defaults', () => {
    new BaseClient({
      baseUrl: 'http://localhost:8000',
      headers: { 'X-Custom': 'value' },
    });

    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        headers: expect.objectContaining({
          'Content-Type': 'application/json',
          'X-Custom': 'value',
        }),
      })
    );
  });

  it('should have default timeout of 30 seconds', () => {
    new BaseClient({ baseUrl: 'http://localhost:8000' });

    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        timeout: 30000,
      })
    );
  });

  it('should configure retry options', () => {
    new BaseClient({
      baseUrl: 'http://localhost:8000',
      retries: 5,
    });

    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        retry: expect.objectContaining({
          limit: 5,
        }),
      })
    );
  });

  it('should use default retry limit of 3', () => {
    new BaseClient({ baseUrl: 'http://localhost:8000' });

    expect(mockCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        retry: expect.objectContaining({
          limit: 3,
        }),
      })
    );
  });

  describe('Error classes', () => {
    it('should create ApiError with correct properties', () => {
      const error = new ApiError('Test error', 500, { error: 'Server error' });
      expect(error).toBeInstanceOf(Error);
      expect(error.name).toBe('ApiError');
      expect(error.message).toBe('Test error');
      expect(error.status).toBe(500);
      expect(error.response).toEqual({ error: 'Server error' });
    });

    it('should create AuthError with 401 status', () => {
      const error = new AuthError('Unauthorized');
      expect(error).toBeInstanceOf(ApiError);
      expect(error.name).toBe('AuthError');
      expect(error.status).toBe(401);
    });

    it('should create NotFoundError with 404 status', () => {
      const error = new NotFoundError('Not found');
      expect(error).toBeInstanceOf(ApiError);
      expect(error.name).toBe('NotFoundError');
      expect(error.status).toBe(404);
    });

    it('should create ValidationError with 400 status', () => {
      const error = new ValidationError('Validation failed');
      expect(error).toBeInstanceOf(ApiError);
      expect(error.name).toBe('ValidationError');
      expect(error.status).toBe(400);
    });
  });
});
