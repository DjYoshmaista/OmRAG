import asyncio
import pytest

from shared.utils.python.circuit_breaker import AsyncCircuitBreaker, CircuitOpenError


@pytest.mark.asyncio
async def test_circuit_closes_after_success():
    breaker = AsyncCircuitBreaker(failure_threshold=2, recovery_timeout=0.1)

    async def ok():
        return "ok"

    result = await breaker.call(ok)
    assert result == "ok"
    assert breaker.state == "closed"


@pytest.mark.asyncio
async def test_circuit_opens_and_recovers():
    breaker = AsyncCircuitBreaker(failure_threshold=1, recovery_timeout=0.1)

    async def fail():
        raise RuntimeError("boom")

    # First failure opens circuit
    with pytest.raises(RuntimeError):
        await breaker.call(fail)
    assert breaker.state == "open"

    # Subsequent call while open should raise CircuitOpenError
    with pytest.raises(CircuitOpenError):
        await breaker.call(fail)

    # Wait for recovery window, then half-open allows a success to close
    await asyncio.sleep(0.11)
    async def ok():
        return "ok"
    result = await breaker.call(ok)
    assert result == "ok"
    assert breaker.state == "closed"
