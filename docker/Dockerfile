FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app
WORKDIR /app
COPY pyproject.toml /app/pyproject.toml
COPY config /app/config
COPY schemas /app/schemas
COPY observability /app/observability
COPY tools /app/tools
COPY agents /app/agents
COPY tests /app/tests
COPY main.py /app/main.py
RUN pip install --no-cache-dir google-genai>=1.0.0 polars>=1.12.0 fastapi>=0.115.0 uvicorn>=0.32.0 pytest>=8.3.0 \
    && mkdir -p /app/logs && chown -R 65534:65534 /app && chmod -R u=rX,go=rX /app
USER 65534:65534
