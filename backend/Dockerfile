# ==============================================================================
# Backend Dockerfile - Analytics Intelligence & BI Reporting Platform
# Python 3.13 Slim Linux Image
# ==============================================================================

FROM python:3.13-slim

WORKDIR /app

# Install system dependencies for PostgreSQL client drivers and compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy backend, ML, and GenAI requirements and install Python dependencies
COPY backend/requirements.txt /app/backend/requirements.txt
COPY machine_learning/requirements.txt /app/machine_learning/requirements.txt
COPY generative_ai/requirements.txt /app/generative_ai/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r /app/backend/requirements.txt \
    -r /app/machine_learning/requirements.txt \
    -r /app/generative_ai/requirements.txt

# Copy source code directories
COPY backend/ /app/backend/
COPY etl/ /app/etl/
COPY database/ /app/database/
COPY machine_learning/ /app/machine_learning/
COPY generative_ai/ /app/generative_ai/

# Create empty data directories (actual data lives in the database, not local files)
RUN mkdir -p /app/data/raw /app/data/staging /app/data/processed /app/data/rejected /app/data/sample

# Set Python path to include root /app so etl, ml, generative_ai, and backend are mutually discoverable
ENV PYTHONPATH="/app:/app/backend"
ENV PYTHONUNBUFFERED=1
ENV ENVIRONMENT=production

# Expose FastAPI HTTP port
EXPOSE 8000

# Healthcheck probe against the FastAPI health endpoint
HEALTHCHECK --interval=15s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:${PORT:-8000}/api/v1/health || exit 1

# Start Uvicorn ASGI server bound to all interfaces (supports $PORT for PaaS platforms like Render/Railway)
WORKDIR /app/backend
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
