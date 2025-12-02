/**
 * Browser storage utilities (localStorage, sessionStorage)
 */

/**
 * Type-safe localStorage wrapper
 */
export class LocalStorage {
  /**
   * Set an item in localStorage
   */
  static set<T>(key: string, value: T): void {
    try {
      const serialized = JSON.stringify(value);
      localStorage.setItem(key, serialized);
    } catch (error) {
      console.error('Error saving to localStorage:', error);
    }
  }

  /**
   * Get an item from localStorage
   */
  static get<T>(key: string): T | null {
    try {
      const item = localStorage.getItem(key);
      if (item === null) return null;
      return JSON.parse(item) as T;
    } catch (error) {
      console.error('Error reading from localStorage:', error);
      return null;
    }
  }

  /**
   * Remove an item from localStorage
   */
  static remove(key: string): void {
    try {
      localStorage.removeItem(key);
    } catch (error) {
      console.error('Error removing from localStorage:', error);
    }
  }

  /**
   * Clear all items from localStorage
   */
  static clear(): void {
    try {
      localStorage.clear();
    } catch (error) {
      console.error('Error clearing localStorage:', error);
    }
  }

  /**
   * Check if a key exists in localStorage
   */
  static has(key: string): boolean {
    return localStorage.getItem(key) !== null;
  }
}

/**
 * Type-safe sessionStorage wrapper
 */
export class SessionStorage {
  /**
   * Set an item in sessionStorage
   */
  static set<T>(key: string, value: T): void {
    try {
      const serialized = JSON.stringify(value);
      sessionStorage.setItem(key, serialized);
    } catch (error) {
      console.error('Error saving to sessionStorage:', error);
    }
  }

  /**
   * Get an item from sessionStorage
   */
  static get<T>(key: string): T | null {
    try {
      const item = sessionStorage.getItem(key);
      if (item === null) return null;
      return JSON.parse(item) as T;
    } catch (error) {
      console.error('Error reading from sessionStorage:', error);
      return null;
    }
  }

  /**
   * Remove an item from sessionStorage
   */
  static remove(key: string): void {
    try {
      sessionStorage.removeItem(key);
    } catch (error) {
      console.error('Error removing from sessionStorage:', error);
    }
  }

  /**
   * Clear all items from sessionStorage
   */
  static clear(): void {
    try {
      sessionStorage.clear();
    } catch (error) {
      console.error('Error clearing sessionStorage:', error);
    }
  }

  /**
   * Check if a key exists in sessionStorage
   */
  static has(key: string): boolean {
    return sessionStorage.getItem(key) !== null;
  }
}

/**
 * Storage keys used across the application
 */
export const STORAGE_KEYS = {
  AUTH_TOKEN: 'omrag_auth_token',
  REFRESH_TOKEN: 'omrag_refresh_token',
  USER: 'omrag_user',
  THEME: 'omrag_theme',
  RECENT_PLANS: 'omrag_recent_plans',
  PREFERENCES: 'omrag_preferences',
} as const;
