# STRETCH_GOALS.md

Aspirational targets for an ideal, fully matured O-RAG system. These items are out of current scope or still unimplemented; treat them as stretch goals for future phases.

## Authentication & Security
- Live OAuth provider verification against Google/GitHub using the published setup guide (production callback domains, consent screen review, automated provider health checks).
- Additional OAuth providers (Microsoft, Okta, Apple) with pluggable discovery and JWKS caching.
- WebAuthn/FIDO2 support for phishing-resistant MFA.
- Adaptive risk-based auth (IP/device reputation, impossible travel detection).
- SSO/SAML bridge for enterprise tenants.

## Production Hardening (Phase 10+)
- Chaos/resilience testing playbooks (network partitions, Redis/Milvus outages, slow downstreams).
- Automated load testing baselines per tier (auth, gateway, vector store, meta-planner).
- Error budget/SLO definitions with alerting tied to user journeys.
- Blue/green or canary deployment workflows with automatic rollback.
- Secrets management via Vault/KMS (no .env reliance).

## Performance & Scaling
- Horizontal autoscaling policies for each service (CPU/RPS/queue depth) with load-shedding.
- Vector index warmup/preloading and tiered caches for hot embeddings.
- Batch pipelines for consolidation/distillation with backpressure-aware queues.
- GPU/accelerator offload for embeddings and LLM calls; fallbacks to CPU.
- End-to-end latency budgets per request class with profiling hooks.

## Reliability & Operations
- Disaster recovery runbooks and automated backups for Milvus/Redis (snapshots + restore drills).
- Multi-region active-active or active-passive deployment strategy.
- Full observability as code: dashboards, alerts, and recording rules versioned and tested.
- Synthetic monitoring (probes) for critical workflows (auth flow, plan→execute→store).

## Data & Privacy
- Tenant-aware data isolation (logical and network-level) with per-tenant keys.
- Data retention and purging policies for episodes, principles, and logs.
- PII tagging and redaction in logs/metrics; DLP hooks on ingress.
- Audit trails for admin actions and security-sensitive events.

## Developer Experience
- First-class SDKs (Python/TypeScript/Go) and CLI for agent orchestration and auth flows.
- Local “one-click” dev env with seeded data and mock providers (OAuth, Milvus, Redis).
- Contract tests for inter-service APIs (schema evolution safeguards).
- Golden-path examples and notebooks for common workflows.

## Product/UX
- UI for auth self-service (MFA enrollment, API key management, OAuth linking).
- Admin console for rate limit tiers, service health, and policy management.
- Rich plan visualization (meta-planner outputs, execution traces, and retrieval context).
