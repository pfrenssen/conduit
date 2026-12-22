# Conduit MCP server (HTTP/SSE).
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

FROM python:3.15-slim-trixie AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_NO_CACHE=1 \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=0

COPY --from=uv /uv /bin/uv

WORKDIR /app

# The dependencies of uv.lock, in a layer that a change of the code keeps.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY README.md LICENSE ./
COPY conduit ./conduit
RUN uv sync --locked --no-editable

FROM python:3.15-slim-trixie

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN useradd --create-home --no-log-init --uid 1000 appuser

COPY --from=builder /app/.venv /app/.venv

USER appuser

EXPOSE 8000

# SSE transport: per-request token via X-PHABRICATOR-TOKEN; PHABRICATOR_URL required at startup.
CMD ["conduit-mcp", "--host", "0.0.0.0", "--port", "8000"]
