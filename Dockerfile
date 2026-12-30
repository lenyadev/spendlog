# --- Stage 1: Сборка Rust-экспортера ---
FROM rust:1-slim-bookworm AS exporter-builder

WORKDIR /build

COPY exporter/Cargo.toml exporter/Cargo.lock ./
COPY exporter/src ./src
COPY exporter/assets ./assets

RUN --mount=type=cache,target=/usr/local/cargo/registry \
    --mount=type=cache,target=/build/target \
    cargo build --release && \
    cp /build/target/release/spendlog-exporter /usr/local/bin/spendlog-exporter

# ---------- Stage 2: Сборка Python бэкенда ----------
FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim AS builder

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

COPY pyproject.toml uv.lock ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

# ---------- runtime ----------
FROM python:3.14-slim-bookworm

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH="/app/src"

RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -s /sbin/nologin appuser

COPY --from=builder --chown=appuser:appgroup /app/.venv /app/.venv

COPY --chown=appuser:appgroup src/ ./src/
COPY --chown=appuser:appgroup pyproject.toml ./
COPY --chown=appuser:appgroup alembic.ini ./
COPY --chown=appuser:appgroup migrations/ ./migrations/
COPY --from=exporter-builder /usr/local/bin/spendlog-exporter /usr/local/bin/spendlog-exporter
ENV EXPORTER_BIN_PATH=/usr/local/bin/spendlog-exporter

USER 10001

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"

CMD ["uvicorn", "spendlog.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
