FROM python:3.14-slim
WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --all-groups
COPY src ./src
COPY tests ./tests
CMD ["uv", "run", "--no-sync", "pytest", "-q"]
