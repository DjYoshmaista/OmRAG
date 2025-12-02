"""
Benchmarks for API Gateway.
"""
import pytest
import httpx
import time

@pytest.mark.benchmark
def test_api_gateway_health_benchmark(benchmark):
    """Benchmark API Gateway health endpoint latency."""
    # Note: This requires the API Gateway to be running at localhost:8000
    url = "http://localhost:8000/health"
    import httpx
    import asyncio
    
    async def fetch_health():
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url)
                return response.status_code
        except:
            return 500

    def run_sync():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(fetch_health())
        finally:
            loop.close()

    # Run benchmark
    benchmark.pedantic(run_sync, rounds=5, iterations=1)

