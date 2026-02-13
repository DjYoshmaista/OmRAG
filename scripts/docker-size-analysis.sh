#!/bin/bash
# Docker Size Analysis Script
# Part of Phase 1.5: Verify storage optimization goals

set -euo pipefail

echo "=============================================="
echo "  Docker Storage Analysis"
echo "=============================================="
echo ""

# Function to format bytes to human-readable
format_size() {
    local size=$1
    if (( size > 1073741824 )); then
        echo "$(awk "BEGIN {printf \"%.2f GB\", $size/1073741824}")"
    elif (( size > 1048576 )); then
        echo "$(awk "BEGIN {printf \"%.2f MB\", $size/1048576}")"
    else
        echo "$(awk "BEGIN {printf \"%.2f KB\", $size/1024}")"
    fi
}

echo "📊 Base Images"
echo "══════════════════════════════════════════════"
docker images | grep "omrag-base" | awk '{printf "%-30s %-15s %10s\n", $1, $2, $7$8}' || echo "No base images found"
echo ""

echo "📦 Service Images"
echo "══════════════════════════════════════════════"
docker images | grep "orag-" | grep -v "omrag-base" | awk '{printf "%-35s %-15s %10s\n", $1, $2, $7$8}' | head -20 || echo "No service images found"
echo ""

echo "💾 Docker System Usage"
echo "══════════════════════════════════════════════"
docker system df
echo ""

echo "📈 Volume Usage"
echo "══════════════════════════════════════════════"
echo "Model volumes:"
for vol in transformer_models llama_models rl_checkpoints; do
    if docker volume ls | grep -q "$vol"; then
        size=$(docker run --rm -v ${vol}:/data alpine du -sh /data 2>/dev/null | cut -f1 || echo "N/A")
        printf "  %-25s %10s\n" "$vol:" "$size"
    fi
done
echo ""

echo "📉 Storage Breakdown"
echo "══════════════════════════════════════════════"

# Get total image size
TOTAL_SIZE=$(docker system df --format "{{.Size}}" | head -1)
echo "Total Images: $TOTAL_SIZE"

# Count images by type
BASE_COUNT=$(docker images | grep -c "omrag-base" || echo "0")
SERVICE_COUNT=$(docker images | grep "orag-" | grep -vc "omrag-base" || echo "0")
echo "Base images: $BASE_COUNT"
echo "Service images: $SERVICE_COUNT"
echo ""

echo "✅ Optimization Goals"
echo "══════════════════════════════════════════════"
echo "Target: ≤50GB total Docker storage"
echo "Current: $TOTAL_SIZE"
echo ""

# Parse total size and check against goal
SIZE_NUM=$(echo "$TOTAL_SIZE" | grep -oP '[\d.]+' | head -1)
SIZE_UNIT=$(echo "$TOTAL_SIZE" | grep -oP '[A-Z]+')

if [[ "$SIZE_UNIT" == "GB" ]]; then
    if (( $(echo "$SIZE_NUM <= 50" | bc -l) )); then
        echo "🎉 SUCCESS: Storage is within target (≤50GB)"
    else
        echo "⚠️  WARNING: Storage exceeds 50GB target"
        echo "   Actual: ${SIZE_NUM}GB"
        echo "   Excess: $(awk "BEGIN {printf \"%.2f\", $SIZE_NUM - 50}")GB"
    fi
else
    echo "✓ Storage is well below target"
fi

echo ""
echo "💡 Additional Commands"
echo "══════════════════════════════════════════════"
echo "View layer sharing: docker history <image-name>"
echo "Clean unused images: docker system prune -a"
echo "Inspect image size: docker inspect <image-name> | grep Size"
echo "List all volumes: docker volume ls"
echo ""
