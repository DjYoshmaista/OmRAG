# AGENTS Status Guide

## Where we are
- Phase 9 (Advanced Authentication) is in progress: 11/18 tasks complete (~61%) per the latest conversation. Prior documentation marks Phase 8 as complete with 100% integration test pass; use those as baselines but they are stale relative to the new auth work.
- Implemented since Phase 9 kickoff: TOTP-based MFA enrollment/verification (services/auth_service/mfa.py and related endpoints), sliding window rate limiting using Redis sorted sets + Lua with tiered limits (user/API key/service), rate limit middleware emitting X-RateLimit-* + Retry-After, and an internal /api/v1/internal/rate-limit endpoint.
- Core system from Phases 1-8 remains the foundation (13 services, docker-compose orchestration, monitoring). Reference documentation/PROJECT_STATE.md, documentation/DEVELOPMENT_ROADMAP.md, and documentation/SESSION_10_SUMMARY.md for the last fully synced status; they do not yet include the new Phase 9 progress.
- Gaps noted in the snippet: integration tests for OAuth, API keys, MFA, and rate limiting are still outstanding; documentation updates and an OAuth setup guide are pending. Auth README still lists API keys as unchecked, so confirm current implementation vs. docs.

## What’s next
- Finish Phase 9 verification and docs:
  - Add/extend integration tests that cover OAuth providers, API key authentication paths, MFA enroll/verify/disable flows, rate limit middleware headers + 429 handling, and the internal rate-limit endpoint.
  - Write the OAuth setup guide (provider registration, redirect URIs, required secrets) and refresh state docs (README.md status, documentation/PROJECT_STATE.md, documentation/DEVELOPMENT_PROGRESS.md, TODO.md, services/auth_service/README.md) to reflect MFA + rate limiting completion and current Phase 9 progress.
- Validate runtime behavior end-to-end:
  - Bring up the stack with docker-compose, seed test OAuth/API key secrets, run the updated integration suite, and verify tiered limits (free/premium/admin/service) plus headers.
- Backfill any missing Phase 9 feature work:
  - Cross-check API key/OAuth implementations against documentation/PHASES_9_13_IMPLEMENTATION_PLAN.md and complete any remaining CRUD or middleware hooks before locking tests.

## How to execute
- Use documentation/PHASES_9_13_IMPLEMENTATION_PLAN.md as the task map; treat documentation/PROJECT_STATE.md and documentation/DEVELOPMENT_ROADMAP.md as baselines that need updating to the current Phase 9 reality.
- Testing workflow: start docker-compose, then run targeted pytest suites (services/auth_service/tests for unit-level coverage, tests/integration for cross-service flows). Add new cases alongside code changes.
- Documentation workflow: update high-level status (badges/phase counts), auth feature sections (MFA, OAuth, API keys, rate limiting), and add the OAuth setup guide referenced in the remaining Phase 9 tasks.
- Definition of done for Phase 9: integration coverage for OAuth/API keys/MFA/rate limiting is passing, headers/429 behavior verified, and docs/setup guides reflect the new capabilities.
