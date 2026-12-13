# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that holds the server's boundary rule."""

from typing import TYPE_CHECKING

import pytest

from scripts.check_boundary import main, violations

if TYPE_CHECKING:
    from pathlib import Path

MODULE = "rpg_tracker.domain.rules"


@pytest.mark.small
@pytest.mark.parametrize(
    "source",
    [
        "import unicodedata",
        "import os.path",
        "from collections.abc import Sequence",
        "from __future__ import annotations",
        "import rpg_tracker.domain.text",
        "from rpg_tracker.domain import text",
        "from rpg_tracker import domain",
        "from . import text",
        "from .text import fold",
        # Calls that import nothing.
        "len([])",
        "(lambda: 0)()",
        # A method that shares a builtin's name is another function.
        "re.compile('x')",
        "pattern.exec(text)",
    ],
)
def test_standard_library_and_domain_imports_pass(source: str) -> None:
    assert violations(source, MODULE) == []


@pytest.mark.small
@pytest.mark.parametrize(
    ("source", "refused"),
    [
        ("import fastapi", "fastapi"),
        ("from pydantic import BaseModel", "pydantic"),
        ("import starlette.requests", "starlette.requests"),
        # Not a dependency today: the allow list refuses it all the same.
        ("import sqlalchemy", "sqlalchemy"),
        # The standard library's own database modules.
        ("import sqlite3", "sqlite3"),
        ("from dbm import open", "dbm"),
        ("import shelve", "shelve"),
        ("import _sqlite3", "_sqlite3"),
        # Modules that import a module named by a string.
        ("import importlib", "importlib"),
        ("from importlib import import_module", "importlib"),
        ("import runpy", "runpy"),
        ("import builtins", "builtins"),
        ("from pkgutil import resolve_name", "pkgutil"),
        ("import timeit", "timeit"),
        # Another part of the application, such as the web layer.
        ("from rpg_tracker.api import schemas", "rpg_tracker.api"),
        ("from rpg_tracker import api", "rpg_tracker.api"),
        ("from ..api.schemas import Version", "rpg_tracker.api.schemas"),
        ("from .. import api", "rpg_tracker.api"),
    ],
)
def test_framework_and_other_imports_are_refused(source: str, refused: str) -> None:
    assert violations(source, MODULE) == [(1, f"imports {refused}")]


@pytest.mark.small
def test_relative_import_of_a_package_starts_from_the_package_itself() -> None:
    # In rpg_tracker/domain/__init__.py, "." is the domain package and ".." is rpg_tracker.
    assert violations("from . import text", "rpg_tracker.domain", is_package=True) == []
    assert violations("from .. import api", "rpg_tracker.domain", is_package=True) == [
        (1, "imports rpg_tracker.api")
    ]


@pytest.mark.small
def test_relative_import_above_the_top_package_is_refused() -> None:
    assert violations("from .... import x", MODULE) == [(1, "imports beyond the top package")]


@pytest.mark.small
def test_import_inside_a_function_or_type_checking_block_is_refused() -> None:
    source = (
        "from typing import TYPE_CHECKING\n"
        "if TYPE_CHECKING:\n"
        "    import fastapi\n"
        "def f():\n"
        "    import pydantic\n"
    )
    assert violations(source, MODULE) == [(3, "imports fastapi"), (5, "imports pydantic")]


@pytest.mark.small
@pytest.mark.parametrize(
    "source",
    [
        '__import__("fastapi")',
        'exec("import fastapi")',
        'eval("1")',
        'compile("import fastapi", "", "exec")',
    ],
)
def test_import_by_name_or_from_a_string_is_refused(source: str) -> None:
    assert violations(source, MODULE) == [(1, "imports a module or runs code by name at run time")]


@pytest.mark.medium
def test_main_reports_each_refused_import_with_its_place(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    domain = tmp_path / "domain"
    (domain / "inner").mkdir(parents=True)
    (domain / "__init__.py").write_text('"""Domain."""\n', encoding="utf-8")
    (domain / "text.py").write_text("import unicodedata\n", encoding="utf-8")
    (domain / "inner" / "__init__.py").write_text("from ... import api\n", encoding="utf-8")
    (domain / "inner" / "rules.py").write_text("\nimport fastapi\n", encoding="utf-8")

    assert main([str(domain)]) == 1

    assert capsys.readouterr().err.splitlines() == [
        f"{domain / 'inner' / '__init__.py'}:1: imports rpg_tracker.api",
        f"{domain / 'inner' / 'rules.py'}:2: imports fastapi",
        "the domain imports no framework: only the standard library and other domain modules",
    ]


@pytest.mark.medium
def test_main_passes_a_domain_that_keeps_the_rule(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "text.py").write_text("from . import other\n", encoding="utf-8")

    assert main([str(tmp_path)]) == 0
    assert capsys.readouterr().err == ""


@pytest.mark.medium
def test_main_refuses_a_directory_without_python_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A mistyped path must not pass as a domain with nothing wrong in it.
    assert main([str(tmp_path / "missing")]) == 2
    assert "no Python files" in capsys.readouterr().err


@pytest.mark.medium
def test_main_reports_a_file_that_does_not_parse(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "broken.py").write_text("import\n", encoding="utf-8")

    assert main([str(tmp_path)]) == 2
    assert f"{tmp_path / 'broken.py'}:1: " in capsys.readouterr().err


@pytest.mark.medium
def test_main_reports_a_file_that_is_not_utf8(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "latin1.py").write_bytes(b"# caf\xe9\n")

    assert main([str(tmp_path)]) == 2
    assert f"{tmp_path / 'latin1.py'}: 'utf-8' codec can't decode" in capsys.readouterr().err
