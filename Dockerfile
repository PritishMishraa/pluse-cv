FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libegl1 \
    libgl1 \
    libgles2 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml ./
RUN uv sync --no-dev

COPY apps/api ./apps/api

ENV PYTHONPATH=/app/apps/api/src
ENV PORT=8080

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
