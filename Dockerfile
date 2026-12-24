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
# Python is uv's managed build, as in development and CI, because it carries
# its own, recent SQLite (docs/decisions/0013-sqlite-from-uv-python.md). Its
# minor version follows .python-version; its patch, and so the SQLite, is the
# newest this uv knows, so both move with uv's image. uv stays inside the
# required-version range of pyproject.toml. With downloads "manual", only
# `uv python install` fetches a Python; `uv sync` uses that one or fails.
# --no-build refuses to build any dependency from source, so no dependency's
# setup code runs; uv still builds this project's own wheel with uv_build.
FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979 AS server
COPY --from=ghcr.io/astral-sh/uv:0.14.0@sha256:63f073253f2826c7776cfd6072c08003422c4ada0ed87c7edc734ad2358f2c7f /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=manual \
    UV_PYTHON_INSTALL_DIR=/python \
    UV_PROJECT_ENVIRONMENT=/app/.venv
WORKDIR /src
COPY .python-version ./
RUN uv python install --no-bin
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-build
COPY README.md LICENSE ./
COPY src/ src/
RUN uv sync --locked --no-dev --no-editable --no-build

# The base of the server's stage. It carries no certificate authorities, which
# a login needs to check the login service's certificate. Their version is not
# pinned: Debian drops the old package when it publishes a new one.
FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979
RUN apt-get update \
    && apt-get install --yes --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --system --no-create-home --uid 10001 notebook
# At the same path as in the server's stage: the environment points to it.
COPY --from=server /python /python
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
