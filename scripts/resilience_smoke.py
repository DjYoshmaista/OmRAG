#!/usr/bin/env python
"""
Resilience smoke runner.

Performs lightweight health checks and optional burst requests against core services.
Use this to exercise Phase 10 hardening changes without heavy load tooling.
"""
import asyncio
import os
from typing import List

import httpx


# Default endpoints to probe; override with RESILIENCE_ENDPOINTS (comma-separated URLs)
DEFAULT_ENDPOINTS = [
    "http://localhost:8013/health",  # auth-service
    "http://localhost:8010/health",  # meta-planner
    "http://localhost:8011/health",  # executor
    "http://localhost:8004/health",  # episodic-memory
    "http://localhost:8005/health",  # semantic-memory
    "http://localhost:8006/health",  # caching-service
    "http://localhost:8014/health",  # llm-config
]


async def probe(url: str, client: httpx.AsyncClient) -> bool:
    try:
        resp = await client.get(url, timeout=5.0)
        ok = resp.status_code == 200
        if not ok:
            print(f"[FAIL] {url} -> {resp.status_code}")
        return ok
    except Exception as e:
        print(f"[ERROR] {url} -> {e}")
        return False


async def burst(url: str, client: httpx.AsyncClient, count: int = 5) -> None:
    tasks = [probe(url, client) for _ in range(count)]
    await asyncio.gather(*tasks)


async def main() -> None:
    endpoints_env = os.getenv("RESILIENCE_ENDPOINTS")
    endpoints: List[str] = (
        [e.strip() for e in endpoints_env.split(",") if e.strip()]
        if endpoints_env
        else DEFAULT_ENDPOINTS
    )
    burst_count = int(os.getenv("RESILIENCE_BURST", "3"))

    print(f"[INFO] Probing {len(endpoints)} endpoints; burst={burst_count}")
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(*[probe(e, client) for e in endpoints])
        print(
            f"[INFO] Health summary: {sum(results)}/{len(results)} OK "
            f"({len(results) - sum(results)} failed)"
        )

        if burst_count > 0:
            print("[INFO] Running burst probes...")
            await asyncio.gather(*[burst(e, client, burst_count) for e in endpoints])
            print("[INFO] Burst probes completed")


if __name__ == "__main__":
    asyncio.run(main())
