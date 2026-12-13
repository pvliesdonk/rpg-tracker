# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the labels file and the script that prints the commands applying it."""

import json
import re
import shlex
from pathlib import Path

import pytest

from scripts.labels import DEFAULT_PATH, Label, commands, main, parse

ROOT = Path(__file__).resolve().parents[2]

BUG = """
[[label]]
name = "bug"
color = "d73a4a"
description = "Something isn't working"
"""


def table(name: str = "bug", color: str = "d73a4a", description: str = "Broken") -> str:
    return f'[[label]]\nname = "{name}"\ncolor = "{color}"\ndescription = "{description}"\n'


@pytest.mark.small
def test_parse_reads_labels_in_file_order() -> None:
    text = BUG + table("good first issue", "7057ff", "Good for newcomers")

    assert parse(text) == [
        Label("bug", "d73a4a", "Something isn't working"),
        Label("good first issue", "7057ff", "Good for newcomers"),
    ]


@pytest.mark.small
@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("[[label]\n", "not TOML"),
        ('title = "labels"\n', "no [[label]] tables"),
        ("label = [1]\n", "label 1: not a table"),
        ('[[label]]\nname = "bug"\ncolor = "d73a4a"\n', "description must be a non-empty text"),
        (table(name="  "), "name must be a non-empty text"),
        (table(color="D73A4A"), "is not six lower-case hex digits"),
        (table(color="#d73a4a"), "is not six lower-case hex digits"),
        (table(description="x" * 101), "longer than 100 characters"),
        (table() + table(name="Bug"), "'Bug' is listed twice"),
    ],
)
def test_parse_refuses_a_malformed_file(text: str, reason: str) -> None:
    with pytest.raises(ValueError, match=re.escape(reason)):
        parse(text)


@pytest.mark.small
def test_commands_quote_each_field_for_the_shell() -> None:
    [command] = commands([Label("good first issue", "7057ff", "Isn't hard; try it")])

    assert shlex.split(command) == [
        "gh",
        "label",
        "create",
        "good first issue",
        "--color",
        "7057ff",
        "--description",
        "Isn't hard; try it",
        "--force",
    ]


@pytest.mark.medium
def test_main_prints_one_command_per_label(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "labels.toml"
    path.write_text(BUG, encoding="utf-8")

    assert main([str(path)]) == 0
    assert capsys.readouterr().out == (
        "gh label create bug --color d73a4a --description 'Something isn'\"'\"'t working' --force\n"
    )


@pytest.mark.medium
@pytest.mark.parametrize(
    ("content", "message"),
    [
        (None, "No such file or directory"),
        (b"\xff\xfe", "codec can't decode"),
        (b"[[label]\n", "not TOML"),
    ],
)
def test_main_reports_a_file_it_cannot_read(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], content: bytes | None, message: str
) -> None:
    path = tmp_path / "labels.toml"
    if content is not None:
        path.write_bytes(content)

    assert main([str(path)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith(f"{path}: ")
    assert message in captured.err


@pytest.mark.medium
def test_the_repository_labels_file_is_valid() -> None:
    assert parse((ROOT / DEFAULT_PATH).read_text(encoding="utf-8"))


@pytest.mark.medium
def test_every_issue_form_applies_only_listed_labels() -> None:
    # GitHub files an issue without a form's label when the label does not
    # exist, and says nothing. Each form writes its labels as one flow list,
    # which is also JSON; config.yml is the chooser's settings, not a form.
    listed = {label.name for label in parse((ROOT / DEFAULT_PATH).read_text(encoding="utf-8"))}
    forms = sorted(
        set((ROOT / ".github/ISSUE_TEMPLATE").glob("*.yml"))
        - {ROOT / ".github/ISSUE_TEMPLATE/config.yml"}
    )
    applied = {}
    for form in forms:
        found = re.search(
            r"^labels:\s*(\[.*\])\s*$", form.read_text(encoding="utf-8"), re.MULTILINE
        )
        applied[form.name] = set(json.loads(found.group(1))) if found else set()

    assert forms, "no issue forms found"
    assert {name for name, labels in applied.items() if not labels} == set()
    assert {name: labels - listed for name, labels in applied.items() if labels - listed} == {}


@pytest.mark.small
def test_main_reports_an_os_error_that_has_no_strerror(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # An OSError raised with only a message, as some file systems and wrappers
    # do, has strerror None; the message is what the reader needs.
    def fail(*_args: object, **_kwargs: object) -> str:
        message = "the disk went away"
        raise OSError(message)

    monkeypatch.setattr(Path, "read_text", fail)

    assert main(["labels.toml"]) == 2
    assert capsys.readouterr().err == "labels.toml: the disk went away\n"
