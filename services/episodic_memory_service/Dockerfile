# Episodic Memory Service Dockerfile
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
COPY services/episodic_memory_service/requirements.txt ./service_requirements.txt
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
COPY services/episodic_memory_service/__init__.py services/episodic_memory_service/config.py services/episodic_memory_service/episodic_memory.py services/episodic_memory_service/main.py ./

# Copy shared utilities and schemas
COPY shared/utils/python /app/shared/utils/python
COPY shared/schemas/python /app/shared/schemas/python

# Pre-download the embedding model to avoid runtime delays
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-mpnet-base-v2')"

# Create non-root user
RUN useradd -m -u 1000 episodicuser && \
    mkdir -p /home/episodicuser/.cache && \
    cp -r /root/.cache/torch /home/episodicuser/.cache/ 2>/dev/null || true && \
    cp -r /root/.cache/huggingface /home/episodicuser/.cache/ 2>/dev/null || true && \
    chown -R episodicuser:episodicuser /app /home/episodicuser/.cache

USER episodicuser

# Expose port
EXPOSE 8004

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8004/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "-m", "main"]
