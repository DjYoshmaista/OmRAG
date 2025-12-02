import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import {
  formatBytes,
  formatNumber,
  formatCurrency,
  formatPercentage,
  formatRelativeTime,
  formatDate,
  formatTime,
  formatDateTime,
  formatDuration,
  truncate,
  capitalize,
  titleCase,
  toKebabCase,
  toCamelCase,
  getInitials,
  pluralize,
  generateId,
  sleep,
} from '../src/format';

describe('@omrag/utils - Format Functions', () => {
  describe('formatBytes', () => {
    it('should format bytes correctly', () => {
      expect(formatBytes(0)).toBe('0 Bytes');
      expect(formatBytes(1024)).toBe('1 KB');
      expect(formatBytes(1024 * 1024)).toBe('1 MB');
      expect(formatBytes(1024 * 1024 * 1024)).toBe('1 GB');
      expect(formatBytes(1024 * 1024 * 1024 * 1024)).toBe('1 TB');
    });

    it('should format decimal bytes', () => {
      expect(formatBytes(1536)).toBe('1.5 KB');
      expect(formatBytes(1024 * 1024 * 1.5)).toBe('1.5 MB');
    });

    it('should handle edge cases', () => {
      expect(formatBytes(1)).toBe('1 Bytes');
      expect(formatBytes(1023)).toBe('1023 Bytes');
    });
  });

  describe('formatNumber', () => {
    it('should format numbers with commas', () => {
      expect(formatNumber(1000)).toBe('1,000');
      expect(formatNumber(1000000)).toBe('1,000,000');
      expect(formatNumber(1234567.89)).toBe('1,234,567.89');
    });

    it('should handle small numbers', () => {
      expect(formatNumber(0)).toBe('0');
      expect(formatNumber(42)).toBe('42');
      expect(formatNumber(999)).toBe('999');
    });

    it('should handle decimal places', () => {
      expect(formatNumber(1234.5)).toBe('1,234.5');
      expect(formatNumber(1234.567)).toBe('1,234.567');
    });
  });

  describe('formatCurrency', () => {
    it('should format USD currency by default', () => {
      expect(formatCurrency(1000)).toBe('$1,000.00');
      expect(formatCurrency(1234.56)).toBe('$1,234.56');
    });

    it('should format different currencies', () => {
      expect(formatCurrency(1000, 'EUR')).toContain('1,000.00');
      expect(formatCurrency(1000, 'GBP')).toContain('1,000.00');
    });

    it('should handle zero and negative values', () => {
      expect(formatCurrency(0)).toBe('$0.00');
      expect(formatCurrency(-100)).toContain('-');
      expect(formatCurrency(-100)).toContain('100');
    });
  });

  describe('formatPercentage', () => {
    it('should format percentages with 1 decimal place by default', () => {
      expect(formatPercentage(50)).toBe('50.0%');
      expect(formatPercentage(75.31)).toBe('75.3%');
      expect(formatPercentage(100)).toBe('100.0%');
    });

    it('should format with custom decimal places', () => {
      expect(formatPercentage(50, 0)).toBe('50%');
      expect(formatPercentage(75.31, 2)).toBe('75.31%');
      expect(formatPercentage(12.3456, 3)).toBe('12.346%');
    });

    it('should handle edge cases', () => {
      expect(formatPercentage(0)).toBe('0.0%');
      expect(formatPercentage(0.001, 3)).toBe('0.001%');
    });
  });

  describe('formatRelativeTime', () => {
    beforeEach(() => {
      vi.useFakeTimers();
      vi.setSystemTime(new Date('2025-11-27T12:00:00Z'));
    });

    afterEach(() => {
      vi.useRealTimers();
    });

    it('should format seconds ago', () => {
      const date = new Date('2025-11-27T11:59:30Z');
      expect(formatRelativeTime(date)).toBe('30 seconds ago');
    });

    it('should format minutes ago', () => {
      const date = new Date('2025-11-27T11:55:00Z');
      expect(formatRelativeTime(date)).toBe('5 minutes ago');
    });

    it('should format hours ago', () => {
      const date = new Date('2025-11-27T10:00:00Z');
      expect(formatRelativeTime(date)).toBe('2 hours ago');
    });

    it('should format days ago', () => {
      const date = new Date('2025-11-25T12:00:00Z');
      expect(formatRelativeTime(date)).toBe('2 days ago');
    });

    it('should format months ago', () => {
      const date = new Date('2025-09-27T12:00:00Z');
      expect(formatRelativeTime(date)).toBe('2 months ago');
    });

    it('should format years ago', () => {
      const date = new Date('2023-11-27T12:00:00Z');
      expect(formatRelativeTime(date)).toBe('2 years ago');
    });

    it('should handle just now', () => {
      const date = new Date('2025-11-27T11:59:55Z');
      expect(formatRelativeTime(date)).toBe('just now');
    });
  });

  describe('formatDate', () => {
    it('should format dates correctly', () => {
      const date = new Date('2025-11-27T12:00:00Z');
      const formatted = formatDate(date);
      expect(formatted).toContain('2025');
      expect(formatted).toContain('27');
    });

    it('should accept date strings', () => {
      const formatted = formatDate('2025-11-27');
      expect(formatted).toBeDefined();
      expect(formatted.length).toBeGreaterThan(0);
    });
  });

  describe('formatTime', () => {
    it('should format time correctly', () => {
      const date = new Date('2025-11-27T14:30:00Z');
      const formatted = formatTime(date);
      expect(formatted).toBeDefined();
      expect(formatted.length).toBeGreaterThan(0);
    });
  });

  describe('formatDateTime', () => {
    it('should format date and time', () => {
      const date = new Date('2025-11-27T14:30:00Z');
      const formatted = formatDateTime(date);
      expect(formatted).toBeDefined();
      expect(formatted.length).toBeGreaterThan(0);
    });
  });

  describe('formatDuration', () => {
    it('should format seconds', () => {
      expect(formatDuration(30)).toBe('30s');
      expect(formatDuration(59)).toBe('59s');
    });

    it('should format minutes and seconds', () => {
      expect(formatDuration(60)).toBe('1m 0s');
      expect(formatDuration(90)).toBe('1m 30s');
      expect(formatDuration(125)).toBe('2m 5s');
    });

    it('should format hours, minutes, and seconds', () => {
      expect(formatDuration(3600)).toBe('1h 0m 0s');
      expect(formatDuration(3661)).toBe('1h 1m 1s');
      expect(formatDuration(7325)).toBe('2h 2m 5s');
    });

    it('should handle zero', () => {
      expect(formatDuration(0)).toBe('0s');
    });
  });

  describe('truncate', () => {
    it('should truncate long strings', () => {
      const longString = 'This is a very long string that needs truncation';
      expect(truncate(longString, 20)).toBe('This is a very lo...');
    });

    it('should not truncate short strings', () => {
      const shortString = 'Short';
      expect(truncate(shortString, 20)).toBe('Short');
    });

    it('should handle exact length', () => {
      const text = 'Exactly twenty chars';
      expect(truncate(text, 20)).toBe('Exactly twenty chars');
    });

    it('should use custom ellipsis', () => {
      const longString = 'This is a very long string that needs truncation';
      expect(truncate(longString, 20, '…')).toBe('This is a very long…');
    });
  });

  describe('capitalize', () => {
    it('should capitalize first letter', () => {
      expect(capitalize('hello')).toBe('Hello');
      expect(capitalize('world')).toBe('World');
    });

    it('should handle empty string', () => {
      expect(capitalize('')).toBe('');
    });

    it('should handle single character', () => {
      expect(capitalize('a')).toBe('A');
    });

    it('should not affect other letters', () => {
      expect(capitalize('hELLO')).toBe('HELLO');
    });
  });

  describe('titleCase', () => {
    it('should convert to title case', () => {
      expect(titleCase('hello world')).toBe('Hello World');
      expect(titleCase('the quick brown fox')).toBe('The Quick Brown Fox');
    });

    it('should handle single word', () => {
      expect(titleCase('hello')).toBe('Hello');
    });

    it('should handle empty string', () => {
      expect(titleCase('')).toBe('');
    });
  });

  describe('toKebabCase', () => {
    it('should convert camelCase/PascalCase to kebab case', () => {
      expect(toKebabCase('HelloWorld')).toBe('hello-world');
      expect(toKebabCase('helloWorld')).toBe('hello-world');
      expect(toKebabCase('HelloWorldExample')).toBe('hello-world-example');
    });

    it('should handle already kebab case', () => {
      expect(toKebabCase('hello-world')).toBe('hello-world');
    });

    it('should handle numbers', () => {
      expect(toKebabCase('hello123World')).toBe('hello123-world');
    });

    it('should preserve spaces (does not convert spaces to hyphens)', () => {
      expect(toKebabCase('Hello World')).toBe('hello world');
    });
  });

  describe('toCamelCase', () => {
    it('should convert kebab-case and snake_case to camel case', () => {
      expect(toCamelCase('hello-world')).toBe('helloWorld');
      expect(toCamelCase('hello_world')).toBe('helloWorld');
      expect(toCamelCase('hello-world-example')).toBe('helloWorldExample');
    });

    it('should handle already camel case', () => {
      expect(toCamelCase('helloWorld')).toBe('helloWorld');
    });

    it('should handle multiple words', () => {
      expect(toCamelCase('the-quick-brown-fox')).toBe('theQuickBrownFox');
    });

    it('should preserve spaces (does not convert spaces)', () => {
      expect(toCamelCase('hello world')).toBe('hello world');
    });
  });

  describe('getInitials', () => {
    it('should get initials from full name (first char of each word, limited by maxLength)', () => {
      expect(getInitials('John Doe')).toBe('JD');
      expect(getInitials('Alice Bob Charlie')).toBe('AB'); // First 2 of 'ABC'
    });

    it('should handle single name', () => {
      expect(getInitials('John')).toBe('J');
    });

    it('should handle empty string', () => {
      expect(getInitials('')).toBe('');
    });

    it('should uppercase initials', () => {
      expect(getInitials('john doe')).toBe('JD');
    });

    it('should respect custom maxLength', () => {
      expect(getInitials('Alice Bob Charlie', 3)).toBe('ABC');
      expect(getInitials('One Two Three Four', 4)).toBe('OTTF');
    });
  });

  describe('pluralize', () => {
    it('should pluralize correctly (always includes count)', () => {
      expect(pluralize(0, 'item')).toBe('0 items');
      expect(pluralize(1, 'item')).toBe('1 item');
      expect(pluralize(2, 'item')).toBe('2 items');
      expect(pluralize(100, 'item')).toBe('100 items');
    });

    it('should use custom plural form', () => {
      expect(pluralize(0, 'person', 'people')).toBe('0 people');
      expect(pluralize(1, 'person', 'people')).toBe('1 person');
      expect(pluralize(2, 'person', 'people')).toBe('2 people');
    });
  });

  describe('generateId', () => {
    it('should generate random IDs', () => {
      const id1 = generateId();
      const id2 = generateId();
      expect(id1).not.toBe(id2);
    });

    it('should generate IDs with default prefix and length (prefix + hyphen + 8 chars = 11 total)', () => {
      const id = generateId();
      expect(id).toMatch(/^id-[a-z0-9]{8}$/);
      expect(id.length).toBe(11); // 'id' + '-' + 8 chars
    });

    it('should generate IDs with custom prefix and length', () => {
      const id = generateId('test', 10);
      expect(id).toMatch(/^test-[a-z0-9]{10}$/);
      expect(id.length).toBe(15); // 'test' + '-' + 10 chars
    });

    it('should only contain lowercase alphanumeric characters and hyphen', () => {
      const id = generateId('abc', 20);
      expect(id).toMatch(/^abc-[a-z0-9]{20}$/);
    });
  });

  describe('sleep', () => {
    beforeEach(() => {
      vi.useFakeTimers();
    });

    afterEach(() => {
      vi.restoreAllMocks();
    });

    it('should wait for specified milliseconds', async () => {
      const promise = sleep(1000);

      vi.advanceTimersByTime(999);
      expect(promise).toBeInstanceOf(Promise);

      vi.advanceTimersByTime(1);
      await promise;

      expect(true).toBe(true);
    });

    it('should work with zero delay', async () => {
      const promise = sleep(0);
      vi.advanceTimersByTime(0);
      await promise;
      expect(true).toBe(true);
    });
  });
});
