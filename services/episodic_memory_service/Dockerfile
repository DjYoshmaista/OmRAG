# Episodic Memory Service Dockerfile
# Optimized with shared base image

# Stage 1: Builder
FROM localhost/omrag-base-ml:latest as builder

WORKDIR /build

# Copy service-specific requirements only
COPY services/episodic_memory_service/requirements.txt /tmp/service-requirements.txt

# Install service-unique dependencies
# pip will check and use already-installed base deps from omrag-base-ml
RUN pip install --no-cache-dir -r /tmp/service-requirements.txt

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
COPY services/episodic_memory_service/*.py ./

# Copy shared utilities
COPY shared /app/shared

# Create non-root user
RUN useradd -m -u 1000 episodic_memoryuser && \
    chown -R episodic_memoryuser:episodic_memoryuser /app

USER episodic_memoryuser

# Expose port
EXPOSE 8004

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8004/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "-m", "main"]
