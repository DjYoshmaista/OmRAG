# Session Notes (2026-02-03)

Purpose: record decisions and changes related to build slimming, resource tiers, and deployment configuration.

## User Decisions
- venv/ should remain local only (not tracked in git) but must be created in scripts/install.sh.
- Default embedding model: sentence-transformers/all-MiniLM-L6-v2.
- Linux only for Intel GPU support for now.
- User should select backends during install/runtime.
- Add docker-compose.prod.yml (no bind mounts); keep dev compose with bind mounts.
- Low HDD extreme measures postponed; do not disable cache or truncate model behavior now.
- Quantization: choose the most efficient and easiest path to implement.

## Implemented Changes (already in repo)
- Added .dockerignore to exclude large build context artifacts.
- Split dev/test deps out of service requirements into requirements-dev.txt.
- Added shared/utils/python/requirements-dev.txt; removed test deps from shared utils runtime.
- Converted caching_service and memory_manager_service Dockerfiles to multi-stage.
- Slimmed consolidation_service runtime base image.
- Optimized Zig build flags for size in api_gateway Dockerfile.

## Pending Work
- Create docker-compose.prod.yml without bind mounts.
- Add install.sh prompts for backend selection and resource tiers.
- Create requirements-ml-lite.txt and requirements-ml-intel.txt and update install.sh.
- Add embedding quantization configuration and tie to resource tiers.
- Add Intel GPU support documentation and config wiring.

## Notes
- Current Dockerfiles do not bake model weights into images; embedding models are downloaded at runtime into volume cache.
- 5-bit/6-bit quantization is not standard in common tooling; likely to use 4-bit/8-bit first.

