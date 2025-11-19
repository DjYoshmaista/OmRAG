#!/bin/bash

# Clean and Regenerate Protocol Buffers
# This script removes Python cache and regenerates protobuf files

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=== Cleaning Python Cache and Regenerating Protocol Buffers ===${NC}"
echo ""

# Step 1: Remove ALL Python cache files
echo -e "${YELLOW}Step 1: Removing Python bytecode cache...${NC}"
find "$PROJECT_ROOT/shared/schemas/python" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find "$PROJECT_ROOT/shared/schemas/python" -type f -name "*.pyc" -delete 2>/dev/null || true
find "$PROJECT_ROOT/shared/schemas/python" -type f -name "*.pyo" -delete 2>/dev/null || true
find "$PROJECT_ROOT/services" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find "$PROJECT_ROOT/services" -type f -name "*.pyc" -delete 2>/dev/null || true
echo -e "${GREEN}✓ Python cache cleaned${NC}"
echo ""

# Step 2: Remove old generated files
echo -e "${YELLOW}Step 2: Removing old generated protobuf files...${NC}"
rm -f "$PROJECT_ROOT/shared/schemas/python/"*_pb2.py
rm -f "$PROJECT_ROOT/shared/schemas/python/"*_pb2.pyi
rm -f "$PROJECT_ROOT/shared/schemas/python/"*_pb2_grpc.py
echo -e "${GREEN}✓ Old generated files removed${NC}"
echo ""

# Step 3: Regenerate protobuf files
echo -e "${YELLOW}Step 3: Regenerating protobuf files...${NC}"
cd "$PROJECT_ROOT/shared/schemas"
./generate.sh
echo ""

# Step 4: Verify the fixes
echo -e "${YELLOW}Step 4: Verifying import fixes...${NC}"
if grep -q "^from \. import common_pb2" "$PROJECT_ROOT/shared/schemas/python/principle_pb2.py" 2>/dev/null; then
    echo -e "${GREEN}✓ Imports correctly using relative syntax${NC}"
else
    echo -e "${RED}✗ WARNING: Imports may not be correctly fixed${NC}"
fi
echo ""

# Step 5: Instructions for Docker
echo -e "${BLUE}=== Next Steps ===${NC}"
echo -e "${YELLOW}To apply these changes to running Docker containers:${NC}"
echo ""
echo -e "  ${GREEN}Option 1: Rebuild containers (recommended for first time)${NC}"
echo -e "    docker compose down"
echo -e "    docker compose build --no-cache"
echo -e "    docker compose up -d"
echo ""
echo -e "  ${GREEN}Option 2: Restart containers (faster)${NC}"
echo -e "    docker compose restart"
echo ""
echo -e "${YELLOW}Then verify the services:${NC}"
echo -e "    docker compose ps"
echo -e "    docker compose logs semantic-memory-service --tail=50"
echo ""
echo -e "${GREEN}✓ Protocol buffer regeneration complete!${NC}"
