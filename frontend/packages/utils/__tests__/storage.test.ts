import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { LocalStorage, SessionStorage, STORAGE_KEYS } from '../src/storage';

describe('@omrag/utils - Storage', () => {
  describe('LocalStorage', () => {
    beforeEach(() => {
      localStorage.clear();
    });

    afterEach(() => {
      localStorage.clear();
    });

    it('should set and get string values', () => {
      LocalStorage.set('test-key', 'test-value');
      expect(LocalStorage.get('test-key')).toBe('test-value');
    });

    it('should set and get object values', () => {
      const testObj = { name: 'John', age: 30 };
      LocalStorage.set('test-obj', testObj);
      expect(LocalStorage.get('test-obj')).toEqual(testObj);
    });

    it('should set and get array values', () => {
      const testArray = ['a', 'b', 'c'];
      LocalStorage.set('test-array', testArray);
      expect(LocalStorage.get('test-array')).toEqual(testArray);
    });

    it('should return null for non-existent keys', () => {
      expect(LocalStorage.get('non-existent')).toBeNull();
    });

    it('should return default value when key does not exist', () => {
      expect(LocalStorage.get('test-key') ?? 'default').toBe('default');
    });

    it('should remove values', () => {
      LocalStorage.set('test-key', 'test-value');
      LocalStorage.remove('test-key');
      expect(LocalStorage.get('test-key')).toBeNull();
    });

    it('should clear all values', () => {
      LocalStorage.set('key1', 'value1');
      LocalStorage.set('key2', 'value2');

      LocalStorage.clear();

      expect(LocalStorage.get('key1')).toBeNull();
      expect(LocalStorage.get('key2')).toBeNull();
    });

    it('should handle JSON parse errors gracefully', () => {
      localStorage.setItem('corrupted-key', '{invalid-json}');
      expect(LocalStorage.get('corrupted-key')).toBeNull();
    });

    it('should handle storage quota exceeded', () => {
      const largeSpy = vi.spyOn(Storage.prototype, 'setItem');
      largeSpy.mockImplementationOnce(() => {
        throw new Error('QuotaExceededError');
      });

      // Should not throw error
      expect(() => LocalStorage.set('quota-test', 'large-value')).not.toThrow();

      largeSpy.mockRestore();
    });

    it('should check if key exists', () => {
      LocalStorage.set('exists', 'value');
      expect(LocalStorage.has('exists')).toBe(true);
      expect(LocalStorage.has('does-not-exist')).toBe(false);
    });
  });

  describe('SessionStorage', () => {
    beforeEach(() => {
      sessionStorage.clear();
    });

    afterEach(() => {
      sessionStorage.clear();
    });

    it('should set and get string values', () => {
      SessionStorage.set('test-key', 'test-value');
      expect(SessionStorage.get('test-key')).toBe('test-value');
    });

    it('should set and get object values', () => {
      const testObj = { id: 123 };
      SessionStorage.set('test-obj', testObj);
      expect(SessionStorage.get('test-obj')).toEqual(testObj);
    });

    it('should return null for non-existent keys', () => {
      expect(SessionStorage.get('non-existent')).toBeNull();
    });

    it('should return default value when key does not exist', () => {
      expect(SessionStorage.get('test-key') ?? 42).toBe(42);
    });

    it('should remove values', () => {
      SessionStorage.set('test-key', 'test-value');
      SessionStorage.remove('test-key');
      expect(SessionStorage.get('test-key')).toBeNull();
    });

    it('should clear all values', () => {
      SessionStorage.set('key1', 'value1');
      SessionStorage.set('key2', 'value2');

      SessionStorage.clear();

      expect(SessionStorage.get('key1')).toBeNull();
      expect(SessionStorage.get('key2')).toBeNull();
    });

    it('should handle complex nested objects', () => {
      const complexObj = {
        user: {
          name: 'Alice',
          roles: ['admin', 'user'],
        },
      };
      SessionStorage.set('complex', complexObj);
      expect(SessionStorage.get('complex')).toEqual(complexObj);
    });

    it('should check if key exists', () => {
      SessionStorage.set('exists', 'value');
      expect(SessionStorage.has('exists')).toBe(true);
      expect(SessionStorage.has('does-not-exist')).toBe(false);
    });
  });

  describe('STORAGE_KEYS', () => {
    it('should have auth token key', () => {
      expect(STORAGE_KEYS.AUTH_TOKEN).toBe('omrag_auth_token');
    });

    it('should have refresh token key', () => {
      expect(STORAGE_KEYS.REFRESH_TOKEN).toBe('omrag_refresh_token');
    });

    it('should have user key', () => {
      expect(STORAGE_KEYS.USER).toBe('omrag_user');
    });

    it('should have theme key', () => {
      expect(STORAGE_KEYS.THEME).toBe('omrag_theme');
    });

    it('should have preferences key', () => {
      expect(STORAGE_KEYS.PREFERENCES).toBe('omrag_preferences');
    });

    it('should have all expected keys', () => {
      const keys = Object.keys(STORAGE_KEYS);
      expect(keys).toContain('AUTH_TOKEN');
      expect(keys).toContain('REFRESH_TOKEN');
      expect(keys).toContain('USER');
      expect(keys).toContain('THEME');
      expect(keys).toContain('PREFERENCES');
    });

    it('should have unique values', () => {
      const values = Object.values(STORAGE_KEYS);
      const uniqueValues = new Set(values);
      expect(values.length).toBe(uniqueValues.size);
    });
  });

  describe('Storage Integration', () => {
    it('should work with STORAGE_KEYS constants', () => {
      LocalStorage.set(STORAGE_KEYS.AUTH_TOKEN, 'token-123');
      LocalStorage.set(STORAGE_KEYS.USER, { id: '1', name: 'Test User' });

      expect(LocalStorage.get(STORAGE_KEYS.AUTH_TOKEN)).toBe('token-123');
      expect(LocalStorage.get(STORAGE_KEYS.USER)).toEqual({ id: '1', name: 'Test User' });
    });

    it('should maintain separate namespaces for localStorage and sessionStorage', () => {
      const sharedKey = 'shared-key';

      LocalStorage.set(sharedKey, 'local-value');
      SessionStorage.set(sharedKey, 'session-value');

      expect(LocalStorage.get(sharedKey)).toBe('local-value');
      expect(SessionStorage.get(sharedKey)).toBe('session-value');
    });
  });
});
