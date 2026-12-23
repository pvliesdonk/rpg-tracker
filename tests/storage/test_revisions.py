# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""How revisions make and change a database, with revisions made for the test.

They run in the notebook's own Alembic environment, on a real file.
"""

from __future__ import annotations

import re
import shutil
import sqlite3
import subprocess
import sys
import zipfile
from contextlib import closing
from pathlib import Path
from textwrap import dedent, indent

import pytest

from whatshisname.storage.revisions import (
    OrphanedRowsError,
    UnwrittenLogError,
    apply_revisions,
    make_database,
)

pytestmark = pytest.mark.medium

TWO_TABLES = """
    op.execute("CREATE TABLE shelf (id INTEGER PRIMARY KEY, name TEXT NOT NULL) STRICT")
    op.execute(
        "CREATE TABLE book (id INTEGER PRIMARY KEY, shelf_id INTEGER NOT NULL,"
        " CONSTRAINT fk_book_shelf FOREIGN KEY (shelf_id) REFERENCES shelf (id)) STRICT"
    )
    op.execute("INSERT INTO shelf VALUES (1, 'top')")
    op.execute("INSERT INTO book VALUES (1, 1)")
"""

REBUILD_SHELF = """
    op.add_column("shelf", sa.Column("place", sa.INTEGER))
    op.execute("UPDATE shelf SET place = id")
    with op.batch_alter_table("shelf", recreate="always") as batch:
        batch.alter_column("place", nullable=False)
"""


HELD: list[sqlite3.Connection] = []
"""Connections a revision opened and the test closes."""


class Revisions:
    """A folder of revisions the test writes, each following the one before it."""

    def __init__(self, folder: Path) -> None:
        """Start with an empty folder."""
        self.folder = folder
        self._count = 0

    def add(self, upgrade: str) -> None:
        """Add a revision numbered one higher, whose upgrade runs these statements."""
        before = str(self._count) if self._count else None
        self._count += 1
        (self.folder / f"r{self._count}.py").write_text(
            "import sqlalchemy as sa\nfrom alembic import op\n"
            f"revision = '{self._count}'\ndown_revision = {before!r}\n"
            f"def upgrade():\n{indent(dedent(upgrade), '    ')}\n"
        )


@pytest.fixture
def revisions(tmp_path: Path) -> Revisions:
    """Revisions of which the first makes a shelf with one book on it."""
    folder = tmp_path / "revisions"
    folder.mkdir()
    made = Revisions(folder)
    made.add(TWO_TABLES)
    return made


@pytest.fixture
def path(tmp_path: Path) -> Path:
    return tmp_path / "notebook.db"


def contents(path: Path) -> list[str]:
    """Everything in a database: its tables, their rows and Alembic's revision."""
    with closing(sqlite3.connect(path)) as connection:
        return list(connection.iterdump())


def query(path: Path, statement: str) -> list[tuple[object, ...]]:
    with closing(sqlite3.connect(path)) as connection:
        return connection.execute(statement).fetchall()


def test_the_notebooks_own_revisions_make_a_database(path: Path) -> None:
    make_database(path)

    assert query(path, "SELECT count(*) FROM alembic_version") == [(1,)]


def test_a_new_database_is_at_the_last_revision(path: Path, revisions: Revisions) -> None:
    revisions.add("op.execute(\"INSERT INTO shelf VALUES (2, 'bottom')\")")

    make_database(path, revisions.folder)

    assert query(path, "SELECT name FROM shelf") == [("top",), ("bottom",)]
    assert query(path, "SELECT version_num FROM alembic_version") == [("2",)]


def test_a_database_that_is_there_is_not_made_again(path: Path, revisions: Revisions) -> None:
    make_database(path, revisions.folder)
    before = contents(path)
    revisions.add(REBUILD_SHELF)

    with pytest.raises(FileExistsError):
        make_database(path, revisions.folder)

    assert contents(path) == before


def test_a_database_that_cannot_be_made_leaves_no_file(path: Path, revisions: Revisions) -> None:
    revisions.add("raise RuntimeError('stop')")

    with pytest.raises(RuntimeError, match="stop"):
        make_database(path, revisions.folder)

    assert list(path.parent.iterdir()) == [revisions.folder]


def test_a_failure_leaves_no_write_ahead_log_for_the_next_database(
    path: Path, revisions: Revisions
) -> None:
    # SQLite keeps its write-ahead log while a connection is open, as it does
    # when it cannot write the log back, and would replay it over a new file.
    revisions.add("""
        import sqlite3

        held = sqlite3.connect(op.get_bind().engine.url.database)
        held.execute("SELECT * FROM shelf").fetchall()
        raise RuntimeError(held)
    """)

    with pytest.raises(RuntimeError) as failure:
        make_database(path, revisions.folder)
    left = list(path.parent.iterdir())
    failure.value.args[0].close()

    assert left == [revisions.folder]


