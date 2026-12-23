# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the script that tells which changes affect the image."""

from io import StringIO
from pathlib import Path

import pytest

from scripts.image_inputs import changes_image, changes_recipe, context_paths, main

ROOT = Path(__file__).parents[2]
DOCKERIGNORE = (ROOT / ".dockerignore").read_text(encoding="utf-8")

pytestmark = pytest.mark.small


def test_the_build_context_is_read_from_dockerignore() -> None:
    assert context_paths(DOCKERIGNORE) == (
        ".python-version",
        "pyproject.toml",
        "uv.lock",
        "README.md",
        "LICENSE",
        "src",
        "client",
    )


def test_an_allow_line_is_read_as_docker_reads_it() -> None:
    # Docker treats a leading / or ./ and a trailing / as the same path.
    assert context_paths("*\n!/src/\n!./client//\n") == ("src", "client")


def test_an_allow_line_with_a_wildcard_is_refused() -> None:
    with pytest.raises(ValueError, match=r"!src/\*\.py"):
        context_paths("*\n!src/*.py\n")


@pytest.mark.parametrize(
    "changed",
    [
        ["src/whatshisname/api/app.py"],
        ["client/src/routes/+page.svelte"],
        ["uv.lock"],
        ["Dockerfile"],
    ],
    ids=["server", "client", "lockfile", "dockerfile"],
)
def test_a_change_inside_the_image_affects_it(changed: list[str]) -> None:
    assert changes_image(changed, DOCKERIGNORE)


@pytest.mark.parametrize(
    "changed",
    [
        ["docs/design/architecture.md", "tests/api/test_app.py", ".github/workflows/ci.yml"],
        ["srcfoo.py"],
    ],
    ids=["docs-tests-ci", "name-only-starts-alike"],
)
def test_a_change_outside_the_image_does_not_affect_it(changed: list[str]) -> None:
    assert not changes_image(changed, DOCKERIGNORE)


@pytest.mark.parametrize(
    ("changed", "expected"),
    [
        (["compose.yaml"], True),
        (["client/.node-version"], True),
        (["src/whatshisname/api/app.py"], False),
    ],
    ids=["compose", "node-version", "source"],
)
def test_a_pull_request_builds_only_when_the_recipe_changes(
    changed: list[str], *, expected: bool
) -> None:
    assert changes_recipe(changed) is expected


def test_the_command_prints_whether_to_build(capsys: pytest.CaptureFixture[str]) -> None:
    status = main(["main"], stdin=StringIO("src/x.py\n"), root=ROOT)
    assert status == 0
    assert capsys.readouterr().out == "true\n"


@pytest.mark.parametrize(
    ("changed", "printed"),
    [("compose.yaml\n", "true\n"), ("src/x.py\n", "false\n")],
    ids=["recipe", "source-only"],
)
def test_the_command_decides_a_pull_request_by_the_recipe(
    changed: str, printed: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["pr"], stdin=StringIO(changed), root=ROOT) == 0
    assert capsys.readouterr().out == printed


def test_the_command_refuses_an_unknown_mode() -> None:
    assert main(["other"], stdin=StringIO(""), root=ROOT) == 2
