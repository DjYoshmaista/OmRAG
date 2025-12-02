import { describe, it, expect } from 'vitest';
import {
  cn,
  formatFileSize,
  formatRelativeTime,
  truncate,
  debounce,
  getInitials,
  getStatusColor,
} from '../src/lib/utils';

describe('@omrag/ui - Utils', () => {
  describe('cn (className merger)', () => {
    it('should merge class names', () => {
      const result = cn('class1', 'class2');
      expect(result).toContain('class1');
      expect(result).toContain('class2');
    });

    it('should handle conditional classes', () => {
      const result = cn('base', false && 'hidden', true && 'visible');
      expect(result).toContain('base');
      expect(result).toContain('visible');
      expect(result).not.toContain('hidden');
    });

    it('should merge Tailwind classes correctly', () => {
      const result = cn('p-4', 'p-8');
      // tailwind-merge should keep only p-8
      expect(result).toContain('p-8');
    });

    it('should handle undefined and null', () => {
      const result = cn('class1', undefined, null, 'class2');
      expect(result).toContain('class1');
      expect(result).toContain('class2');
    });
  });

  describe('formatFileSize', () => {
    it('should format bytes', () => {
      expect(formatFileSize(0)).toBe('0 Bytes');
      expect(formatFileSize(500)).toBe('500 Bytes');
      expect(formatFileSize(1023)).toBe('1023 Bytes');
    });

    it('should format kilobytes', () => {
      expect(formatFileSize(1024)).toBe('1 KB');
      expect(formatFileSize(1536)).toBe('1.5 KB');
    });

    it('should format megabytes', () => {
      expect(formatFileSize(1024 * 1024)).toBe('1 MB');
      expect(formatFileSize(1024 * 1024 * 2.5)).toBe('2.5 MB');
    });

    it('should format gigabytes', () => {
      expect(formatFileSize(1024 * 1024 * 1024)).toBe('1 GB');
    });

    it('should format terabytes', () => {
      expect(formatFileSize(1024 * 1024 * 1024 * 1024)).toBe('1 TB');
    });
  });

  describe('formatRelativeTime', () => {
    it('should format seconds ago (recent past)', () => {
      const date = new Date(Date.now() - 30 * 1000); // 30 seconds ago
      const result = formatRelativeTime(date);
      expect(result).toBe('just now'); // < 60 seconds
    });

    it('should format minutes ago', () => {
      const date = new Date(Date.now() - 5 * 60 * 1000); // 5 minutes ago
      const result = formatRelativeTime(date);
      expect(result).toBe('5 minutes ago');
    });

    it('should format hours ago', () => {
      const date = new Date(Date.now() - 2 * 60 * 60 * 1000); // 2 hours ago
      const result = formatRelativeTime(date);
      expect(result).toBe('2 hours ago');
    });

    it('should format days ago', () => {
      const date = new Date(Date.now() - 2 * 24 * 60 * 60 * 1000); // 2 days ago
      const result = formatRelativeTime(date);
      expect(result).toBe('2 days ago');
    });

    it('should format weeks ago (shows date)', () => {
      const date = new Date(Date.now() - 60 * 24 * 60 * 60 * 1000); // 60 days ago
      const result = formatRelativeTime(date);
      // After 1 week, formatRelativeTime returns toLocaleDateString()
      expect(result).toMatch(/\d/); // Contains digits (date format)
    });

    it('should handle just now', () => {
      const date = new Date(Date.now() - 5 * 1000); // 5 seconds ago
      const result = formatRelativeTime(date);
      expect(result).toBe('just now');
    });

    it('should accept string dates', () => {
      const date = new Date(Date.now() - 5 * 60 * 1000); // 5 minutes ago
      const result = formatRelativeTime(date.toISOString());
      expect(result).toBe('5 minutes ago');
    });
  });

  describe('truncate', () => {
    it('should truncate long strings', () => {
      const long = 'This is a very long string that should be truncated';
      // truncate takes maxLength chars then adds '...'
      expect(truncate(long, 20)).toBe('This is a very long ...');
    });

    it('should not truncate short strings', () => {
      const short = 'Short';
      expect(truncate(short, 20)).toBe('Short');
    });

    it('should handle exact length', () => {
      const exact = 'Exactly twenty chars';
      expect(truncate(exact, 20)).toBe('Exactly twenty chars');
    });

    it('should truncate when text is longer than maxLength', () => {
      const text = 'a'.repeat(100);
      const result = truncate(text, 50);
      expect(result.endsWith('...')).toBe(true);
      expect(result.length).toBe(53); // 50 + '...'
    });
  });

  describe('debounce', () => {
    it('should debounce function calls', (done) => {
      let callCount = 0;
      const fn = () => callCount++;
      const debounced = debounce(fn, 100);

      debounced();
      debounced();
      debounced();

      expect(callCount).toBe(0);

      setTimeout(() => {
        expect(callCount).toBe(1);
        done();
      }, 150);
    });

    it('should call with latest arguments', (done) => {
      let value = '';
      const fn = (val: string) => {
        value = val;
      };
      const debounced = debounce(fn, 100);

      debounced('first');
      debounced('second');
      debounced('third');

      setTimeout(() => {
        expect(value).toBe('third');
        done();
      }, 150);
    });
  });

  describe('getInitials', () => {
    it('should get initials from full name', () => {
      expect(getInitials('John Doe')).toBe('JD');
      // getInitials takes first letter of every word, then slices to 2
      expect(getInitials('Alice Bob Charlie')).toBe('AB'); // ABC -> AB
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
  });

  describe('getStatusColor', () => {
    it('should return success for positive statuses', () => {
      expect(getStatusColor('success')).toBe('success');
      expect(getStatusColor('completed')).toBe('success');
      expect(getStatusColor('active')).toBe('success');
      expect(getStatusColor('healthy')).toBe('success');
      expect(getStatusColor('running')).toBe('success');
    });

    it('should return warning for warning statuses', () => {
      expect(getStatusColor('warning')).toBe('warning');
      expect(getStatusColor('pending')).toBe('warning');
      expect(getStatusColor('degraded')).toBe('warning');
    });

    it('should return error for error statuses', () => {
      expect(getStatusColor('error')).toBe('error');
      expect(getStatusColor('failed')).toBe('error');
      expect(getStatusColor('unhealthy')).toBe('error');
      expect(getStatusColor('stopped')).toBe('error');
    });

    it('should return info for info statuses', () => {
      expect(getStatusColor('info')).toBe('info');
      expect(getStatusColor('processing')).toBe('info');
      expect(getStatusColor('queued')).toBe('info');
    });

    it('should return default for unknown statuses', () => {
      expect(getStatusColor('unknown')).toBe('default');
      expect(getStatusColor('custom-status')).toBe('default');
    });

    it('should be case insensitive', () => {
      expect(getStatusColor('SUCCESS')).toBe('success');
      expect(getStatusColor('Warning')).toBe('warning');
      expect(getStatusColor('ERROR')).toBe('error');
    });
  });
});
