# Training Service Dockerfile
# Port: 8015
# ✓ FUNCTIONAL

FROM python:3.12-slim as builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY services/training_service/requirements.txt ./service_requirements.txt

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r service_requirements.txt

# Runtime
FROM python:3.12-slim

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app:${PYTHONPATH}" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy application code
COPY services/training_service/conf.py services/training_service/models.py services/training_service/mock_clients.py services/training_service/metrics.py services/training_service/simulator.py services/training_service/training_manager.py services/training_service/main.py ./

# Create non-root user
RUN useradd -m -u 1000 traininguser && \
    chown -R traininguser:traininguser /app

USER traininguser

# Expose port
EXPOSE 8015

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8015/health', timeout=5.0)" || exit 1

# Run the service
CMD ["python", "-m", "main"]
