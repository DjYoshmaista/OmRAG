#!/bin/bash
# Rebuild Docker images after fixing dependencies

set -e  # Exit on error

echo "🐳 O-RAG Docker Rebuild Script"
echo "=============================="
echo ""

# Load .env if present for compose overrides
if [ -f ".env" ]; then
    set -a
    # shellcheck disable=SC1091
    source .env
    set +a
fi

COMPOSE_FILES=(-f docker-compose.yml)
if [[ "${OMRAG_ACCELERATOR:-}" == "xpu" || "${OMRAG_INTEL_GPU:-}" == "1" ]]; then
    COMPOSE_FILES+=(-f docker-compose.intel.yml)
fi

# Check if docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running"
    exit 1
fi

# Stop running containers
echo "⏹️  Stopping all services..."
docker compose "${COMPOSE_FILES[@]}" down

# Optional: Clean up old images
read -p "🗑️  Remove old images? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🧹 Cleaning old images..."
    docker compose "${COMPOSE_FILES[@]}" down --rmi all 2>/dev/null || true
fi

# Rebuild images
echo ""
echo "🔨 Rebuilding Docker images..."
echo "   This may take 10-15 minutes depending on your system"
echo ""

# Use parallel build for speed
docker compose "${COMPOSE_FILES[@]}" build --parallel --no-cache

# Check build success
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Build successful!"
    echo ""
    echo "🚀 Starting services..."
    docker compose "${COMPOSE_FILES[@]}" up -d

    echo ""
    echo "⏳ Waiting for services to initialize (60 seconds)..."
    sleep 60

    echo ""
    echo "📊 Service Status:"
    docker compose "${COMPOSE_FILES[@]}" ps

    echo ""
    echo "✅ Docker rebuild complete!"
    echo ""
    echo "Next steps:"
    echo "  1. Check logs: docker compose ${COMPOSE_FILES[*]} logs --tail=50 SERVICE_NAME"
    echo "  2. Verify health: curl http://localhost:8013/health"
    echo "  3. Run tests: python tests/run_test_suite.py"
else
    echo ""
    echo "❌ Build failed! Check the errors above"
    exit 1
fi
