# ===========================================
# AI Social Media Manager - Backend Dockerfile
# ===========================================
# Multi-stage build for LangGraph API server

# ========================
# Stage 1: Builder
# ========================
FROM python:3.11-slim as builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
ENV POETRY_HOME=/opt/poetry
ENV POETRY_VERSION=1.7.1
RUN curl -sSL https://install.python-poetry.org | python3 - && \
    ln -s /opt/poetry/bin/poetry /usr/local/bin/poetry

# Copy dependency files
COPY pyproject.toml ./
COPY README.md ./

# Export dependencies to requirements.txt
RUN poetry export -f requirements.txt --output requirements.txt --without-hashes

# Install dependencies
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /wheels -r requirements.txt

# ========================
# Stage 2: Runtime
# ========================
FROM python:3.11-slim as runtime

# Create non-root user
RUN groupadd -r aismm && useradd -r -g aismm aismm

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

# Copy wheels from builder
COPY --from=builder /wheels /wheels
COPY --from=builder /build/requirements.txt .

# Install Python packages
RUN pip install --no-cache /wheels/* && rm -rf /wheels

# Install LangGraph CLI
RUN pip install --no-cache-dir langgraph-cli langgraph-api langchain-mcp-adapters

# Copy application code
COPY --chown=aismm:aismm . .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app
ENV PORT=2024

# Expose LangGraph API port
EXPOSE 2024

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:2024/health || exit 1

# Switch to non-root user
USER aismm

# Run LangGraph server
CMD ["langgraph", "up", "--host", "0.0.0.0", "--port", "2024"]

