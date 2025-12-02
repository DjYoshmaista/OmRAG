"""
Micro-benchmarks for Token Bucket Rate Limiter.
"""
import pytest
import time
import threading

class TokenBucket:
    def __init__(self, capacity, refill_rate):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate
        self.last_refill = time.time()
        self.lock = threading.Lock()

    def consume(self, tokens=1):
        with self.lock:
            now = time.time()
            elapsed = now - self.last_refill
            refill = elapsed * self.refill_rate
            self.tokens = min(self.capacity, self.tokens + refill)
            self.last_refill = now
            
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False

@pytest.fixture
def bucket():
    return TokenBucket(capacity=100, refill_rate=10)

@pytest.mark.benchmark
def test_token_bucket_consume(benchmark, bucket):
    benchmark(bucket.consume, 1)

@pytest.mark.benchmark
def test_token_bucket_consume_high_load(benchmark, bucket):
    # Simulation of rapid consumption
    def burst_consume():
        for _ in range(100):
            bucket.consume(1)
    benchmark(burst_consume)
