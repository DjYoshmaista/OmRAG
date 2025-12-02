# RESILIENCE_PLAYBOOK.md

Operational hardening steps for O-RAG. Use these checklists to exercise Phase 10 (Production Hardening) scenarios.

## Chaos / Failure Drills
- Redis outage: stop `orag-redis` for 30s, verify services degrade gracefully (circuit breakers) and recover without manual intervention.
- Milvus latency: inject 500–1000ms delay on `orag-milvus` network (tc/netem), observe vector store and dependent services back off and recover.
- Episodic/Semantic memory 5xx: simulate with a proxy returning 500s, confirm Meta-Planner retries/backoff and fallback plan generation.
- Auth service restart: restart `orag-auth`, verify token issuance/verification resumes and other services handle transient failures.
- Prometheus/Loki blip: briefly block network to monitoring endpoints and ensure monitoring-aggregator retry/circuit logic returns a safe response (not a crash).
- Scripted drill helper: `python scripts/chaos_drills.py --containers redis milvus-standalone --delay-ms 120 --loss-pct 0.5` (add `--apply` to execute; otherwise prints commands).

## Load / Soak Tests
- Run `pytest -m benchmark` to get micro-bench baselines; track regression over time.
- Execute integration suite under load: `pytest -v tests/integration --maxfail=1 --dist=loadscope -n auto`.
- API gateway RPS smoke: simple `hey`/`wrk` against health/auth endpoints to validate pods/containers don’t OOM or thrash.
- Long-running soak: 1–2 hour run of representative flows (auth → plan → execute → store) at modest RPS to surface leaks.

## SLO / Error Budget Sketch
- Availability: 99.5% per month for public endpoints (auth, gateway).
- Latency P95 targets: auth 300ms, meta-planner 800ms, executor 1.2s (excluding tool execution time).
- Error budget alerts: page when 20% of monthly budget is consumed in 24h; ticket when 10% in 24h.

## Secrets / Config
- No default secrets in production; all secrets from Vault/KMS (planned). For now, ensure `.env` is not committed and prod values come from environment/secret store.
- Validate critical env at startup (SECRET_KEY, Redis/Milvus endpoints); fail fast if missing.

## Observability Checks
- Dashboards/alerts up-to-date with retry/backoff metrics and circuit states where available.
- Synthetic probes for: auth login, plan creation, metrics/health endpoints.

## Recovery / DR
- Backup cadence: Milvus and Redis snapshots; test restore monthly.
- Documented runbooks: restart order, cache warmups, index preload steps.

## Quick Commands
- Restart a service: `docker compose restart auth-service meta-planner-service`
- Tail logs: `docker logs -f orag-meta-planner`
- Health check: `curl -I http://localhost:8080/health`
