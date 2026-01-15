#!/bin/bash
# OmRAG Base Images Build Script
# Builds the three-tier base image hierarchy in correct order

set -e  # Exit on error

echo "========================================="
echo "OmRAG Base Images Build Script"
echo "========================================="
echo ""

# Get script directory and project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

cd "$PROJECT_ROOT"

echo "Project root: $PROJECT_ROOT"
echo ""

# Build Layer 1: omrag-base-common
echo "========================================="
echo "Building Layer 1: omrag-base-common"
echo "Expected size: ~250MB"
echo "========================================="
docker build \
    -f shared/docker/base-images/Dockerfile.base-common \
    -t omrag-base-common:latest \
    --progress=plain \
    .

echo ""
echo "✓ omrag-base-common built successfully"
echo ""

# Build Layer 2: omrag-base-standard
echo "========================================="
echo "Building Layer 2: omrag-base-standard"
echo "Expected size: ~400MB (base-common + 150MB)"
echo "========================================="
docker build \
    -f shared/docker/base-images/Dockerfile.base-standard \
    -t omrag-base-standard:latest \
    --progress=plain \
    .

echo ""
echo "✓ omrag-base-standard built successfully"
echo ""

# Build Layer 3: omrag-base-ml
echo "========================================="
echo "Building Layer 3: omrag-base-ml"
echo "Expected size: ~2.2GB (base-standard + 1.8GB)"
echo "========================================="
docker build \
    -f shared/docker/base-images/Dockerfile.base-ml \
    -t omrag-base-ml:latest \
    --progress=plain \
    .

echo ""
echo "✓ omrag-base-ml built successfully"
echo ""

# Display final image sizes
echo "========================================="
echo "Build Complete - Image Sizes:"
echo "========================================="
docker images | grep -E "(REPOSITORY|omrag-base)" | head -4

echo ""
echo "========================================="
echo "Base Images Ready!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Update service Dockerfiles to use these base images"
echo "2. Split service requirements.txt files"
echo "3. Rebuild services with: docker-compose build"
echo ""
