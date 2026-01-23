# Embedding Service Dockerfile
# Optimized with shared ML base image

# Stage 1: Builder
FROM localhost/omrag-base-ml:latest as builder

WORKDIR /build

# Copy service-specific requirements only
COPY services/embedding_service/requirements.txt /tmp/service-requirements.txt

# Install ONLY service-unique dependencies (ML deps already in omrag-base-ml)
# Use --no-deps to prevent reinstalling torch, transformers, etc.
RUN pip install --no-cache-dir --no-deps -r /tmp/service-requirements.txt

# Clean up unnecessary files from venv
RUN find /opt/venv -name "*.pyc" -delete && \
    find /opt/venv -name "*.pyo" -delete && \
    find /opt/venv -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true

# Stage 2: Runtime
FROM localhost/omrag-base-ml:latest

WORKDIR /app

# Copy enhanced virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app:${PYTHONPATH}" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy application code
COPY services/embedding_service/config.py \
     services/embedding_service/embedder.py \
     services/embedding_service/main.py \
     ./

# Copy shared utilities and schemas
COPY shared/utils/python /app/shared/utils/python
COPY shared/schemas/python /app/shared/schemas/python

# Create non-root user
RUN useradd -m -u 1000 embeduser && \
    chown -R embeduser:embeduser /app

USER embeduser

# Expose port
EXPOSE 8002

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8002/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "-m", "main"]
