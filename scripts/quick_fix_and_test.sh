#!/bin/bash
# Quick fix and test script for the 4 failing services
# This script will:
# 1. Apply fixes to main.py files
# 2. Rebuild the 4 services
# 3. Start them
# 4. Run comprehensive tests

set -e  # Exit on error

echo "🔧 O-RAG Quick Fix & Test Script"
echo "================================="
echo ""
echo "This will fix and test these services:"
echo "  - embedding-service (port 8002)"
echo "  - semantic-memory-service (port 8005)"
echo "  - episodic-memory-service (port 8004)"
echo "  - distillation-service (port 8009)"
echo ""

# Check if docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running"
    exit 1
fi

# Step 1: Apply fixes
echo "Step 1/5: Applying fixes to main.py files..."
python3 scripts/fix_failing_services.py
echo ""

# Step 2: Stop services
echo "Step 2/5: Stopping services..."
docker compose down
echo ""

# Step 3: Rebuild the 4 services
echo "Step 3/5: Rebuilding Docker images..."
echo "        This may take 5-10 minutes..."
echo ""

docker compose build --no-cache \
    embedding-service \
    semantic-memory-service \
    episodic-memory-service \
    distillation-service

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Build failed! Check the errors above"
    exit 1
fi

echo ""
echo "✅ Build successful!"
echo ""

# Step 4: Start all services
echo "Step 4/5: Starting all services..."
docker compose up -d
echo ""

# Step 5: Run tests
echo "Step 5/5: Running comprehensive tests..."
echo "        Waiting 60 seconds for services to initialize..."
sleep 60
echo ""

python3 scripts/test_services.py

# Save exit code
TEST_RESULT=$?

echo ""
echo "================================="
echo "Quick Fix & Test Complete!"
echo "================================="
echo ""

if [ $TEST_RESULT -eq 0 ]; then
    echo "✅ All services are working!"
    echo ""
    echo "🎉 Ready for UI development!"
    echo ""
    echo "Next steps:"
    echo "  1. Check service health: docker compose ps"
    echo "  2. View logs: docker compose logs -f SERVICE_NAME"
    echo "  3. Start building your UI!"
    echo ""
    echo "Available services:"
    echo "  - Auth: http://localhost:8013/health"
    echo "  - Embedding: http://localhost:8002/health"
    echo "  - Episodic Memory: http://localhost:8004/health"
    echo "  - Semantic Memory: http://localhost:8005/health"
    echo "  - Distillation: http://localhost:8009/health"
    echo "  - ...and 8 more services"
else
    echo "⚠️  Some tests failed. Check the output above."
    echo ""
    echo "Troubleshooting:"
    echo "  1. Check logs: docker compose logs SERVICE_NAME"
    echo "  2. Verify health: curl http://localhost:PORT/health"
    echo "  3. See FINAL_SERVICE_FIXES.md for details"
fi

exit $TEST_RESULT
