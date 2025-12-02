FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY services/memory_manager_service/requirements.txt ./service_requirements.txt
COPY shared/utils/python/requirements.txt ./shared_requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r shared_requirements.txt && \
    pip install --no-cache-dir -r service_requirements.txt

# Copy service code
COPY services/memory_manager_service/ .

# Create models directory
RUN mkdir -p models

# Expose port
EXPOSE 8007

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8007/health')"

# Set Python path
ENV PYTHONPATH="/app:${PYTHONPATH}"

# Run service
CMD ["python", "-m", "main"]
