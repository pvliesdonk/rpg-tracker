# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The application factory."""

from fastapi import FastAPI

from rpg_tracker import __version__
from rpg_tracker.api.schemas import VersionInfo

_NAME = "rpg-tracker"


def create_app() -> FastAPI:
    """Build the application.

    The API description and its interactive page are served under /api as
    well, so the client owns every path outside it.

    Returns:
        A new application with every route registered.
    """
    app = FastAPI(
        title=_NAME,
        version=__version__,
        openapi_url="/api/openapi.json",
        docs_url="/api/docs",
        redoc_url=None,
    )

    @app.get("/api/version")
    async def read_version() -> VersionInfo:
        """Report which software is answering, and which version of it."""
        return VersionInfo(name=_NAME, version=__version__)

    return app
