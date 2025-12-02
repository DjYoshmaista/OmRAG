"""
Micro-benchmarks for Cache Operations (LRU).
"""
import pytest
from collections import OrderedDict

class SimpleLRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

@pytest.fixture
def lru_cache():
    cache = SimpleLRUCache(capacity=1000)
    # Fill partially
    for i in range(500):
        cache.put(f"key_{i}", i)
    return cache

@pytest.mark.benchmark
def test_lru_put(benchmark, lru_cache):
    def op():
        lru_cache.put("new_key", 1)
    benchmark(op)

@pytest.mark.benchmark
def test_lru_get_hit(benchmark, lru_cache):
    lru_cache.put("hit_key", 100)
    def op():
        lru_cache.get("hit_key")
    benchmark(op)

@pytest.mark.benchmark
def test_lru_get_miss(benchmark, lru_cache):
    def op():
        lru_cache.get("missing_key")
    benchmark(op)
