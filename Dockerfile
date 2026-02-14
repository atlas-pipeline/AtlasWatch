# AtlasWatch Dockerfile
# Production-ready Python FastAPI container

FROM python:3.12-slim as builder

# Security: Run as non-root
RUN groupadd -r atlas && useradd -r -g atlas atlas

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first (cache optimization)
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Production stage
FROM python:3.12-slim

# Security: Run as non-root
RUN groupadd -r atlas && useradd -r -g atlas atlas

# Install runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy Python packages from builder
COPY --from=builder /root/.local /home/atlas/.local
ENV PATH=/home/atlas/.local/bin:$PATH

# Copy application code
COPY --chown=atlas:atlas . .

# Create data directory for SQLite
RUN mkdir -p /app/data && chown -R atlas:atlas /app/data

# Switch to non-root user
USER atlas

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/stats || exit 1

# Run the web server
CMD ["python", "web_server.py"]
