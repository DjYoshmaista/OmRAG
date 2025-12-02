import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { renderHook, act, waitFor } from '@testing-library/react';
import {
  useDebounce,
  usePrevious,
  useLocalStorage,
  useSessionStorage,
  useIsMounted,
  useInterval,
  useMediaQuery,
  useCopyToClipboard,
} from '../src/hooks';

describe('@omrag/utils - Hooks', () => {
  describe('useDebounce', () => {
    beforeEach(() => {
      vi.useFakeTimers();
    });

    afterEach(() => {
      vi.restoreAllMocks();
    });

    it('should debounce value changes', () => {
      const { result, rerender } = renderHook(
        ({ value, delay }) => useDebounce(value, delay),
        { initialProps: { value: 'initial', delay: 500 } }
      );

      expect(result.current).toBe('initial');

      rerender({ value: 'updated', delay: 500 });
      expect(result.current).toBe('initial');

      act(() => {
        vi.advanceTimersByTime(500);
      });

      expect(result.current).toBe('updated');
    });

    it('should cancel previous timeout on value change', () => {
      const { result, rerender } = renderHook(
        ({ value, delay }) => useDebounce(value, delay),
        { initialProps: { value: 'first', delay: 500 } }
      );

      rerender({ value: 'second', delay: 500 });
      act(() => {
        vi.advanceTimersByTime(250);
      });

      rerender({ value: 'third', delay: 500 });
      act(() => {
        vi.advanceTimersByTime(250);
      });

      expect(result.current).toBe('first');

      act(() => {
        vi.advanceTimersByTime(250);
      });

      expect(result.current).toBe('third');
    });
  });

  describe('usePrevious', () => {
    it('should return previous value', () => {
      const { result, rerender } = renderHook(({ value }) => usePrevious(value), {
        initialProps: { value: 'initial' },
      });

      expect(result.current).toBeUndefined();

      rerender({ value: 'updated' });
      expect(result.current).toBe('initial');

      rerender({ value: 'final' });
      expect(result.current).toBe('updated');
    });

    it('should work with different types', () => {
      const { result, rerender } = renderHook(({ value }) => usePrevious(value), {
        initialProps: { value: 0 },
      });

      expect(result.current).toBeUndefined();

      rerender({ value: 1 });
      expect(result.current).toBe(0);

      rerender({ value: 2 });
      expect(result.current).toBe(1);
    });
  });

  describe('useLocalStorage', () => {
    beforeEach(() => {
      localStorage.clear();
    });

    afterEach(() => {
      localStorage.clear();
    });

    it('should initialize with default value', () => {
      const { result } = renderHook(() => useLocalStorage('test-key', 'default'));
      expect(result.current[0]).toBe('default');
    });

    it('should update localStorage when value changes', () => {
      const { result } = renderHook(() => useLocalStorage('test-key', 'initial'));

      act(() => {
        result.current[1]('updated');
      });

      expect(result.current[0]).toBe('updated');
      expect(localStorage.getItem('test-key')).toBe(JSON.stringify('updated'));
    });

    it('should update value with function', () => {
      const { result } = renderHook(() => useLocalStorage('counter', 0));

      act(() => {
        result.current[1]((prev) => prev + 1);
      });

      expect(result.current[0]).toBe(1);
    });

    it('should remove value from localStorage', () => {
      const { result } = renderHook(() => useLocalStorage('test-key', 'value'));

      act(() => {
        result.current[2]();
      });

      expect(result.current[0]).toBe('value');
      expect(localStorage.getItem('test-key')).toBeNull();
    });

    it('should work with complex objects', () => {
      const initialValue = { name: 'Test', count: 0 };
      const { result } = renderHook(() => useLocalStorage('obj-key', initialValue));

      act(() => {
        result.current[1]({ name: 'Updated', count: 5 });
      });

      expect(result.current[0]).toEqual({ name: 'Updated', count: 5 });
    });
  });

  describe('useSessionStorage', () => {
    beforeEach(() => {
      sessionStorage.clear();
    });

    afterEach(() => {
      sessionStorage.clear();
    });

    it('should initialize with default value', () => {
      const { result } = renderHook(() => useSessionStorage('test-key', 'default'));
      expect(result.current[0]).toBe('default');
    });

    it('should update sessionStorage when value changes', () => {
      const { result } = renderHook(() => useSessionStorage('test-key', 'initial'));

      act(() => {
        result.current[1]('updated');
      });

      expect(result.current[0]).toBe('updated');
      expect(sessionStorage.getItem('test-key')).toBe(JSON.stringify('updated'));
    });

    it('should remove value from sessionStorage', () => {
      const { result } = renderHook(() => useSessionStorage('test-key', 'value'));

      act(() => {
        result.current[2]();
      });

      expect(result.current[0]).toBe('value');
      expect(sessionStorage.getItem('test-key')).toBeNull();
    });
  });

  describe('useIsMounted', () => {
    it('should return true when component is mounted', () => {
      const { result } = renderHook(() => useIsMounted());
      expect(result.current()).toBe(true);
    });

    it('should return false after component unmounts', () => {
      const { result, unmount } = renderHook(() => useIsMounted());
      expect(result.current()).toBe(true);

      unmount();
      expect(result.current()).toBe(false);
    });
  });

  describe('useInterval', () => {
    beforeEach(() => {
      vi.useFakeTimers();
    });

    afterEach(() => {
      vi.restoreAllMocks();
    });

    it('should call callback at specified interval', () => {
      const callback = vi.fn();
      renderHook(() => useInterval(callback, 1000));

      expect(callback).not.toHaveBeenCalled();

      act(() => {
        vi.advanceTimersByTime(1000);
      });
      expect(callback).toHaveBeenCalledTimes(1);

      act(() => {
        vi.advanceTimersByTime(1000);
      });
      expect(callback).toHaveBeenCalledTimes(2);
    });

    it('should not call callback when delay is null', () => {
      const callback = vi.fn();
      renderHook(() => useInterval(callback, null));

      act(() => {
        vi.advanceTimersByTime(5000);
      });

      expect(callback).not.toHaveBeenCalled();
    });

    it('should update interval when delay changes', () => {
      const callback = vi.fn();
      const { rerender } = renderHook(({ delay }) => useInterval(callback, delay), {
        initialProps: { delay: 1000 },
      });

      act(() => {
        vi.advanceTimersByTime(1000);
      });
      expect(callback).toHaveBeenCalledTimes(1);

      rerender({ delay: 500 });
      callback.mockClear();

      act(() => {
        vi.advanceTimersByTime(500);
      });
      expect(callback).toHaveBeenCalledTimes(1);
    });
  });

  describe('useMediaQuery', () => {
    it('should return true when media query matches', () => {
      const matchMediaMock = vi.fn().mockImplementation((query) => ({
        matches: query === '(min-width: 768px)',
        media: query,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
      }));
      vi.stubGlobal('matchMedia', matchMediaMock);

      const { result } = renderHook(() => useMediaQuery('(min-width: 768px)'));
      expect(result.current).toBe(true);
    });

    it('should return false when media query does not match', () => {
      const matchMediaMock = vi.fn().mockImplementation((query) => ({
        matches: false,
        media: query,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
      }));
      vi.stubGlobal('matchMedia', matchMediaMock);

      const { result } = renderHook(() => useMediaQuery('(min-width: 768px)'));
      expect(result.current).toBe(false);
    });
  });

  describe('useCopyToClipboard', () => {
    it('should copy text to clipboard and set copied to true', async () => {
      const writeTextMock = vi.fn().mockResolvedValue(undefined);
      Object.defineProperty(navigator, 'clipboard', {
        value: {
          writeText: writeTextMock,
        },
        writable: true,
        configurable: true,
      });

      const { result } = renderHook(() => useCopyToClipboard());
      const [, copy] = result.current;

      expect(result.current[0]).toBe(false); // Initially not copied

      await act(async () => {
        await copy('test text');
      });

      expect(writeTextMock).toHaveBeenCalledWith('test text');
      expect(result.current[0]).toBe(true); // Returns boolean, not text
    });

    it('should handle clipboard write errors and set copied to false', async () => {
      const writeTextMock = vi.fn().mockRejectedValue(new Error('Clipboard error'));
      Object.defineProperty(navigator, 'clipboard', {
        value: {
          writeText: writeTextMock,
        },
        writable: true,
        configurable: true,
      });

      const { result } = renderHook(() => useCopyToClipboard());
      const [, copy] = result.current;

      await act(async () => {
        await copy('test text');
      });

      expect(result.current[0]).toBe(false); // Error sets copied to false
    });

    it('should clear copied flag after 2 second timeout', async () => {
      vi.useFakeTimers();
      const writeTextMock = vi.fn().mockResolvedValue(undefined);
      Object.defineProperty(navigator, 'clipboard', {
        value: {
          writeText: writeTextMock,
        },
        writable: true,
        configurable: true,
      });

      const { result } = renderHook(() => useCopyToClipboard());
      const [, copy] = result.current;

      await act(async () => {
        await copy('test text');
      });

      expect(result.current[0]).toBe(true); // Set to true after copy

      // Advance timers and run all pending timers
      await act(async () => {
        vi.advanceTimersByTime(2000);
        await vi.runAllTimersAsync();
      });

      expect(result.current[0]).toBe(false); // Cleared after 2s

      vi.useRealTimers();
    });
  });
});
