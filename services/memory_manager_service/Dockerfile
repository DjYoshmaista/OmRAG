FROM python:3.13-slim as builder

WORKDIR /build

ARG PIP_EXTRA_INDEX_URL
ARG INSTALL_INTEL_GPU=0

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements
COPY shared/utils/python/requirements.txt /tmp/shared_requirements.txt
COPY services/memory_manager_service/requirements.txt /tmp/service_requirements.txt

# Install Python dependencies
RUN if [ -n "$PIP_EXTRA_INDEX_URL" ]; then EXTRA_INDEX="--extra-index-url $PIP_EXTRA_INDEX_URL"; else EXTRA_INDEX=""; fi && \
    pip install --no-cache-dir $EXTRA_INDEX -r /tmp/shared_requirements.txt && \
    pip install --no-cache-dir $EXTRA_INDEX -r /tmp/service_requirements.txt && \
    if [ "$INSTALL_INTEL_GPU" = "1" ]; then pip install --no-cache-dir $EXTRA_INDEX intel-extension-for-pytorch oneccl_bindings_for_pytorch; fi

# Final stage
FROM python:3.13-slim

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy service code
COPY services/memory_manager_service/ /app/

# Create models directory
RUN mkdir -p models

# Expose port
EXPOSE 8007

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8007/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "main.py"]
