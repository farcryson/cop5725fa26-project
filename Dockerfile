
FROM python:3.11-slim

WORKDIR /app

# Install uv for reproducible dependencies.
RUN pip install --no-cache-dir uv

# Install dependencies using the existing lockfile.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

COPY . .

EXPOSE 8501