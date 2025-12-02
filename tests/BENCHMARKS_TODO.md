# Benchmarks TODO List

Currently, the project lacks a dedicated benchmarking suite. The following benchmarks are required to establish performance baselines.

## Framework
- [ ] Select benchmarking tool: Suggest `locust` for load testing and `pytest-benchmark` for micro-benchmarks.
- [ ] Create `tests/benchmarks/` directory structure.

## Service-Level Benchmarks

### API Gateway (Zig)
- [ ] **Latency**: Request routing overhead.
- [ ] **Throughput**: Max requests/sec with dummy downstream.

### Vector Store Service (Milvus)
- [ ] **Ingestion**: Vectors/sec insertion rate.
- [ ] **Search**: Latency p95/p99 for 10k, 100k, 1M vectors.
- [ ] **Concurrent Search**: Throughput under load.

### Memory Services
- [ ] **Working Memory**: Read/Write latency (Redis).
- [ ] **Episodic Memory**: Episode retrieval latency by similarity.
- [ ] **Consolidation**: Time to cluster N episodes.

### Executor Service
- [ ] **Plan Execution**: End-to-end latency for simple vs complex plans.

## Phase 8.5 Benchmarks
- [ ] **LLM Config**: Config retrieval latency under high concurrency.
- [ ] **Training Service**: Simulator steps/sec (CPU overhead).

## Load Testing
- [ ] Create a "Critical Path" load test: Problem -> Plan -> Execute -> Memory Store.
- [ ] Define baseline targets (e.g., <500ms p95 latency for API Gateway).
