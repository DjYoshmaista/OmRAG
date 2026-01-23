# Multi-stage build for GPU Router Service
# Uses omrag-base-standard (no ML dependencies needed for routing logic)

FROM localhost/omrag-base-standard:latest as builder

WORKDIR /build

# Copy service-specific requirements
COPY services/gpu_router_service/requirements.txt /tmp/service-requirements.txt

# Install service-unique dependencies (if any)
RUN if [ -s /tmp/service-requirements.txt ]; then \
        pip install --no-cache-dir --no-deps -r /tmp/service-requirements.txt; \
    fi

# Clean up Python cache files
RUN find /opt/venv -name "*.pyc" -delete && \
    find /opt/venv -name "*.pyo" -delete && \
    find /opt/venv -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true

# Runtime stage
FROM localhost/omrag-base-standard:latest

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app:${PYTHONPATH}" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    GPU_ROUTER_HOST="0.0.0.0" \
    GPU_ROUTER_PORT="8018"

# Copy service code
COPY services/gpu_router_service/*.py ./

# Copy shared utilities
COPY shared/utils/python /app/shared/utils/python
COPY shared/schemas/python /app/shared/schemas/python

# Create non-root user
RUN useradd -m -u 1000 gpurouter && \
    chown -R gpurouter:gpurouter /app

USER gpurouter

# Expose GPU Router port
EXPOSE 8018

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8018/health', timeout=5.0)" || exit 1

# Run the GPU Router Service
CMD ["python", "-m", "main"]
