#!/bin/bash

# Protocol Buffer Generation Script for Omega-RAG
# This script generates Python, Go, and other language bindings from .proto files

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Protocol Buffer Code Generation ===${NC}"

# Check if protoc is installed
if ! command -v protoc &> /dev/null; then
    echo -e "${RED}Error: protoc (Protocol Buffer compiler) is not installed${NC}"
    echo "Install it from: https://grpc.io/docs/protoc-installation/"
    exit 1
fi

echo -e "${YELLOW}Using protoc version:${NC}"
protoc --version

# Create output directories
echo -e "${YELLOW}Creating output directories...${NC}"
mkdir -p python
mkdir -p go
mkdir -p cpp
mkdir -p java

# Generate Python code
echo -e "${YELLOW}Generating Python code...${NC}"
python -m grpc_tools.protoc \
    -I. \
    --python_out=python \
    --pyi_out=python \
    --grpc_python_out=python \
    episode.proto principle.proto memory_operation.proto retrieval_request.proto plan.proto execution_result.proto cache_entry.proto omrag_common.proto

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Python code generated successfully${NC}"
else
    echo -e "${RED}✗ Python code generation failed${NC}"
    exit 1
fi

# Fix Python imports (replace absolute imports with relative)
echo -e "${YELLOW}Fixing Python imports...${NC}"
for file in python/*_pb2.py python/*_pb2_grpc.py; do
    if [ -f "$file" ]; then
        # Fix imports of other pb2 modules to be relative
        sed -i.bak 's/^import \([a-z_]*_pb2\) as \(.*\)/from . import \1 as \2/g' "$file"
        sed -i.bak 's/^import \([a-z_]*_pb2\)$/from . import \1/g' "$file"
        rm -f "$file.bak"
    fi
done

# Add duplicate descriptor guard to omrag_common_pb2.py
echo -e "${YELLOW}Adding duplicate descriptor guard to omrag_common_pb2.py...${NC}"
if [ -f "python/omrag_common_pb2.py" ]; then
    # Check if guard is already present
    if ! grep -q "FindFileByName" python/omrag_common_pb2.py; then
        # Replace the AddSerializedFile line with a guarded version
        sed -i.bak 's/^DESCRIPTOR = _descriptor_pool\.Default()\.AddSerializedFile(/# Guard against duplicate descriptor registration\ntry:\n  DESCRIPTOR = _descriptor_pool.Default().FindFileByName('\''omrag_common.proto'\'')\nexcept KeyError:\n  DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(/' python/omrag_common_pb2.py
        # The sed above doesn't work perfectly for multi-line, so let's use Python
        python3 << 'PYTHON_SCRIPT'
import re

with open('python/omrag_common_pb2.py', 'r') as f:
    content = f.read()

# Replace the descriptor registration with guarded version
pattern = r'^DESCRIPTOR = _descriptor_pool\.Default\(\)\.AddSerializedFile\((.*?)\)$'
replacement = r"""# Guard against duplicate descriptor registration
try:
  DESCRIPTOR = _descriptor_pool.Default().FindFileByName('omrag_common.proto')
except KeyError:
  DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(\1)"""

# Only replace if not already guarded
if 'FindFileByName' not in content:
    content = re.sub(pattern, replacement, content, flags=re.MULTILINE)

    with open('python/omrag_common_pb2.py', 'w') as f:
        f.write(content)
    print("✓ Added duplicate descriptor guard")
else:
    print("✓ Duplicate descriptor guard already present")
PYTHON_SCRIPT
        rm -f python/omrag_common_pb2.py.bak
        echo -e "${GREEN}✓ Duplicate descriptor guard added to omrag_common_pb2.py${NC}"
    else
        echo -e "${GREEN}✓ Duplicate descriptor guard already present${NC}"
    fi
fi

# Create __init__.py for Python package
cat > python/__init__.py << 'EOF'
"""
Generated Protocol Buffer definitions for Omega-RAG Episode schema.
"""

from .episode_pb2 import (
    Episode,
    Problem,
    Plan,
    SubTask,
    Trajectory,
    ExecutionStep,
    StepStatus,
    Outcome,
    EpisodeMetadata,
    StoreEpisodeRequest,
    StoreEpisodeResponse,
    GetEpisodeRequest,
    GetEpisodeResponse,
    SearchEpisodesRequest,
    SearchEpisodesResponse,
    EpisodeSearchResult,
    EpisodeFilter,
    QueryEmbedding,
    BatchStoreEpisodesRequest,
    BatchStoreEpisodesResponse,
    UpdateEpisodeMetadataRequest,
    UpdateEpisodeMetadataResponse,
    DeleteEpisodeRequest,
    DeleteEpisodeResponse,
    EpisodeStatistics,
    GetStatisticsRequest,
    GetStatisticsResponse,
)

__all__ = [
    "Episode",
    "Problem",
    "Plan",
    "SubTask",
    "Trajectory",
    "ExecutionStep",
    "StepStatus",
    "Outcome",
    "EpisodeMetadata",
    "StoreEpisodeRequest",
    "StoreEpisodeResponse",
    "GetEpisodeRequest",
    "GetEpisodeResponse",
    "SearchEpisodesRequest",
    "SearchEpisodesResponse",
    "EpisodeSearchResult",
    "EpisodeFilter",
    "QueryEmbedding",
    "BatchStoreEpisodesRequest",
    "BatchStoreEpisodesResponse",
    "UpdateEpisodeMetadataRequest",
    "UpdateEpisodeMetadataResponse",
    "DeleteEpisodeRequest",
    "DeleteEpisodeResponse",
    "EpisodeStatistics",
    "GetStatisticsRequest",
    "GetStatisticsResponse",
]
EOF

echo -e "${GREEN}✓ Python package initialized${NC}"

# Generate Go code (optional)
if command -v protoc-gen-go &> /dev/null; then
    echo -e "${YELLOW}Generating Go code...${NC}"
    protoc \
        -I. \
        --go_out=go \
        --go_opt=paths=source_relative \
        --go-grpc_out=go \
        --go-grpc_opt=paths=source_relative \
        episode.proto principle.proto memory_operation.proto retrieval_request.proto plan.proto execution_result.proto cache_entry.proto omrag_common.proto
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Go code generated successfully${NC}"
    else
        echo -e "${YELLOW}⚠ Go code generation skipped or failed${NC}"
    fi
else
    echo -e "${YELLOW}⚠ protoc-gen-go not found, skipping Go generation${NC}"
fi

# Generate C++ code (optional)
echo -e "${YELLOW}Generating C++ code...${NC}"
protoc \
    -I. \
    --cpp_out=cpp \
    episode.proto principle.proto memory_operation.proto retrieval_request.proto plan.proto execution_result.proto cache_entry.proto omrag_common.proto

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ C++ code generated successfully${NC}"
else
    echo -e "${YELLOW}⚠ C++ code generation failed${NC}"
fi

# Generate Java code (optional)
echo -e "${YELLOW}Generating Java code...${NC}"
protoc \
    -I. \
    --java_out=java \
    episode.proto principle.proto memory_operation.proto retrieval_request.proto plan.proto execution_result.proto cache_entry.proto omrag_common.proto

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Java code generated successfully${NC}"
else
    echo -e "${YELLOW}⚠ Java code generation failed${NC}"
fi

echo ""
echo -e "${GREEN}=== Code Generation Complete ===${NC}"
echo -e "Generated files:"
echo -e "  Python: ${SCRIPT_DIR}/python/"
echo -e "  Go:     ${SCRIPT_DIR}/go/"
echo -e "  C++:    ${SCRIPT_DIR}/cpp/"
echo -e "  Java:   ${SCRIPT_DIR}/java/"
echo ""
echo -e "${YELLOW}To use in Python:${NC}"
echo -e "  export PYTHONPATH=\"${SCRIPT_DIR}/python:\$PYTHONPATH\""
echo -e "  from episode_pb2 import Episode"
