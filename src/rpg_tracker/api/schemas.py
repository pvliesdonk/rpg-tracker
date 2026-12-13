# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Shapes of what the API sends and receives."""

from pydantic import BaseModel


class VersionInfo(BaseModel):
    """Which software is answering, and which version of it."""

    name: str
    version: str
