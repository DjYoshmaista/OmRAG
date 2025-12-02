"""
Micro-benchmarks for Vector Operations.
"""
import pytest
import numpy as np
import math
import time

# Simple python implementations for baseline
def py_dot_product(a, b):
    return sum(x * y for x, y in zip(a, b))

def py_cosine_similarity(a, b):
    dot = py_dot_product(a, b)
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    return dot / (norm_a * norm_b)

# Numpy implementations
def np_dot_product(a, b):
    return np.dot(a, b)

def np_cosine_similarity(a, b):
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    return np.dot(a, b) / (norm_a * norm_b)

@pytest.fixture
def vectors():
    dim = 768 # Standard embedding dimension
    a = np.random.rand(dim).tolist()
    b = np.random.rand(dim).tolist()
    return a, b

@pytest.mark.benchmark
def test_python_dot_product(benchmark, vectors):
    a, b = vectors
    benchmark(py_dot_product, a, b)

@pytest.mark.benchmark
def test_numpy_dot_product(benchmark, vectors):
    a, b = vectors
    a_np = np.array(a)
    b_np = np.array(b)
    benchmark(np_dot_product, a_np, b_np)

@pytest.mark.benchmark
def test_python_cosine_similarity(benchmark, vectors):
    a, b = vectors
    benchmark(py_cosine_similarity, a, b)

@pytest.mark.benchmark
def test_numpy_cosine_similarity(benchmark, vectors):
    a, b = vectors
    a_np = np.array(a)
    b_np = np.array(b)
    benchmark(np_cosine_similarity, a_np, b_np)