def test_a_database_whose_log_is_not_written_back_is_not_kept(
    path: Path, revisions: Revisions
) -> None:
    # Its log would stay under the other name, with what was made. Another open
    # connection keeps SQLite from writing it back, as a full disk does.
    revisions.add("""
        import sqlite3
        from tests.storage.test_revisions import HELD

        HELD.append(sqlite3.connect(op.get_bind().engine.url.database))
        HELD[0].execute("SELECT * FROM shelf").fetchall()
    """)

    with pytest.raises(UnwrittenLogError):
        make_database(path, revisions.folder)
    left = list(path.parent.iterdir())
    HELD.pop().close()

    assert left == [revisions.folder]


@pytest.mark.parametrize(
    ("last_step", "error"),
    [
        pytest.param("raise RuntimeError('stop')", RuntimeError, id="raises at its end"),
        pytest.param('op.execute("DELETE FROM shelf")', OrphanedRowsError, id="orphans a row"),
    ],
)
def test_a_revision_that_fails_leaves_the_database_as_it_was(
    path: Path, revisions: Revisions, last_step: str, error: type[Exception]
) -> None:
    make_database(path, revisions.folder)
    before = contents(path)
    revisions.add(f"{dedent(REBUILD_SHELF)}\n{last_step}")

    with pytest.raises(error):
        apply_revisions(path, revisions.folder)

    assert contents(path) == before


def test_a_failure_keeps_the_revisions_before_it(path: Path, revisions: Revisions) -> None:
    make_database(path, revisions.folder)
    revisions.add(REBUILD_SHELF)
    revisions.add("raise RuntimeError('stop')")

    with pytest.raises(RuntimeError, match="stop"):
        apply_revisions(path, revisions.folder)

    assert query(path, "SELECT version_num FROM alembic_version") == [("2",)]


def test_a_revision_rebuilds_a_table_that_others_point_at(path: Path, revisions: Revisions) -> None:
    revisions.add(REBUILD_SHELF)

    make_database(path, revisions.folder)

    assert query(path, "SELECT id, name, place FROM shelf") == [(1, "top", 1)]
    assert query(path, "SELECT id, shelf_id FROM book") == [(1, 1)]


def test_what_a_revision_makes_is_named_as_the_declared_tables_are(
    path: Path, revisions: Revisions
) -> None:
    revisions.add("""
        op.create_table(
            "label",
            sa.Column("shelf_id", sa.Integer, sa.ForeignKey("shelf.id"), primary_key=True),
            sa.Column("text", sa.Text, sa.CheckConstraint("text <> ''", name="text_not_empty")),
            sa.UniqueConstraint("shelf_id", "text"),
            sqlite_strict=True,
        )
    """)

    make_database(path, revisions.folder)

    ((statement,),) = query(path, "SELECT sql FROM sqlite_schema WHERE name = 'label'")
    assert set(re.findall(r"CONSTRAINT (\w+)", str(statement))) == {
        "ck_label_text_not_empty",
        "pk_label",
        "fk_label_shelf_id",
        "uq_label_shelf_id_text",
    }


def test_revisions_apply_up_to_the_one_named(path: Path, revisions: Revisions) -> None:
    revisions.add(REBUILD_SHELF)

    apply_revisions(path, revisions.folder, up_to="1")

    assert query(path, "SELECT version_num FROM alembic_version") == [("1",)]


def test_the_package_as_installed_makes_the_database(path: Path, tmp_path: Path) -> None:
    # From the wheel, as the image installs it, so that a file left out of it shows.
    uv = shutil.which("uv")
    assert uv is not None
    subprocess.run(  # noqa: S603 -- a fixed command
        [uv, "build", "--wheel", "--offline", "--out-dir", tmp_path / "dist"],
        cwd=Path(__file__).parents[2],
        check=True,
    )
    (wheel,) = (tmp_path / "dist").glob("*.whl")
    installed = tmp_path / "installed"
    with zipfile.ZipFile(wheel) as archive:
        archive.extractall(installed)
    program = dedent("""
        import sys
        from pathlib import Path

        sys.path.insert(0, sys.argv[1])
        from whatshisname.storage import revisions

        assert Path(revisions.__file__).is_relative_to(sys.argv[1])
        revisions.make_database(Path(sys.argv[2]))
    """)

    subprocess.run(  # noqa: S603 -- a fixed command
        [sys.executable, "-I", "-c", program, installed, path], check=True
    )

    assert query(path, "SELECT count(*) FROM alembic_version") == [(1,)]
