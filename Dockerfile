# ==============================================================================
# Multi-Stage Production Dockerfile for Google Cloud Run
# Optimized for minimal image size (< 150MB), non-root security, and instant boot.
# ==============================================================================

# Stage 1: Build Dependencies
FROM python:3.11-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Minimal Runtime Container
FROM python:3.11-slim AS runtime

WORKDIR /app

# Create non-root system user for security
RUN groupadd -r appuser && useradd -r -g appuser -u 1000 appuser

# Copy installed wheels from builder stage
COPY --from=builder /root/.local /home/appuser/.local
ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PORT=8080

# Copy application source code
COPY app ./app

# Set ownership to non-root user
RUN chown -R appuser:appuser /app

USER appuser

# Expose Google Cloud Run default port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/healthz')" || exit 1

# Start Uvicorn production server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "2", "--proxy-headers"]
