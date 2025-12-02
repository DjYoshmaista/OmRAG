"""
Micro-benchmarks for Embedding Generation (Mocked).
"""
import pytest
import time
import numpy as np

# Mock an embedding model (e.g. ONNX or PyTorch)
class MockEmbeddingModel:
    def __init__(self, dim=768, latency_ms=10):
        self.dim = dim
        self.latency_s = latency_ms / 1000.0

    def encode(self, text):
        # Simulate processing time
        time.sleep(self.latency_s)
        return np.random.rand(self.dim)

    def encode_batch(self, texts):
        # Simulate batch processing optimization (0.8x per item)
        time.sleep(self.latency_s * len(texts) * 0.8)
        return np.random.rand(len(texts), self.dim)

@pytest.fixture
def model():
    return MockEmbeddingModel(latency_ms=5)

@pytest.mark.benchmark
def test_embedding_single(benchmark, model):
    text = "This is a test sentence for embedding generation."
    benchmark(model.encode, text)

@pytest.mark.benchmark
def test_embedding_batch_10(benchmark, model):
    texts = ["Sentence number " + str(i) for i in range(10)]
    benchmark(model.encode_batch, texts)
