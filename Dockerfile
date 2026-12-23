# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT

# One image that serves the API and the client's build from one origin.
# Build: `make image`. Run: `docker compose up` with compose.yaml beside this file.
# Each base is pinned by digest; Renovate moves the tag and the digest together.
# How Docker, uv and uvicorn behave here: docs/design/reference/container-image-ci.md.

# The client's build: static files and the fallback page index.html.
# Node's major version follows client/.node-version.
FROM node:26-slim@sha256:a74d637856659a6f5bb7e8e815a0c9c0be1901711ae0d0279c1e8a53e8d0c27e AS client
WORKDIR /src/client
COPY client/package.json client/package-lock.json client/.npmrc ./
# No install script runs (client/.npmrc says so too).
RUN npm ci --ignore-scripts
COPY client/ ./
RUN npm run build

# The server and its locked dependencies, installed into a virtual environment
# as a wheel, not as an editable checkout, so no source tree is needed at runtime.
# Python's minor version follows .python-version; uv stays inside the
# required-version range of pyproject.toml.
# --no-build refuses to build any dependency from source, so no dependency's
# setup code runs; uv still builds this project's own wheel with uv_build.
FROM python:3.15-slim@sha256:614f36057c9e5cc2d5e0f537d9e6986170e27bc010d05aefe969ab3e11da9f5f AS server
COPY --from=ghcr.io/astral-sh/uv:0.13.7@sha256:96f40d3904aad8d0bd010539001d36c8e2188b981e1334471a90c4a1d93bb490 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/app/.venv
WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-build
COPY README.md LICENSE ./
COPY src/ src/
RUN uv sync --locked --no-dev --no-editable --no-build

FROM python:3.15-slim@sha256:614f36057c9e5cc2d5e0f537d9e6986170e27bc010d05aefe969ab3e11da9f5f
RUN useradd --system --no-create-home --uid 10001 notebook
COPY --from=server /app/.venv /app/.venv
COPY --from=client /src/client/build /app/client
ENV PATH=/app/.venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    WHATSHISNAME_CLIENT_DIR=/app/client
USER notebook
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"]
# Exactly one server process: live updates will be held in its memory
# (docs/decisions/0003-single-server-process.md). Never add --workers.
CMD ["whatshisname", "--host", "0.0.0.0", "--port", "8000"]
