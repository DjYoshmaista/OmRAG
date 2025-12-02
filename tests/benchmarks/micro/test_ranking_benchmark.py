"""
Micro-benchmarks for Ranking Algorithms.
"""
import pytest
import random

# Simulate documents with scores
@pytest.fixture
def scored_docs():
    return [{"id": i, "score": random.random()} for i in range(1000)]

def sort_by_score(docs):
    return sorted(docs, key=lambda x: x["score"], reverse=True)

def sort_by_score_inplace(docs):
    docs.sort(key=lambda x: x["score"], reverse=True)
    return docs

@pytest.mark.benchmark
def test_sort_ranking(benchmark, scored_docs):
    # Benchmark python's Timsort
    benchmark(sort_by_score, scored_docs)

@pytest.mark.benchmark
def test_sort_ranking_inplace(benchmark, scored_docs):
    # Benchmark inplace sort
    # Note: this modifies the fixture list, so we copy it inside
    docs_copy = scored_docs.copy()
    benchmark(sort_by_score_inplace, docs_copy)
