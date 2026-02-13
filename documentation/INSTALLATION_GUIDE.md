# Omega-RAG Installation Guide

This guide provides comprehensive instructions for installing all dependencies for the Omega-RAG project.

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Installation Options](#installation-options)
3. [System Requirements](#system-requirements)
4. [Detailed Installation](#detailed-installation)
5. [Verification](#verification)
6. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Minimal Installation (Production Only)

```bash
# Install Python 3.11+
python3 --version  # Should be 3.11 or higher

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install core dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Full Installation (All Features)

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install all dependencies (WARNING: ~8-10 GB download)
pip install --upgrade pip
pip install -r requirements-all.txt
```

---

## Installation Options

### Option 1: Production Only (Recommended for Deployment)

**Size:** ~500 MB
**Time:** 5-10 minutes
**Includes:** Web frameworks, databases, authentication, monitoring

```bash
pip install -r requirements.txt
```

**Use case:** Running O-RAG services in production without ML capabilities

### Option 2: Production + ML (Recommended for Full Features)

**Size:** ~5-8 GB
**Time:** 15-30 minutes
**Includes:** All production dependencies + PyTorch, Transformers, RL

```bash
pip install -r requirements.txt
pip install -r requirements-ml.txt
```

**Use case:** Running complete O-RAG with ML/AI services (embeddings, RL, consolidation)

### Option 3: Development Setup

**Size:** ~6-9 GB
**Time:** 20-35 minutes
**Includes:** Production + ML + Testing + Development tools

```bash
pip install -r requirements.txt
pip install -r requirements-ml.txt
pip install -r requirements-test.txt
pip install -r requirements-dev.txt
```

**Use case:** Active development on O-RAG codebase

**Note:** Service-level dev/test dependencies are separated into `services/*/requirements-dev.txt`
and shared utilities dev deps live in `shared/utils/python/requirements-dev.txt`. Install these
only if you are running service unit tests or linting on that service.

### Option 4: Complete Installation

**Size:** ~8-10 GB
**Time:** 20-40 minutes
**Includes:** Everything (production, ML, testing, development)

```bash
pip install -r requirements-all.txt
```

**Use case:** Full development environment with all capabilities

---

## System Requirements

### Python Version

- **Required:** Python 3.11 or higher
- **Recommended:** Python 3.11.x or 3.12.x
- **Not supported:** Python 3.10 or lower

```bash
python3 --version
# Should output: Python 3.11.x or 3.12.x
```

### Operating System

- **Linux:** Ubuntu 20.04+, Debian 11+, CentOS 8+, Fedora 35+
- **macOS:** macOS 11+ (Big Sur or newer)
- **Windows:** Windows 10/11 with WSL2 recommended

### Hardware Requirements

#### Minimal (Production without ML)
- **CPU:** 2 cores
- **RAM:** 4 GB
- **Disk:** 10 GB free space

#### Recommended (Full ML capabilities)
- **CPU:** 4+ cores
- **RAM:** 16 GB
- **Disk:** 50 GB free space
- **GPU:** Optional (CUDA 11.8+ for GPU-accelerated ML)

#### For Development
- **CPU:** 4+ cores
- **RAM:** 16-32 GB
- **Disk:** 50-100 GB free space
- **GPU:** Optional but recommended for ML development

### External Dependencies

The following must be installed separately:

#### Required
- **Docker** (20.10+): For running services
- **Docker Compose** (2.0+): For orchestration
- **Redis** (7.0+): Key-value store
- **Milvus** (2.3+): Vector database

#### Optional (for production)
- **RabbitMQ** (3.12+): Message queue for Celery
- **Prometheus** (2.45+): Metrics collection
- **Grafana** (10.0+): Metrics visualization
- **Loki** (2.9+): Log aggregation

---

## Detailed Installation

### 1. Prepare Environment

#### Create Virtual Environment

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

#### Upgrade pip

```bash
pip install --upgrade pip setuptools wheel
```

### 2. Install Core Dependencies

```bash
pip install -r requirements.txt
```

**Packages installed (~40 packages):**
- Web frameworks: aiohttp, FastAPI
- Configuration: pydantic, python-dotenv
- Databases: redis, pymilvus
- Protocol Buffers: protobuf, grpcio
- Monitoring: structlog, prometheus-client
- Security: PyJWT, bcrypt
- Background tasks: celery, apscheduler

### 3. Install ML Dependencies (Optional)

```bash
pip install -r requirements-ml.txt
```

**Packages installed (~15 packages, ~5-8 GB):**
- PyTorch (CPU version by default)
- Transformers, sentence-transformers
- ONNX Runtime
- Reinforcement Learning: stable-baselines3
- Clustering: scikit-learn, hdbscan
- LLM APIs: openai, anthropic

#### GPU Support (NVIDIA CUDA)

For GPU-accelerated PyTorch:

```bash
# CUDA 11.8
pip install torch>=2.1.0 --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch>=2.1.0 --index-url https://download.pytorch.org/whl/cu121

# ONNX Runtime GPU
pip install onnxruntime-gpu>=1.16.0
```

#### GPU Support (Intel oneAPI/XPU)

For Intel GPU acceleration (SYCL/XPU):

```bash
export INTEL_PYTORCH_INDEX_URL=<intel xpu wheel index>
pip install -r requirements-ml-intel.txt --extra-index-url "$INTEL_PYTORCH_INDEX_URL"
```

Enable Intel XPU at runtime by setting in `.env`:

```text
OMRAG_INTEL_GPU=1
OMRAG_ACCELERATOR=xpu
SYCL_DEVICE_FILTER=gpu
ONEAPI_DEVICE_SELECTOR=level_zero:gpu
```

### 4. Install Testing Dependencies (Optional)

```bash
pip install -r requirements-test.txt
```

**Packages installed (~20 packages):**
- pytest and plugins
- Coverage tools
- Load testing: locust
- Mocking: fakeredis, responses

### 5. Install Development Tools (Optional)

```bash
pip install -r requirements-dev.txt
```

**Packages installed (~25 packages):**
- Code formatting: black, isort
- Linting: flake8, pylint, mypy
- Security: bandit, safety
- Documentation: sphinx
- Development: ipython, ipdb, rich

---

## Verification

### 1. Verify Python Installation

```bash
python3 << 'EOF'
import sys
print(f"Python version: {sys.version}")
assert sys.version_info >= (3, 11), "Python 3.11+ required"
print("✅ Python version OK")
EOF
```

### 2. Verify Core Packages

```bash
python3 << 'EOF'
import aiohttp
import redis
import pymilvus
import pydantic
import structlog
import prometheus_client
print("✅ Core packages installed successfully")
EOF
```

### 3. Verify ML Packages (if installed)

```bash
python3 << 'EOF'
try:
    import torch
    import transformers
    import sentence_transformers
    print(f"✅ ML packages installed")
    print(f"   PyTorch version: {torch.__version__}")
    print(f"   CUDA available: {torch.cuda.is_available()}")
except ImportError as e:
    print(f"⚠️  ML packages not installed: {e}")
EOF
```

### 4. Run Verification Script

Create and run a comprehensive verification script:

```bash
python scripts/verify_dependencies.py
```

### 5. Check Installed Versions

```bash
pip list | grep -E "(torch|redis|pymilvus|aiohttp|pydantic)"
```

---

## Troubleshooting

### Common Issues

#### 1. pip install fails with SSL error

**Solution:**
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

#### 2. PyTorch installation is very slow

**Solution:** Use CPU-only version or download from mirror
```bash
# CPU only (much smaller)
pip install torch --index-url https://download.pytorch.org/whl/cpu

# Or use a mirror (China)
pip install torch -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 3. Milvus pymilvus version conflict

**Solution:**
```bash
pip install pymilvus>=2.3.0 --force-reinstall --no-deps
pip install grpcio protobuf  # Reinstall dependencies
```

#### 4. redis[hiredis] fails to build on Windows

**Solution:** Install without hiredis
```bash
pip install redis>=5.0.0
```

#### 5. ONNX Runtime installation fails

**Solution:** Install CPU-only version
```bash
pip install onnxruntime>=1.16.0  # CPU only
```

#### 6. Memory error during installation

**Solution:** Install packages one at a time
```bash
pip install --no-cache-dir -r requirements.txt
```

#### 7. Permission denied on Linux/macOS

**Solution:** Use virtual environment (don't use sudo)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Platform-Specific Issues

#### macOS Apple Silicon (M1/M2)

Some packages may need Rosetta 2 or ARM-native versions:

```bash
# Install miniforge for ARM support
brew install miniforge
conda create -n orag python=3.11
conda activate orag

# Install packages
pip install -r requirements.txt
```

#### Windows Subsystem for Linux (WSL2)

Recommended over native Windows:

```bash
# In WSL2 Ubuntu
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Installation Scripts

### Automated Installation Script

Save as `install.sh`:

```bash
#!/bin/bash
set -e

echo "🚀 Installing Omega-RAG dependencies..."

# Check Python version
python3 -c "import sys; assert sys.version_info >= (3, 11)" || {
    echo "❌ Python 3.11+ required"
    exit 1
}

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Choose installation type
echo "Choose installation type:"
echo "1) Production only (~500 MB)"
echo "2) Production + ML (~6 GB)"
echo "3) Development (~8 GB)"
echo "4) Complete (~10 GB)"
read -p "Enter choice [1-4]: " choice

case $choice in
    1)
        echo "📥 Installing production dependencies..."
        pip install -r requirements.txt
        ;;
    2)
        echo "📥 Installing production + ML dependencies..."
        pip install -r requirements.txt
        pip install -r requirements-ml.txt
        ;;
    3)
        echo "📥 Installing development dependencies..."
        pip install -r requirements.txt
        pip install -r requirements-ml.txt
        pip install -r requirements-test.txt
        pip install -r requirements-dev.txt
        ;;
    4)
        echo "📥 Installing all dependencies..."
        pip install -r requirements-all.txt
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

echo "✅ Installation complete!"
echo "💡 Activate environment with: source venv/bin/activate"
```

Make it executable:
```bash
chmod +x install.sh
./install.sh
```

---

## Docker Installation (Alternative)

If you prefer using Docker without installing Python dependencies locally:

```bash
# Build all services
docker-compose build

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

This approach includes all dependencies in the Docker images.

---

## Next Steps

After installation:

1. **Verify installation:**
   ```bash
   python scripts/verify_dependencies.py
   ```

2. **Run tests:**
   ```bash
   python tests/run_test_suite.py
   ```

3. **Start services:**
   ```bash
   docker-compose up -d
   ```

4. **Check health:**
   ```bash
   curl http://localhost:8001/health
   ```

---

## Getting Help

If you encounter issues not covered here:

1. Check the [Troubleshooting Guide](documentation/TROUBLESHOOTING.md)
2. Review [GitHub Issues](https://github.com/your-org/omega-rag/issues)
3. Join our [Discord/Slack community]
4. Email: support@omega-rag.io

---

**Last Updated:** November 18, 2025
**Version:** 1.0.0
