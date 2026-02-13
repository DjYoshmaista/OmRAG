# Requirements Files Summary

Comprehensive overview of all dependency files in the Omega-RAG project.

---

## Files Overview

| File | Packages | Size | Use Case |
|------|----------|------|----------|
| `requirements.txt` | ~40 | ~500 MB | Production deployment |
| `requirements-ml.txt` | ~15 | ~5-8 GB | ML/AI services |
| `requirements-test.txt` | ~20 | ~200 MB | Testing |
| `requirements-dev.txt` | ~25 | ~300 MB | Development tools |
| `requirements-all.txt` | ~100 | ~8-10 GB | Complete installation |

---

## 1. requirements.txt (Core Production)

**Purpose:** Essential dependencies for running O-RAG services in production

**Install:** `pip install -r requirements.txt`

**Size:** ~500 MB | **Time:** 5-10 minutes

### Package Categories

#### Web Frameworks & HTTP (5 packages)
```
aiohttp>=3.9.0          # Async HTTP server/client
aiohttp-cors>=0.7.0     # CORS support
httpx>=0.25.2           # Modern HTTP client
fastapi>=0.104.0        # API framework
starlette>=0.27.0       # ASGI framework
```

#### Configuration (4 packages)
```
pydantic>=2.5.0         # Data validation
pydantic-settings>=2.1.0 # Settings management
python-dotenv>=1.0.0    # Environment variables
email-validator>=2.1.0  # Email validation
```

#### Databases (5 packages)
```
redis[hiredis]>=5.0.0   # Redis client with C extension
aioredis>=2.0.1         # Async Redis
asyncio-redis>=0.16.0   # Redis for asyncio
pymilvus>=2.3.0         # Milvus vector DB client
```

#### Protocol Buffers & gRPC (3 packages)
```
protobuf>=4.24.0        # Protocol Buffers
grpcio>=1.59.0          # gRPC runtime
grpcio-tools>=1.59.0    # gRPC code generation
```

#### Data Processing (4 packages)
```
numpy>=1.24.0           # Numerical computing
pandas>=2.1.0           # Data analysis
msgpack>=1.0.7          # Fast serialization
uuid>=1.30              # UUID generation
```

#### Monitoring & Logging (2 packages)
```
structlog>=24.1.0       # Structured logging
prometheus-client>=0.19.0 # Prometheus metrics
```

#### Security (2 packages)
```
PyJWT>=2.8.0            # JSON Web Tokens
bcrypt>=4.1.0           # Password hashing
```

#### Background Tasks (2 packages)
```
celery[redis]>=5.3.0    # Distributed task queue
apscheduler>=3.10.0     # Task scheduling
```

#### Other (2 packages)
```
aiocache>=0.12.0        # Async caching
tqdm>=4.66.0            # Progress bars
```

---

## 2. requirements-ml.txt (Machine Learning)

**Purpose:** ML/AI dependencies for embeddings, RL, and intelligence services

**Install:** `pip install -r requirements.txt -r requirements-ml.txt`

**Size:** ~5-8 GB | **Time:** 15-30 minutes

### Package Categories

#### Deep Learning (1 package, ~2 GB)
```
torch>=2.1.0            # PyTorch deep learning framework
# For GPU: --index-url https://download.pytorch.org/whl/cu118
```

#### NLP & Transformers (2 packages, ~2 GB)
```
transformers>=4.35.0    # Hugging Face transformers
sentence-transformers>=2.2.0 # Sentence embeddings
```

#### Model Optimization (2 packages, ~500 MB)
```
onnx>=1.15.0            # ONNX format
onnxruntime>=1.16.0     # ONNX inference
# For GPU: onnxruntime-gpu>=1.16.0
```

#### Reinforcement Learning (2 packages, ~200 MB)
```
stable-baselines3>=2.2.0 # RL algorithms (PPO, etc.)
gymnasium>=0.29.0       # RL environments
```

#### Machine Learning (2 packages, ~500 MB)
```
scikit-learn>=1.3.0     # ML algorithms
hdbscan>=0.8.33         # Density-based clustering
```

