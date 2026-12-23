FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.16 /uv /usr/local/bin/uv

WORKDIR /app
ENV UV_NO_CACHE=1 PYTHONDONTWRITEBYTECODE=1

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --group dev --no-install-project

COPY README.md ./
COPY src/ src/
RUN uv sync --locked --group dev
COPY tests/ tests/

CMD ["uv", "run", "--no-sync", "pytest", "-q"]
