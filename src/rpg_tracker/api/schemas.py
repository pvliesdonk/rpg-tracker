# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Shapes of what the API sends and receives."""

from typing import Literal

from pydantic import BaseModel


class Health(BaseModel):
    """That the server is up, and nothing else."""

    status: Literal["up"]


class Person(BaseModel):
    """The person asking, named as the owner's proxy names them."""

    name: str


class VersionInfo(BaseModel):
    """Which software is answering, and which version of it."""

    name: str
    version: str