#### LLM APIs (2 packages, ~50 MB)
```
openai>=1.6.1           # OpenAI API client
anthropic>=0.7.7        # Anthropic API client
```

**Note:** PyTorch alone is 2+ GB. Consider CPU-only version if GPU not needed.

---

## 3. requirements-test.txt (Testing)

**Purpose:** Testing framework and utilities

**Install:** `pip install -r requirements.txt -r requirements-test.txt`

**Size:** ~200 MB | **Time:** 5-10 minutes

### Package Categories

#### Core Testing (8 packages)
```
pytest>=7.4.3           # Testing framework
pytest-asyncio>=0.21.1  # Async test support
pytest-cov>=4.1.0       # Coverage reporting
pytest-xdist>=3.5.0     # Parallel execution
pytest-timeout>=2.2.0   # Test timeouts
pytest-html>=4.1.0      # HTML reports
pytest-json-report>=1.5.0 # JSON reports
pytest-benchmark>=4.0.0 # Performance tests
```

#### Framework-Specific (3 packages)
```
pytest-aiohttp>=1.0.5   # aiohttp testing
pytest-celery>=0.0.0    # Celery testing
pytest-redis>=3.0.2     # Redis testing
```

#### Test Utilities (4 packages)
```
pytest-mock>=3.12.0     # Mocking support
pytest-env>=1.1.0       # Environment variables
faker>=20.0.0           # Fake data generation
factory-boy>=3.3.0      # Test fixtures
```

#### Coverage (2 packages)
```
coverage[toml]>=7.3.0   # Coverage measurement
codecov>=2.1.13         # Codecov integration
```

#### Load Testing (1 package)
```
locust>=2.18.0          # Load testing framework
```

#### Mocking (2 packages)
```
responses>=0.24.0       # HTTP response mocking
fakeredis>=2.20.0       # Redis mocking
```

---

## 4. requirements-dev.txt (Development)

**Purpose:** Development tools for code quality and productivity

**Install:** `pip install -r requirements.txt -r requirements-dev.txt`

**Size:** ~300 MB | **Time:** 5-10 minutes

### Package Categories

#### Code Formatting (3 packages)
```
black>=23.12.1          # Code formatter
isort>=5.13.0           # Import sorter
autopep8>=2.0.4         # PEP 8 formatter
```

#### Linting (5 packages)
```
flake8>=7.0.0           # Style guide enforcement
flake8-docstrings>=1.7.0 # Docstring linting
flake8-bugbear>=23.12.0 # Additional checks
pylint>=3.0.0           # Code analysis
mypy>=1.7.1             # Static type checker
```

#### Security (2 packages)
```
bandit>=1.7.5           # Security vulnerability scanner
safety>=2.3.5           # Dependency security checker
```

#### Type Stubs (3 packages)
```
types-redis>=4.6.0      # Redis type stubs
types-protobuf>=4.24.0  # Protobuf type stubs
types-requests>=2.31.0  # Requests type stubs
```

#### Documentation (4 packages)
```
sphinx>=7.2.0           # Documentation generator
sphinx-rtd-theme>=2.0.0 # ReadTheDocs theme
sphinx-autodoc-typehints>=1.25.0 # Type hints
myst-parser>=2.0.0      # Markdown support
```

#### Development Tools (4 packages)
```
ipython>=8.18.0         # Enhanced Python shell
ipdb>=0.13.13           # Python debugger
rich>=13.7.0            # Pretty printing
pre-commit>=3.6.0       # Git hooks
```

#### Build Tools (4 packages)
```
build>=1.0.3            # Build backend
twine>=4.0.2            # Package uploader
wheel>=0.42.0           # Wheel builder
setuptools>=69.0.0      # Package builder
```

#### Environment (1 package)
```
python-decouple>=3.8    # Settings separation
```

---

## 5. requirements-all.txt (Complete)

**Purpose:** All dependencies for complete development environment

**Install:** `pip install -r requirements-all.txt`

**Size:** ~8-10 GB | **Time:** 20-40 minutes

**Includes:**
- All production dependencies
- All ML/AI dependencies
- All testing dependencies
- All development dependencies

