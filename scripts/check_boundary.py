# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Hold the server's boundary rule: the domain package imports no framework.

A module under ``whatshisname.domain`` may import the standard library and
other domain modules, and nothing else: not FastAPI, Pydantic or Starlette,
not a database library, not another part of the application. The rule is an
allow list, so a dependency added later is refused without a change here.
Of the standard library, refused by name are its storage modules (sqlite3,
dbm, shelve) and the modules that import or run code by name (importlib,
runpy, builtins, pkgutil, zipimport, code, codeop, timeit); a bare call of
the builtins __import__, exec, eval and compile is refused too, so those
four names are reserved in the domain: a function of its own called
compile() fails the check. The whole importlib package is refused on
purpose, importlib.metadata and importlib.resources included: domain rules
need neither. That list of routes to a module named in a string is best
effort and incomplete: a module not on it, or reaching the builtins some
other way, as through globals()["__builtins__"], passes. Issue #92 tracks
the gap.

Usage: ``python -m scripts.check_boundary src/whatshisname/domain``
"""

import argparse
import ast
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

DOMAIN = "whatshisname.domain"

# Standard library modules that store data, and the private modules under
# them: a database import all the same.
STORAGE = frozenset({"_dbm", "_gdbm", "_sqlite3", "dbm", "shelve", "sqlite3"})

# Standard library modules whose purpose is to import a module named by a
# string or to reach the builtins below by another route.
# Incomplete by nature (#92).
BY_NAME = frozenset(
    {"builtins", "code", "codeop", "importlib", "pkgutil", "runpy", "timeit", "zipimport"}
)

# The builtins that import a module named by a string or run a string as code.
# Only a bare call is refused: re.compile() is another function. A bare call
# of the domain's own function of that name is refused too: the names are
# reserved.
BUILTINS_BY_NAME = frozenset({"__import__", "compile", "eval", "exec"})

_RULE = "the domain imports no framework: only the standard library and other domain modules"


def violations(source: str, module: str, *, is_package: bool = False) -> list[tuple[int, str]]:
    """Find the imports in one domain module that break the rule.

    Args:
        source: The text of the module.
        module: Its dotted name, to resolve relative imports.
        is_package: Whether it is a package's ``__init__``, whose relative
            imports start from the package itself.

    Returns:
        The line and a description of each import that breaks the rule, in
        the order they appear.

    Raises:
        SyntaxError: If the text is not Python.
    """
    package = module if is_package else module.rpartition(".")[0]
    found = [
        (node.lineno, problem)
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Import | ast.ImportFrom | ast.Call)
        and (problem := _problem(node, package)) is not None
    ]
    return sorted(found)


def main(argv: Sequence[str] | None = None) -> int:
    """Check every module under the directory named on the command line.

    Args:
        argv: The arguments; the process's own when omitted.

    Returns:
        0 when the rule holds, 1 when an import breaks it, 2 when the
        directory holds no Python file or a file cannot be read or parsed.
    """
    parser = argparse.ArgumentParser(description="Hold the domain's boundary rule.")
    parser.add_argument("root", type=Path, help=f"the directory of the package {DOMAIN}")
    root: Path = parser.parse_args(argv).root

    paths = sorted(root.rglob("*.py"))
    if not paths:
        sys.stderr.write(f"{root}: no Python files to check\n")
        return 2
    broken = False
    for path, module, is_package in _modules(root, paths):
        try:
            found = violations(path.read_text(encoding="utf-8"), module, is_package=is_package)
        except SyntaxError as error:
            sys.stderr.write(f"{path}:{error.lineno}: {error.msg}\n")
            return 2
        # UnicodeDecodeError, a ValueError, for a file that is not UTF-8 text.
        except (OSError, ValueError) as error:
            sys.stderr.write(f"{path}: {error}\n")
            return 2
        for line, problem in found:
            sys.stderr.write(f"{path}:{line}: {problem}\n")
        broken = broken or bool(found)
    if broken:
        sys.stderr.write(f"{_RULE}\n")
    return 1 if broken else 0


def _modules(root: Path, paths: Sequence[Path]) -> Iterator[tuple[Path, str, bool]]:
    """Give each file under the domain directory its dotted name."""
    for path in paths:
        parts = path.relative_to(root).with_suffix("").parts
        is_package = parts[-1] == "__init__"
        if is_package:
            parts = parts[:-1]
        yield path, ".".join((DOMAIN, *parts)), is_package


def _problem(node: ast.Import | ast.ImportFrom | ast.Call, package: str) -> str | None:
    """Describe how one syntax node breaks the rule, or return None."""
    if isinstance(node, ast.Import):
        refused = [alias.name for alias in node.names if not _allowed(alias.name)]
    elif isinstance(node, ast.ImportFrom):
        base = _resolve(node, package)
        if base is None:
            return "imports beyond the top package"
        refused = [] if _allowed(base) else _refused_from(base, node.names)
    elif _called_name(node.func) in BUILTINS_BY_NAME:
        return "imports a module or runs code by name at run time"
    else:
        return None
    return f"imports {', '.join(refused)}" if refused else None


def _refused_from(base: str, names: Sequence[ast.alias]) -> list[str]:
    """Name what "from base import names" refuses, base itself being refused.

    From a package above the domain (whatshisname), each name is a module of
    its own: "from whatshisname import domain" keeps the rule, and "from
    whatshisname import api" breaks it as an import of whatshisname.api.
    """
    if not DOMAIN.startswith(f"{base}."):
        return [base]
    return [f"{base}.{alias.name}" for alias in names if not _allowed(f"{base}.{alias.name}")]


def _resolve(node: ast.ImportFrom, package: str) -> str | None:
    """Give the absolute name a from-import starts from, or None above the top."""
    if node.level == 0:
        return node.module
    parts = package.split(".")
    if node.level > len(parts):
        return None
    base = ".".join(parts[: len(parts) - node.level + 1])
    return f"{base}.{node.module}" if node.module else base


def _allowed(name: str) -> bool:
    """Whether the rule allows importing the module of this dotted name."""
    if name == DOMAIN or name.startswith(f"{DOMAIN}."):
        return True
    top = name.partition(".")[0]
    return top in sys.stdlib_module_names and top not in STORAGE | BY_NAME


def _called_name(func: ast.expr) -> str | None:
    """The name of a bare call, f(); None for module.f() and other calls."""
    return func.id if isinstance(func, ast.Name) else None


if __name__ == "__main__":
    sys.exit(main())
