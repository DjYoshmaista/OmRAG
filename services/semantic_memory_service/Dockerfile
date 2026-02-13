# Semantic Memory Service Dockerfile
# Multi-stage build for production deployment

# Stage 1: Builder
FROM python:3.13-slim as builder

WORKDIR /build

ARG PIP_EXTRA_INDEX_URL
ARG INSTALL_INTEL_GPU=0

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
    if [ -n "$PIP_EXTRA_INDEX_URL" ]; then EXTRA_INDEX="--extra-index-url $PIP_EXTRA_INDEX_URL"; else EXTRA_INDEX=""; fi && \
    pip install --no-cache-dir $EXTRA_INDEX -r shared_requirements.txt && \
    pip install --no-cache-dir $EXTRA_INDEX -r service_requirements.txt && \
    if [ "$INSTALL_INTEL_GPU" = "1" ]; then pip install --no-cache-dir $EXTRA_INDEX intel-extension-for-pytorch oneccl_bindings_for_pytorch; fi

# Stage 2: Runtime
FROM python:3.13-slim

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy application code
COPY services/semantic_memory_service/config.py services/semantic_memory_service/semantic_memory.py services/semantic_memory_service/main.py ./

# Copy shared utilities and schemas
COPY shared/utils/python /app/shared/utils/python
COPY shared/schemas/python /app/shared/schemas/python

# Create non-root user
RUN useradd -m -u 1000 semanticuser && \
    chown -R semanticuser:semanticuser /app

USER semanticuser

# Expose port
EXPOSE 8005

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8005/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "main.py"]