**Use case:** Full development setup with all capabilities

---

## Installation Guide

### Quick Start

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Upgrade pip
pip install --upgrade pip

# 3. Choose installation:

# Production only
pip install -r requirements.txt

# Production + ML
pip install -r requirements.txt -r requirements-ml.txt

# Development
pip install -r requirements.txt -r requirements-ml.txt \
            -r requirements-test.txt -r requirements-dev.txt

# Complete
pip install -r requirements-all.txt
```

### Automated Installation

```bash
# Run installation script
./scripts/install.sh

# Or with direct script
bash scripts/install.sh
```

### Verify Installation

```bash
# Run verification script
python scripts/verify_dependencies.py
```

---

## Dependency Version Management

### Version Pinning Strategy

- **Production (`requirements.txt`):** Use `>=` for flexibility with upper bounds
- **ML packages:** Pin major versions due to frequent breaking changes
- **Development tools:** Allow minor updates
- **Testing:** Pin exact versions for reproducibility

### Updating Dependencies

```bash
# Check for outdated packages
pip list --outdated

# Update specific package
pip install --upgrade <package-name>

# Update all (carefully!)
pip install --upgrade -r requirements.txt

# Generate updated requirements
pip freeze > requirements-frozen.txt
```

### Version Compatibility

| Python | Supported | Recommended |
|--------|-----------|-------------|
| 3.11.x | ✅ Yes | ✅ Recommended |
| 3.12.x | ✅ Yes | ✅ Recommended |
| 3.10.x | ⚠️ Limited | Not recommended |
| 3.9.x | ❌ No | Upgrade required |

---

## Platform-Specific Notes

### Linux (Ubuntu/Debian)

```bash
# Install system dependencies
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
sudo apt install build-essential python3-dev  # For C extensions

# Install requirements
pip install -r requirements.txt
```

### macOS

```bash
# Using Homebrew
brew install python@3.11

# For Apple Silicon (M1/M2)
# Some packages may need ARM builds
arch -arm64 pip install -r requirements.txt
```

### Windows

```bash
# Using Python from python.org
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Or use WSL2 (recommended)
wsl --install Ubuntu
# Then follow Linux instructions
```

---

## Service-Specific Requirements

Each service also has its own `requirements.txt`:

```
services/
├── auth_service/requirements.txt
├── caching_service/requirements.txt
├── consolidation_service/requirements.txt
├── distillation_service/requirements.txt
├── embedding_service/requirements.txt
├── episodic_memory_service/requirements.txt
├── executor_service/requirements.txt
├── memory_manager_service/requirements.txt
├── meta_planner_service/requirements.txt
├── monitoring_aggregator_service/requirements.txt
├── semantic_memory_service/requirements.txt
├── vector_store_service/requirements.txt
└── working_memory_service/requirements.txt
```

**Note:** Service-specific files are used in Dockerfiles. Root-level files are for local development.

---

## Troubleshooting

### Common Issues

#### 1. PyTorch installation too large

**Solution:** Use CPU-only version
```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

#### 2. redis[hiredis] build fails

**Solution:** Install without hiredis
```bash
pip install redis>=5.0.0
```

#### 3. Memory error during install

**Solution:** Install without cache
```bash
pip install --no-cache-dir -r requirements.txt
```

#### 4. SSL certificate error

**Solution:** Use trusted hosts
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

---

## Package Size Reference

| Package | Approximate Size |
|---------|-----------------|
| torch (CPU) | 2.0 GB |
| torch (GPU) | 2.5 GB |
| transformers | 1.5 GB |
| sentence-transformers | 500 MB |
| scikit-learn | 300 MB |
| pandas | 150 MB |
| numpy | 50 MB |
| All others | 500 MB |

---

## Next Steps

1. **Install dependencies** using one of the methods above
2. **Verify installation** with `python scripts/verify_dependencies.py`
3. **Run tests** to ensure everything works: `pytest`
4. **Start services** with Docker Compose: `docker-compose up -d`

---

**Last Updated:** November 18, 2025
**Maintainer:** O-RAG Development Team
