"""
Micro-benchmarks for Serialization Formats.
"""
import pytest
import json
import msgpack
import pickle
import gzip
from dataclasses import dataclass, asdict

@dataclass
class SampleData:
    id: str
    name: str
    values: list
    metadata: dict

@pytest.fixture
def sample_data():
    return {
        "id": "1234567890",
        "name": "Test Object",
        "values": [1.1, 2.2, 3.3, 4.4, 5.5] * 100, # Larger list
        "metadata": {"key": "value", "tags": ["a", "b", "c"] * 10}
    }

@pytest.mark.benchmark
def test_json_dumps(benchmark, sample_data):
    benchmark(json.dumps, sample_data)

@pytest.mark.benchmark
def test_json_loads(benchmark, sample_data):
    serialized = json.dumps(sample_data)
    benchmark(json.loads, serialized)

@pytest.mark.benchmark
def test_msgpack_packb(benchmark, sample_data):
    benchmark(msgpack.packb, sample_data)

@pytest.mark.benchmark
def test_msgpack_unpackb(benchmark, sample_data):
    serialized = msgpack.packb(sample_data)
    benchmark(msgpack.unpackb, serialized)

@pytest.mark.benchmark
def test_pickle_dumps(benchmark, sample_data):
    benchmark(pickle.dumps, sample_data)

@pytest.mark.benchmark
def test_msgpack_zlib(benchmark, sample_data):
    def pack_compress(data):
        return gzip.compress(msgpack.packb(data))
    benchmark(pack_compress, sample_data)
