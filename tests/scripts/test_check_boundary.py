# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that holds the server's boundary rule."""

from typing import TYPE_CHECKING

import pytest

from scripts.check_boundary import BUILTINS_BY_NAME, BY_NAME, STORAGE, main, violations

if TYPE_CHECKING:
    from pathlib import Path

MODULE = "whatshisname.domain.rules"

# The standard library modules the rule refuses, written out so that a name
# dropped from the script's sets fails a case below.
REFUSED_STANDARD_MODULES = [
    # Storage, and the private modules under it.
    "sqlite3",
    "_sqlite3",
    "dbm",
    "_dbm",
    "_gdbm",
    "shelve",
    # Modules that import or run code by name.
    "builtins",
    "code",
    "codeop",
    "importlib",
    "pkgutil",
    "runpy",
    "timeit",
    "zipimport",
]

REFUSED_BUILTINS = ["__import__", "compile", "eval", "exec"]


@pytest.mark.small
@pytest.mark.parametrize(
    "source",
    [
        "import unicodedata",
        "import os.path",
        "from collections.abc import Sequence",
        "from __future__ import annotations",
        "import whatshisname.domain.text",
        "from whatshisname.domain import text",
        "from whatshisname import domain",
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
        ("from dbm import open", "dbm"),
        ("from importlib import import_module", "importlib"),
        # The whole package, on purpose.
        ("import importlib.metadata", "importlib.metadata"),
        # Another part of the application, such as the web layer.
        ("from whatshisname.api import schemas", "whatshisname.api"),
        ("from whatshisname import api", "whatshisname.api"),
        ("from ..api.schemas import Version", "whatshisname.api.schemas"),
        ("from .. import api", "whatshisname.api"),
    ],
)
def test_framework_and_other_imports_are_refused(source: str, refused: str) -> None:
    assert violations(source, MODULE) == [(1, f"imports {refused}")]


@pytest.mark.small
@pytest.mark.parametrize("name", REFUSED_STANDARD_MODULES)
def test_standard_storage_and_by_name_modules_are_refused(name: str) -> None:
    assert violations(f"import {name}", MODULE) == [(1, f"imports {name}")]


@pytest.mark.small
def test_every_refused_name_in_the_script_has_a_case() -> None:
    # A name added to the script without a case above fails here.
    assert sorted(STORAGE | BY_NAME) == sorted(REFUSED_STANDARD_MODULES)
    assert sorted(BUILTINS_BY_NAME) == sorted(REFUSED_BUILTINS)


@pytest.mark.small
def test_relative_import_of_a_package_starts_from_the_package_itself() -> None:
    # In whatshisname/domain/__init__.py, "." is the domain package and ".." is whatshisname.
    assert violations("from . import text", "whatshisname.domain", is_package=True) == []
    assert violations("from .. import api", "whatshisname.domain", is_package=True) == [
        (1, "imports whatshisname.api")
    ]


@pytest.mark.small
# whatshisname.domain.rules sits two packages deep: three dots is one step above the top.
@pytest.mark.parametrize("source", ["from ... import x", "from .... import x"])
def test_relative_import_above_the_top_package_is_refused(source: str) -> None:
    assert violations(source, MODULE) == [(1, "imports beyond the top package")]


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
@pytest.mark.parametrize("name", REFUSED_BUILTINS)
def test_bare_call_of_a_builtin_by_name_is_refused(name: str) -> None:
    assert violations(f'{name}("import fastapi")', MODULE) == [
        (1, "imports a module or runs code by name at run time")
    ]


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
        f"{domain / 'inner' / '__init__.py'}:1: imports whatshisname.api",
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


@pytest.mark.medium
def test_main_reports_a_file_that_cannot_be_read(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A directory named like a module: reading it fails with an OSError.
    (tmp_path / "x.py").mkdir()

    assert main([str(tmp_path)]) == 2
    assert capsys.readouterr().err.startswith(f"{tmp_path / 'x.py'}: ")


@pytest.mark.small
def test_a_domain_function_named_like_a_refused_builtin_is_refused() -> None:
    # The four names are reserved in the domain: a bare call is refused even
    # when the module defines the function itself.
    source = "def compile():\n    pass\ncompile()\n"
    assert violations(source, MODULE) == [(3, "imports a module or runs code by name at run time")]
