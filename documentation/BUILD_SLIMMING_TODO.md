# Build Slimming TODO

Date: 2026-02-03
Owner: Codex / Project Maintainers

Goal: reduce built/deployed footprint while keeping functionality intact; target <15GB where possible.

## Context
- venv/ should NOT be tracked in git, but must be created by scripts/install.sh.
- Default embedding model: sentence-transformers/all-MiniLM-L6-v2.
- Linux only for Intel GPU support in the near term.
- User should choose which backends to include at install/runtime.
- Add docker-compose.prod.yml (no bind mounts), keep dev compose with bind mounts.
- Quantization tiers requested, but implement the easiest/most stable approach first.

## Completed (2026-02-03)
- Added .dockerignore to exclude large build context artifacts.
- Split dev/test deps out of service requirements into requirements-dev.txt files.
- Added shared/utils/python/requirements-dev.txt; removed test deps from shared utils runtime.
- Converted caching_service and memory_manager_service Dockerfiles to multi-stage.
- Slimmed consolidation_service runtime base image.
- Optimized Zig build flags for size in api_gateway Dockerfile.

## Next Steps
### Phase A: Production Compose and Profiles
- [ ] Add docker-compose.prod.yml without bind mounts.
- [ ] Add profiles/embedding.env and wire env_file into compose (dev + prod).
- [ ] Document dev vs prod compose usage in documentation/DOCKER.md.

### Phase B: Install Script Resource Tiers
- [ ] Extend scripts/install.sh with backend selection prompts (CUDA / Intel XPU / CPU-only).
- [ ] Add Low VRAM / Low RAM / Low HDD prompts.
- [ ] Add requirements-ml-lite.txt (CPU + minimal deps).
- [ ] Add requirements-ml-intel.txt (Intel oneAPI/IPEX as optional).
- [ ] Add requirements-ml-full.txt (current requirements-ml.txt, rename and update references).

### Phase C: Embedding Quantization and Config
- [ ] Add quantization config in services/embedding_service/config.py (bits + backend).
- [ ] Apply quantization in embedder.py for supported backends (prefer 4-bit/8-bit).
- [ ] Document how quantization tiers map to Low VRAM/RAM flags.
- [ ] Ensure fallback when quantization deps are unavailable.

### Phase D: Intel GPU Integration (Linux)
- [ ] Add optional Intel backend selection in install.sh.
- [ ] Add docs for Intel runtime requirements and env vars.
- [ ] Add EMBEDDING_DEVICE=xpu option and detection.

### Phase E: Cleanup and Tooling
- [ ] Update scripts/build_all_images.sh to match current repo layout or remove references.
- [ ] Add a lightweight size verification command to scripts/docker-size-analysis.sh output.

## Open Questions
- Do we implement true 5-bit/6-bit quantization or map them to 4/8 + memory limits?
- Do we add a remote embedding option in the future (no local ML)?

