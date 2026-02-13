#!/bin/bash
# Omega-RAG Automated Installation Script
# Run with: ./scripts/install.sh

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║          Omega-RAG Dependency Installation                 ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check Python version
echo -e "${YELLOW}🔍 Checking Python version...${NC}"
if ! python3 -c "import sys; assert sys.version_info >= (3, 11)" 2>/dev/null; then
    echo -e "${RED}❌ Python 3.11+ required!${NC}"
    echo -e "   Current version: $(python3 --version)"
    echo -e "   Please install Python 3.11 or higher"
    exit 1
fi
echo -e "${GREEN}✅ Python $(python3 --version | cut -d' ' -f2)${NC}"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}📦 Creating virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${GREEN}✅ Virtual environment exists${NC}"
fi
echo ""

# Activate virtual environment
echo -e "${YELLOW}🔌 Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✅ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo -e "${YELLOW}⬆️  Upgrading pip, setuptools, and wheel...${NC}"
pip install --upgrade pip setuptools wheel -q
echo -e "${GREEN}✅ Package managers upgraded${NC}"
echo ""

# Installation menu
echo -e "${BLUE}Choose installation type:${NC}"
echo -e "  ${GREEN}1)${NC} Production only          (~500 MB, 5-10 min)"
echo -e "  ${GREEN}2)${NC} Production + ML          (~6 GB, 15-30 min)"
echo -e "  ${GREEN}3)${NC} Development (recommended) (~8 GB, 20-35 min)"
echo -e "  ${GREEN}4)${NC} Complete (all)           (~10 GB, 20-40 min)"
echo ""
read -p "Enter choice [1-4]: " choice
echo ""

ENABLE_INTEL_GPU=0
if [[ "$choice" =~ ^[234]$ ]]; then
    read -p "Enable Intel GPU (oneAPI/XPU) support? (y/N): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        ENABLE_INTEL_GPU=1
    fi
    echo ""
fi

upsert_env_var() {
    local file=$1
    local key=$2
    local value=$3
    if [ -f "$file" ] && grep -q "^${key}=" "$file"; then
        sed -i "s#^${key}=.*#${key}=${value}#" "$file"
    else
        echo "${key}=${value}" >> "$file"
    fi
}

if [ "$ENABLE_INTEL_GPU" -eq 1 ] && [ -z "${INTEL_PYTORCH_INDEX_URL}" ]; then
    read -p "Intel PyTorch XPU wheel index URL (optional): " INTEL_PYTORCH_INDEX_URL
    echo ""
fi

case $choice in
    1)
        echo -e "${YELLOW}📥 Installing production dependencies...${NC}"
        echo -e "${BLUE}   [Step 1/1] Core production packages (~40 packages)${NC}"
        pip install -r requirements.txt --progress-bar on
        echo -e "${GREEN}   ✅ Production dependencies installed${NC}"
        INSTALL_TYPE="Production"
        ;;
    2)
        echo -e "${YELLOW}📥 Installing production + ML dependencies...${NC}"
        echo -e "${YELLOW}   This may take 15-30 minutes...${NC}"
        echo ""
        echo -e "${BLUE}   [Step 1/2] Core production packages (~40 packages)${NC}"
        pip install -r requirements.txt --progress-bar on
        echo -e "${GREEN}   ✅ Step 1/2 complete${NC}"
        echo ""
        echo -e "${BLUE}   [Step 2/2] ML/AI packages (~15 packages, ~5-8 GB)${NC}"
        ML_REQUIREMENTS_FILE="requirements-ml.txt"
        ML_PIP_ARGS=(--progress-bar on)
        if [ "$ENABLE_INTEL_GPU" -eq 1 ]; then
            ML_REQUIREMENTS_FILE="requirements-ml-intel.txt"
            if [ -n "${INTEL_PYTORCH_INDEX_URL}" ]; then
                ML_PIP_ARGS+=(--extra-index-url "${INTEL_PYTORCH_INDEX_URL}")
            else
                echo -e "${YELLOW}⚠️  INTEL_PYTORCH_INDEX_URL not set; Intel XPU wheels may not install${NC}"
            fi
        fi
        pip install -r "$ML_REQUIREMENTS_FILE" "${ML_PIP_ARGS[@]}"
        echo -e "${GREEN}   ✅ Step 2/2 complete${NC}"
        INSTALL_TYPE="Production + ML"
        ;;
    3)
        echo -e "${YELLOW}📥 Installing development dependencies...${NC}"
        echo -e "${YELLOW}   This may take 20-35 minutes...${NC}"
        echo ""
        echo -e "${BLUE}   [Step 1/4] Core production packages (~40 packages)${NC}"
        pip install -r requirements.txt --progress-bar on
        echo -e "${GREEN}   ✅ Step 1/4 complete${NC}"
        echo ""
        echo -e "${BLUE}   [Step 2/4] ML/AI packages (~15 packages, ~5-8 GB)${NC}"
        ML_REQUIREMENTS_FILE="requirements-ml.txt"
        ML_PIP_ARGS=(--progress-bar on)
        if [ "$ENABLE_INTEL_GPU" -eq 1 ]; then
            ML_REQUIREMENTS_FILE="requirements-ml-intel.txt"
            if [ -n "${INTEL_PYTORCH_INDEX_URL}" ]; then
                ML_PIP_ARGS+=(--extra-index-url "${INTEL_PYTORCH_INDEX_URL}")
            else
                echo -e "${YELLOW}⚠️  INTEL_PYTORCH_INDEX_URL not set; Intel XPU wheels may not install${NC}"
            fi
        fi
        pip install -r "$ML_REQUIREMENTS_FILE" "${ML_PIP_ARGS[@]}"
        echo -e "${GREEN}   ✅ Step 2/4 complete${NC}"
        echo ""
        echo -e "${BLUE}   [Step 3/4] Testing packages (~20 packages)${NC}"
        pip install -r requirements-test.txt --progress-bar on
        echo -e "${GREEN}   ✅ Step 3/4 complete${NC}"
        echo ""
        echo -e "${BLUE}   [Step 4/4] Development tools (~25 packages)${NC}"
        pip install -r requirements-dev.txt --progress-bar on
        echo -e "${GREEN}   ✅ Step 4/4 complete${NC}"
        INSTALL_TYPE="Development"
        ;;
    4)
        echo -e "${YELLOW}📥 Installing all dependencies...${NC}"
        echo -e "${YELLOW}   This may take 20-40 minutes...${NC}"
        echo ""
        if [ "$ENABLE_INTEL_GPU" -eq 1 ]; then
            echo -e "${BLUE}   [Step 1/4] Core production packages (~40 packages)${NC}"
            pip install -r requirements.txt --progress-bar on
            echo -e "${GREEN}   ✅ Step 1/4 complete${NC}"
            echo ""
            echo -e "${BLUE}   [Step 2/4] ML/AI packages (~15 packages, ~5-8 GB)${NC}"
            ML_REQUIREMENTS_FILE="requirements-ml-intel.txt"
            ML_PIP_ARGS=(--progress-bar on)
            if [ -n "${INTEL_PYTORCH_INDEX_URL}" ]; then
                ML_PIP_ARGS+=(--extra-index-url "${INTEL_PYTORCH_INDEX_URL}")
            else
                echo -e "${YELLOW}⚠️  INTEL_PYTORCH_INDEX_URL not set; Intel XPU wheels may not install${NC}"
            fi
            pip install -r "$ML_REQUIREMENTS_FILE" "${ML_PIP_ARGS[@]}"
            echo -e "${GREEN}   ✅ Step 2/4 complete${NC}"
            echo ""
            echo -e "${BLUE}   [Step 3/4] Testing packages (~20 packages)${NC}"
            pip install -r requirements-test.txt --progress-bar on
            echo -e "${GREEN}   ✅ Step 3/4 complete${NC}"
            echo ""
            echo -e "${BLUE}   [Step 4/4] Development tools (~25 packages)${NC}"
            pip install -r requirements-dev.txt --progress-bar on
            echo -e "${GREEN}   ✅ Step 4/4 complete${NC}"
        else
            echo -e "${BLUE}   Installing ~100 packages (production + ML + testing + dev)${NC}"
            pip install -r requirements-all.txt --progress-bar on
            echo -e "${GREEN}   ✅ All dependencies installed${NC}"
        fi
        INSTALL_TYPE="Complete"
        ;;
    *)
        echo -e "${RED}❌ Invalid choice${NC}"
        exit 1
        ;;
