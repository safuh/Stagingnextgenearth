# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:0.12.13 AS builder
FROM python:3.13-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    UV_NO_DEV=1 \
    UV_LINK_MODE=copy \
    UV_CACHE_DIR=/tmp/uv-cache \
    VIRTUAL_ENV=/app/.venv \
    PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH="/app/src"

COPY --from=builder /uv /uvx /bin/

RUN apt-get update \
    && apt-get install -y --no-install-recommends libexpat1 \
    && rm -rf /var/lib/apt/lists/* \
    && addgroup --system app \
    && adduser --system --ingroup app app
WORKDIR /app

COPY pyproject.toml uv.lock README.md alembic.ini ./
RUN uv sync --locked --no-dev --no-install-project --no-editable

COPY src ./src
COPY alembic ./alembic
COPY scripts ./scripts

# CHIRPS area extraction decodes provider GeoTIFF rasters at runtime.
# Pin the geospatial binary separately from the base application lock set.
RUN uv sync --locked --no-dev --no-editable \
    && uv pip install --python /app/.venv/bin/python \
        "rasterio==1.4.3" \
        "cdsapi>=0.7,<1" \
        "xarray>=2024.7,<2027" \
        "netCDF4>=1.7,<2" \
    && chown -R app:app /app

USER app
EXPOSE 10000

# Run migrations in the actual release container, using the exact installed
# environment and DATABASE_URL that the application will use.
CMD ["/bin/sh", "-c", "alembic upgrade head && python scripts/seed_nextgen_demo.py --organization-slug next-gen-for-earth-demo && exec uvicorn stagingnextgenearth.app:create_app --factory --host 0.0.0.0 --port ${PORT:-10000}"]
