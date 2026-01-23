# Semantic Memory Service Dockerfile
# Multi-stage build for production deployment

# Stage 1: Builder
FROM python:3.13-slim as builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY services/semantic_memory_service/requirements.txt ./service_requirements.txt
COPY shared/utils/python/requirements.txt ./shared_requirements.txt

# Create virtual environment and install dependencies
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
    RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r shared_requirements.txt && \
    pip install --no-cache-dir -r service_requirements.txt

# Stage 2: Runtime
FROM python:3.13-slim

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app:${PYTHONPATH}" \
    \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy application code
COPY services/semantic_memory_service/__init__.py services/semantic_memory_service/config.py services/semantic_memory_service/semantic_memory.py services/semantic_memory_service/main.py ./

# Copy shared utilities and schemas
COPY shared/utils/python /app/shared/utils/python
COPY shared/schemas/python /app/shared/schemas/python

# Pre-download the embedding model to avoid runtime delays
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-mpnet-base-v2')"

# Create non-root user
RUN useradd -m -u 1000 semanticuser && \
    mkdir -p /home/semanticuser/.cache && \
    cp -r /root/.cache/torch /home/semanticuser/.cache/ 2>/dev/null || true && \
    cp -r /root/.cache/huggingface /home/semanticuser/.cache/ 2>/dev/null || true && \
    chown -R semanticuser:semanticuser /app /home/semanticuser/.cache

USER semanticuser

# Expose port
EXPOSE 8005

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8005/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "-m", "main"]
