#!/bin/bash
# OmRAG Docker Image Build Script
# Builds all base images and service images in correct order

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo -e "${BLUE}======================================${NC}"
echo -e "${BLUE}  OmRAG Docker Image Build Script${NC}"
echo -e "${BLUE}======================================${NC}"
echo ""
echo -e "${YELLOW}Project root: $PROJECT_ROOT${NC}"
echo ""

# Function to build with retry
build_with_retry() {
    local image_name=$1
    local dockerfile=$2
    local max_attempts=3
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        echo -e "${YELLOW}Building $image_name (attempt $attempt/$max_attempts)...${NC}"
        if docker build -t "$image_name" -f "$dockerfile" .; then
            echo -e "${GREEN}Successfully built $image_name${NC}"
            return 0
        else
            echo -e "${RED}Failed to build $image_name (attempt $attempt)${NC}"
            attempt=$((attempt + 1))
            if [ $attempt -le $max_attempts ]; then
                echo -e "${YELLOW}Retrying in 5 seconds...${NC}"
                sleep 5
            fi
        fi
    done
    
    echo -e "${RED}Failed to build $image_name after $max_attempts attempts${NC}"
    return 1
}

# Phase 1: Build Base Images
echo -e "${BLUE}Phase 1: Building Base Images${NC}"
echo -e "${BLUE}-----------------------------${NC}"

# 1. Base Common (foundation for all)
echo ""
echo -e "${YELLOW}[1/3] Building omrag-base-common...${NC}"
echo -e "  Dockerfile: shared/docker/base-images/Dockerfile.base-common"
build_with_retry "omrag-base-common:latest" "shared/docker/base-images/Dockerfile.base-common"

# 2. Base Standard (for non-ML services)
echo ""
echo -e "${YELLOW}[2/3] Building omrag-base-standard...${NC}"
echo -e "  Dockerfile: shared/docker/base-images/Dockerfile.base-standard"
build_with_retry "omrag-base-standard:latest" "shared/docker/base-images/Dockerfile.base-standard"

# 3. Base ML (for ML services - this is the big one ~7.5GB)
echo ""
echo -e "${YELLOW}[3/3] Building omrag-base-ml (this may take a while ~7.5GB)...${NC}"
echo -e "  Dockerfile: shared/docker/base-images/Dockerfile.base-ml"
build_with_retry "omrag-base-ml:latest" "shared/docker/base-images/Dockerfile.base-ml"

echo ""
echo -e "${GREEN}Base images complete!${NC}"

# Phase 2: Build Service Images
echo ""
echo -e "${BLUE}Phase 2: Building Service Images${NC}"
echo -e "${BLUE}--------------------------------${NC}"

echo -e "${YELLOW}Building all service images in parallel...${NC}"
docker compose build --parallel

echo ""
echo -e "${GREEN}======================================${NC}"
echo -e "${GREEN}  All images built successfully!${NC}"
echo -e "${GREEN}======================================${NC}"

# Show built images
echo ""
echo -e "${BLUE}Built images:${NC}"
docker images | grep -E "omrag|orag" | head -20

echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Start services: docker compose up -d"
echo "  2. Check health: docker compose ps"
echo "  3. View logs: docker compose logs -f"