esac

if [ "$ENABLE_INTEL_GPU" -eq 1 ]; then
    INSTALL_TYPE="${INSTALL_TYPE} + Intel GPU"
    upsert_env_var ".env" "OMRAG_INTEL_GPU" "1"
    upsert_env_var ".env" "OMRAG_ACCELERATOR" "xpu"
    upsert_env_var ".env" "SYCL_DEVICE_FILTER" "gpu"
    upsert_env_var ".env" "ONEAPI_DEVICE_SELECTOR" "level_zero:gpu"
    if [ -n "${INTEL_PYTORCH_INDEX_URL}" ]; then
        upsert_env_var ".env" "PIP_EXTRA_INDEX_URL" "${INTEL_PYTORCH_INDEX_URL}"
    fi
fi

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║           ✅ Installation Phase Complete!                  ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}Installation type:${NC} $INSTALL_TYPE"
echo ""

# Verify installation
echo -e "${YELLOW}🔍 Verifying installation...${NC}"
echo -e "${YELLOW}   Running dependency verification checks...${NC}"
echo ""
if python scripts/verify_dependencies.py; then
    echo ""
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║           ✅ Installation Successful!                      ║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${GREEN}✅ All required dependencies verified${NC}"
    echo -e "${GREEN}Installation type:${NC} $INSTALL_TYPE"
    echo ""
    echo -e "${BLUE}Next steps:${NC}"
    echo -e "  1. Activate the environment: ${YELLOW}source venv/bin/activate${NC}"
    if [ "$ENABLE_INTEL_GPU" -eq 1 ]; then
        echo -e "  2. Start services (Intel GPU): ${YELLOW}docker compose -f docker-compose.yml -f docker-compose.intel.yml up -d${NC}"
    else
        echo -e "  2. Start services: ${YELLOW}docker-compose up -d${NC}"
    fi
    echo -e "  3. Run tests: ${YELLOW}python tests/run_test_suite.py${NC}"
    echo -e "  4. Check health: ${YELLOW}curl http://localhost:8001/health${NC}"
    echo ""
    echo -e "${GREEN}Happy coding! 🚀${NC}"
    echo ""
else
    echo ""
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║           ⚠️  Verification Warnings                        ║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${YELLOW}⚠️  Some optional dependencies may be missing${NC}"
    echo -e "   Installation type: $INSTALL_TYPE"
    echo -e "   Check the verification output above for details"
    echo ""
    echo -e "${BLUE}To install missing dependencies:${NC}"
    echo -e "  Production: ${YELLOW}pip install -r requirements.txt${NC}"
    echo -e "  ML/AI:      ${YELLOW}pip install -r requirements-ml.txt${NC}"
    echo -e "  Testing:    ${YELLOW}pip install -r requirements-test.txt${NC}"
    echo -e "  Dev tools:  ${YELLOW}pip install -r requirements-dev.txt${NC}"
    echo ""
fi
