# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that writes the API description for the client's generator."""

import json

import pytest

from rpg_tracker.api.app import create_app
from scripts.export_openapi import main, render
from tests.support.login import AS_LOCAL_PROXY

pytestmark = pytest.mark.small


def test_render_is_the_description_the_application_serves() -> None:
    assert json.loads(render()) == create_app(AS_LOCAL_PROXY).openapi()


def test_render_is_indented_and_ends_with_a_newline() -> None:
    # One line per value, so a change to the API reads as a small diff.
    text = render()
    assert text.endswith("}\n")
    assert '\n  "openapi": ' in text


def test_main_writes_the_description_to_standard_output(capsys: pytest.CaptureFixture[str]) -> None:
    main()
    assert capsys.readouterr().out == render()
