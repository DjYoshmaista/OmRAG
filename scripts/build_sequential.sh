#!/bin/bash
set -e

cd "$(dirname "$0")/.."

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

prune_cache() {
    podman builder prune -f 2>/dev/null || true
}

build_image() {
    local name=$1
    local dockerfile=$2
    echo -e "${YELLOW}Building $name...${NC}"
    podman build -t "localhost/$name:latest" -f "$dockerfile" .
    prune_cache
    echo -e "${GREEN}Built $name${NC}"
}

build_service() {
    local service=$1
    echo -e "${YELLOW}Building service: $service...${NC}"
    podman compose build "$service"
    prune_cache
    echo -e "${GREEN}Built $service${NC}"
}

echo -e "${YELLOW}=== Phase 1: Base Images ===${NC}"
build_image "omrag-base-common" "shared/docker/base-images/Dockerfile.base-common"
build_image "omrag-base-standard" "shared/docker/base-images/Dockerfile.base-standard"

echo -e "${YELLOW}=== Phase 2: Standard Services (small) ===${NC}"
STANDARD_SERVICES="auth-service vector-store-service working-memory-service caching-service llm-config-service monitoring-aggregator meta-planner-service executor-service training-service gpu-router agent-management-service knowledge-base-service"

for svc in $STANDARD_SERVICES; do
    build_service "$svc"
done

echo -e "${YELLOW}=== Phase 3: ML Services (large ~7.5GB each) ===${NC}"
ML_SERVICES="embedding-service episodic-memory-service semantic-memory-service memory-manager-service consolidation-service distillation-service"

for svc in $ML_SERVICES; do
    build_service "$svc"
done

echo -e "${GREEN}=== All builds complete! ===${NC}"
podman images | grep -E "omrag|orag"
echo ""
echo "Next: podman compose up -d"
