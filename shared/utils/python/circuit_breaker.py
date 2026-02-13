"""
Simple async circuit breaker with configurable thresholds and recovery timeout.

Intended for wrapping outbound I/O (e.g., HTTP calls) to prevent cascading
failures. Usage:

    breaker = AsyncCircuitBreaker()
    await breaker.call(lambda: client.get(url))
"""

import asyncio
import time
from typing import Awaitable, Callable, Iterable, Optional, Tuple, Type


class CircuitOpenError(Exception):
    """Raised when the circuit is open and calls are short-circuited."""


class AsyncCircuitBreaker:
    """Minimal async circuit breaker with half-open recovery and hooks."""

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 30.0,
        success_threshold: int = 1,
        expected_exceptions: Iterable[Type[BaseException]] = (Exception,),
        on_state_change: Optional[Callable[[str, str], None]] = None,
        on_failure: Optional[Callable[[BaseException], None]] = None,
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.success_threshold = success_threshold
        self.expected_exceptions: Tuple[Type[BaseException], ...] = tuple(
            expected_exceptions
        )
        self.on_state_change = on_state_change
        self.on_failure = on_failure

        self.state: str = "closed"  # closed, open, half-open
        self.failure_count: int = 0
        self.success_count: int = 0
        self.opened_at: Optional[float] = None
        self._lock = asyncio.Lock()

    async def call(self, func: Callable[[], Awaitable]):
        """Execute an awaitable function under circuit breaker protection."""
        await self._precheck()

        try:
            result = await func()
            await self._on_success()
            return result
        except self.expected_exceptions as exc:
            await self._on_failure(exc)
            raise

    async def _precheck(self):
        async with self._lock:
            if self.state == "open":
                if self.opened_at is None:
                    raise CircuitOpenError("Circuit open")
                elapsed = time.time() - self.opened_at
                if elapsed >= self.recovery_timeout:
                    await self._transition("half-open")
                    self.success_count = 0
                else:
                    raise CircuitOpenError("Circuit open; in cool-down")

    async def _on_success(self):
        async with self._lock:
            if self.state == "half-open":
                self.success_count += 1
                if self.success_count >= self.success_threshold:
                    self._reset()
                    await self._transition("closed")
            else:
                self._reset()

    async def _on_failure(self, exc: BaseException):
        async with self._lock:
            self.failure_count += 1
            if self.on_failure:
                try:
                    self.on_failure(exc)
                except Exception:
                    pass

            should_open = self.state == "half-open" or self.failure_count >= self.failure_threshold
            if should_open:
                self.opened_at = time.time()
                self.success_count = 0
                await self._transition("open")

    async def _transition(self, new_state: str):
        old = self.state
        self.state = new_state
        if self.on_state_change:
            try:
                self.on_state_change(old, new_state)
            except Exception:
                pass

    def _reset(self):
        self.failure_count = 0
        self.success_count = 0
        self.opened_at = None
