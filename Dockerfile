# ---- Stage 1: Builder ----
# This stage installs all dependencies in a temporary image
FROM python:3.10-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- Stage 2: Runtime ----
# This is the final lean image - only copies what's needed to run
FROM python:3.10-slim AS runtime

WORKDIR /app

# Copy only the installed packages from builder, not the build tools
COPY --from=builder /install /usr/local

# Copy only the system libs needed at runtime
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user for security compliance
RUN useradd --create-home --shell /bin/bash appuser

# Copy application code and model
COPY app/ app/
COPY fire-models/ fire-models/

# Give the non-root user ownership
RUN mkdir -p /home/appuser/.config/Ultralytics && \
    chown -R appuser:appuser /app /home/appuser/.config

# Switch to non-root user
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

