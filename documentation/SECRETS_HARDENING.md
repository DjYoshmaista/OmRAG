# SECRETS_HARDENING.md

Guidelines for handling secrets/config in O-RAG (Phase 10+).

## Principles
- No default/shared secrets in production.
- Prefer external secret stores (Vault/KMS/SM) over .env files.
- Fail fast on missing critical configuration.
- Least-privilege and short-lived credentials wherever supported.

## Current State
- Auth JWT secret and OAuth client secrets are sourced from environment variables/.env in dev/test.
- Encryption keys (LLM Config) are generated when missing; persistent keys should be injected in prod.
- Redis/Milvus endpoints are configured via environment variables; no credentials by default.
- Optional fail-fast flags added:
  - `AUTH_FAIL_ON_DEFAULT_SECRET=true` to block startup if the default JWT secret is present.
  - `LLM_CONFIG_FAIL_ON_DEFAULT_KEY=true` to require an encryption key.
  - `META_PLANNER_FAIL_ON_MISSING_LLM_KEY=true` and `CONSOLIDATION_FAIL_ON_MISSING_LLM_KEY=true` to require LLM API keys when using non-template providers.

## Recommended Actions
- Move sensitive values (JWT secret, OAuth client secrets, encryption keys) to a secret store and mount/inject at runtime.
- Add CI checks to prevent committing .env files and to ensure required vars are set for prod deploys.
- Rotate secrets regularly; document rotation playbooks (JWT secret rotation requires token invalidation strategy).
- Use per-environment values (dev/test/stage/prod) with distinct secrets.

## Minimum Required Env (prod)
- `AUTH_JWT__SECRET_KEY`
- `AUTH_OAUTH__GOOGLE_CLIENT_ID`, `AUTH_OAUTH__GOOGLE_CLIENT_SECRET` (if Google enabled)
- `AUTH_OAUTH__GITHUB_CLIENT_ID`, `AUTH_OAUTH__GITHUB_CLIENT_SECRET` (if GitHub enabled)
- `LLM_CONFIG_SERVICE_ENCRYPTION_KEY` (persistent)
- Redis/Milvus credentials if secured

## Future (Stretch)
- Integrate Vault/KMS for secret management and key rotation.
- Service identity (mTLS) and per-service credentials instead of shared secrets.
