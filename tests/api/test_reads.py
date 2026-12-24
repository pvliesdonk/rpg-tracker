# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of what every read of the notebook's data shares."""

import re

import httpx2
import pytest

from tests.support.login import AS_DEVELOPER
from whatshisname.api.app import create_app
from whatshisname.api.reads import position_from_text, position_text
from whatshisname.storage.reading import Position

GENERATION = bytes(range(16))


@pytest.mark.small
def test_a_position_is_one_text_that_needs_no_quoting() -> None:
    # Bytes that ordinary base64 writes with "+", "/" and "=".
    text = position_text(Position(generation=b"\xfb\xff" * 8, number=2**63 - 1))
    assert re.fullmatch(r"[A-Za-z0-9_-]{32}", text)


@pytest.mark.small
def test_a_position_keeps_its_form() -> None:
    # A client may hold one across an update of the server.
    text = position_text(Position(generation=GENERATION, number=258))
    assert text == "AAECAwQFBgcICQoLDA0ODwAAAAAAAAEC"


@pytest.mark.small
def test_another_generation_with_the_same_number_is_another_position() -> None:
    texts = {
        position_text(Position(generation=generation, number=7))
        for generation in (GENERATION, GENERATION[::-1])
    }
    assert len(texts) == 2


@pytest.mark.small
def test_a_position_is_read_back_from_its_text() -> None:
    for position in (Position(GENERATION, 258), Position(b"\xfb\xff" * 8, 2**64 - 1)):
        assert position_from_text(position_text(position)) == position


@pytest.mark.small
@pytest.mark.parametrize(
    "text",
    ["", "A", "A" * 31, "A" * 36, "AAECAwQFBgcICQoLDA0ODwAAAAAAAAEC!", "\u00e9" * 32],
    ids=["none", "no bytes", "too short", "too long", "a mark more", "other letters"],
)
def test_text_that_no_position_is_written_as_is_none(text: str) -> None:
    assert position_from_text(text) is None


@pytest.mark.small
@pytest.mark.anyio
async def test_a_route_that_reads_says_that_the_application_has_no_database() -> None:
    transport = httpx2.ASGITransport(app=create_app(AS_DEVELOPER))
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        with pytest.raises(RuntimeError, match="without a database"):
            await http.get("/api/campaigns")
