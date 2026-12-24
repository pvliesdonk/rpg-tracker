# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Hold the declared tables to the rules, and the database to the declared tables.

Every check is also shown to fail, on tables of its own, in the shapes the
storage design uses.
"""

from __future__ import annotations

from contextlib import closing
from typing import TYPE_CHECKING, Any

import pytest
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    LargeBinary,
    MetaData,
    Table,
    Text,
    UniqueConstraint,
    create_engine,
    text,
)
from sqlalchemy.exc import InvalidRequestError

from tests.storage.table_checks import broken_rules, differences
from whatshisname.storage.engines import open_database
from whatshisname.storage.revisions import make_database
from whatshisname.storage.tables import METADATA

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from sqlalchemy.schema import SchemaItem

EXAMPLE = MetaData(naming_convention=METADATA.naming_convention)
Table(
    "shelf",
    EXAMPLE,
    Column("id", LargeBinary, CheckConstraint("length(id) = 16", name="id"), primary_key=True),
    Column("campaign_id", LargeBinary, nullable=False),
    Column("archived", Integer, nullable=False, server_default=text("0")),
    CheckConstraint("archived IN (0, 1)", name="archived"),
    UniqueConstraint("campaign_id", "id"),
    sqlite_strict=True,
)
Table(
    "book",
    EXAMPLE,
    Column("number", Integer, primary_key=True),
    Column("campaign_id", LargeBinary, nullable=False),
    Column("shelf_id", LargeBinary),
    Column("title", Text, nullable=False),
    ForeignKeyConstraint(["campaign_id", "shelf_id"], ["shelf.campaign_id", "shelf.id"]),
    Index(None, "campaign_id", "title", unique=True, sqlite_where=text("shelf_id IS NULL")),
    sqlite_strict=True,
)

SHELF = """
CREATE TABLE shelf (
    id BLOB NOT NULL,
    campaign_id BLOB NOT NULL,
    archived INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT pk_shelf PRIMARY KEY (id),
    CONSTRAINT ck_shelf_id CHECK (length(id) = 16),
    CONSTRAINT ck_shelf_archived CHECK (archived IN (0, 1)),
    CONSTRAINT uq_shelf_campaign_id_id UNIQUE (campaign_id, id)
) STRICT
"""
BOOK = """
CREATE TABLE book (
    number INTEGER NOT NULL,
    campaign_id BLOB NOT NULL,
    shelf_id BLOB,
    title TEXT NOT NULL,
    CONSTRAINT pk_book PRIMARY KEY (number),
    CONSTRAINT fk_book_campaign_id_shelf_id
        FOREIGN KEY (campaign_id, shelf_id) REFERENCES shelf (campaign_id, id)
) STRICT
"""
INDEX = """
CREATE UNIQUE INDEX ix_book_campaign_id_title ON book (campaign_id, title)
    WHERE shelf_id IS NULL
"""


def compare(*statements: str) -> list[str]:
    """Make a database in memory with these statements and compare it with the example."""
    engine = create_engine("sqlite://")
    try:
        with engine.connect() as connection:
            for statement in statements:
                connection.exec_driver_sql(statement)
            return differences(connection, EXAMPLE)
    finally:
        engine.dispose()


@pytest.mark.small
def test_every_declared_table_keeps_the_rules() -> None:
    assert broken_rules(METADATA) == []


@pytest.mark.medium
def test_the_revisions_make_the_declared_tables(tmp_path: Path) -> None:
    make_database(tmp_path / "notebook.db")
    with (
        closing(open_database(tmp_path / "notebook.db")) as database,
        database.reader.connect() as connection,
    ):
        assert differences(connection, METADATA) == []


@pytest.mark.small
def test_a_table_that_is_not_strict_is_found() -> None:
    metadata = MetaData(naming_convention=METADATA.naming_convention)
    Table("shelf", metadata, Column("id", Integer, primary_key=True))

    assert "shelf is not STRICT" in broken_rules(metadata)


@pytest.mark.small
def test_a_check_cannot_be_declared_without_a_name() -> None:
    metadata = MetaData(naming_convention=METADATA.naming_convention)

    with pytest.raises(InvalidRequestError, match="explicitly named"):
        Table("shelf", metadata, Column("id", Integer, CheckConstraint("id > 0")))


@pytest.mark.small
def test_a_check_that_comes_with_a_type_is_found() -> None:
    metadata = MetaData(naming_convention=METADATA.naming_convention)
    Table("shelf", metadata, Column("a", Boolean(create_constraint=True)), sqlite_strict=True)

    assert "shelf has a CheckConstraint without a name" in broken_rules(metadata)


def shelf_and_versions(*versions: SchemaItem) -> MetaData:
    """Declare a table and its versions table, the second as the test says."""
    metadata = MetaData(naming_convention=METADATA.naming_convention)
    Table("change", metadata, Column("number", Integer, primary_key=True), sqlite_strict=True)
    Table(
        "shelf",
        metadata,
        Column("id", LargeBinary, primary_key=True),
        Column("name", Text, nullable=False),
        sqlite_strict=True,
    )
    Table("shelf_version", metadata, *versions, sqlite_strict=True)
    return metadata


VERSION_COLUMNS: dict[str, Callable[[], SchemaItem]] = {
    "id": lambda: Column("id", LargeBinary, primary_key=True),
    "name": lambda: Column("name", Text, nullable=False),
    "change_number": lambda: Column(
        "change_number", Integer, ForeignKey("change.number"), primary_key=True, index=True
    ),
    "removed": lambda: Column("removed", Integer, nullable=False),
}


@pytest.mark.small
def test_a_table_and_versions_that_match_keep_the_rules() -> None:
    assert broken_rules(shelf_and_versions(*(make() for make in VERSION_COLUMNS.values()))) == []


@pytest.mark.small
@pytest.mark.parametrize(
    ("column", "instead", "found"),
    [
        pytest.param("name", None, "has the columns", id="a column missing"),
        pytest.param(
            "name", Column("name", LargeBinary, nullable=False), "has the columns", id="its type"
        ),
        pytest.param("name", Column("name", Text), "has the columns", id="takes null"),
        pytest.param("removed", None, "without removed", id="does not say what was removed"),
        pytest.param(
            "id", Column("id", LargeBinary, nullable=False), "primary key", id="its primary key"
        ),
        pytest.param(
            "change_number",
            Column("change_number", Integer, primary_key=True, index=True),
            "something else than its change",
            id="no key to its change",
        ),
        pytest.param(
            "id",
            Column("id", LargeBinary, ForeignKey("shelf.id"), primary_key=True),
            "something else than its change",
            id="a key to what may be gone",
        ),
        pytest.param(
            "change_number",
            Column("change_number", Integer, ForeignKey("change.number"), primary_key=True),
            "without an index",
            id="no index",
        ),
    ],
)
def test_versions_that_depart_are_found(
    column: str, instead: Column[Any] | None, found: str
) -> None:
    columns = {name: make() for name, make in VERSION_COLUMNS.items()}
    if instead is None:
        del columns[column]
    else:
        columns[column] = instead

    (problem,) = broken_rules(shelf_and_versions(*columns.values()))

    assert problem.startswith("shelf ")
    assert found in problem


@pytest.mark.small
def test_a_table_without_versions_is_found() -> None:
    metadata = MetaData(naming_convention=METADATA.naming_convention)
    Table("shelf", metadata, Column("id", Integer, primary_key=True), sqlite_strict=True)

    assert broken_rules(metadata) == ["shelf has no versions table"]


def campaign_and_shelf(
    shelf: list[SchemaItem], version_key: SchemaItem, *, may_leave_out: bool = False
) -> MetaData:
    """Declare a table in a campaign, with the parts of it that the test says."""
    metadata = MetaData(naming_convention=METADATA.naming_convention)
    for name in ("user", "user_version", "change", "campaign", "campaign_version"):
        METADATA.tables[name].to_metadata(metadata)
    Table(
        "shelf",
        metadata,
        Column("id", LargeBinary, primary_key=True),
        Column("campaign_id", LargeBinary, nullable=may_leave_out),
        *shelf,
        sqlite_strict=True,
    )
    Table(
        "shelf_version",
        metadata,
        Column("id", LargeBinary, primary_key=True),
        Column("campaign_id", LargeBinary, nullable=may_leave_out),
        Column("change_number", Integer, primary_key=True, index=True),
        Column("removed", Integer, nullable=False),
        version_key,
        sqlite_strict=True,
    )
    return metadata


def in_a_campaign() -> list[SchemaItem]:
    """What every table in a campaign declares."""
    return [
        ForeignKeyConstraint(["campaign_id"], ["campaign.id"]),
        UniqueConstraint("campaign_id", "id"),
    ]


def to_its_change() -> SchemaItem:
    """The key every versions table in a campaign declares."""
    return ForeignKeyConstraint(
        ["change_number", "campaign_id"], ["change.number", "change.campaign_id"]
    )


@pytest.mark.small
def test_a_table_that_stays_in_its_campaign_keeps_the_rules() -> None:
    assert broken_rules(campaign_and_shelf(in_a_campaign(), to_its_change())) == []


@pytest.mark.small
def test_a_table_that_may_leave_out_its_campaign_is_found() -> None:
    metadata = campaign_and_shelf(in_a_campaign(), to_its_change(), may_leave_out=True)

    assert broken_rules(metadata) == [
        "shelf may leave out its campaign_id",
        "shelf_version may leave out its campaign_id",
    ]


@pytest.mark.small
@pytest.mark.parametrize(
    ("shelf", "version_key", "found"),
    [
        pytest.param(
            in_a_campaign()[1:],
            to_its_change(),
            "shelf has no key to its campaign",
            id="no campaign",
        ),
        pytest.param(
            in_a_campaign()[:1],
            to_its_change(),
            "shelf has no UNIQUE (campaign_id, id) for a key to point at",
            id="nothing to point at",
        ),
        pytest.param(
            [*in_a_campaign(), ForeignKeyConstraint(["id"], ["shelf.id"])],
            to_its_change(),
            "shelf has a key to shelf that leaves the campaign out",
            id="a key into any campaign",
        ),
        pytest.param(
            in_a_campaign(),
            ForeignKeyConstraint(["change_number"], ["change.number"]),
            "shelf_version has a key to change that leaves the campaign out",
            id="a version of any campaign's change",
        ),
    ],
)
def test_a_table_that_leaves_its_campaign_is_found(
    shelf: list[SchemaItem], version_key: SchemaItem, found: str
) -> None:
    assert broken_rules(campaign_and_shelf(shelf, version_key)) == [found]


@pytest.mark.small
def test_a_database_with_the_declared_tables_is_no_different() -> None:
    assert compare(SHELF, BOOK, INDEX) == []


@pytest.mark.small
def test_spaces_in_a_condition_are_no_difference() -> None:
    index = INDEX.replace("shelf_id IS NULL", "shelf_id  IS\n    NULL")

    assert compare(SHELF, BOOK, index) == []


@pytest.mark.small
@pytest.mark.parametrize(
    ("written", "instead", "found"),
    [
        pytest.param(") STRICT", ")", "options", id="not STRICT"),
        pytest.param("title TEXT", "title BLOB", "modify_type", id="another type"),
        pytest.param("title TEXT NOT NULL", "title TEXT", "modify_nullable", id="takes null"),
        pytest.param("DEFAULT 0", "DEFAULT 1", "modify_default", id="another default"),
        pytest.param("title TEXT", "colour TEXT, title TEXT", "remove_column", id="another column"),
        pytest.param(
            "shelf_id BLOB,\n    title TEXT NOT NULL,",
            "title TEXT NOT NULL,\n    shelf_id BLOB,",
            "columns in order",
            id="another order of columns",
        ),
        pytest.param("title TEXT", "title TEXT COLLATE NOCASE", "words", id="another collation"),
        pytest.param("(length(id) = 16)", "(length(id) = 15)", "checks", id="another CHECK"),
        pytest.param("CONSTRAINT ck_shelf_id CHECK", "CHECK", "checks", id="a CHECK unnamed"),
        pytest.param(
            "PRIMARY KEY (id)", "PRIMARY KEY (campaign_id)", "primary key", id="another primary key"
        ),
        pytest.param(
            "UNIQUE (campaign_id, id)",
            "UNIQUE (id, campaign_id)",
            "uniques",
            id="another UNIQUE",
        ),
        pytest.param(
            "REFERENCES shelf (campaign_id, id)",
            "REFERENCES shelf (campaign_id, id) ON DELETE CASCADE",
            "add_fk",
            id="another foreign key",
        ),
        pytest.param(
            "CONSTRAINT fk_book_campaign_id_shelf_id",
            "",
            "foreign keys",
            id="a foreign key unnamed",
        ),
        pytest.param(
            "REFERENCES shelf (campaign_id, id)",
            "REFERENCES shelf (campaign_id, id) DEFERRABLE INITIALLY DEFERRED",
            "add_fk",
            id="a deferred foreign key",
        ),
        pytest.param("CREATE UNIQUE INDEX", "CREATE INDEX", "add_index", id="another index"),
        pytest.param(
            "shelf_id IS NULL", "shelf_id IS NOT NULL", "index conditions", id="another condition"
        ),
    ],
)
def test_a_table_that_departs_is_found(written: str, instead: str, found: str) -> None:
    statements = [statement.replace(written, instead) for statement in (SHELF, BOOK, INDEX)]

    assert statements != [SHELF, BOOK, INDEX]
    assert found in "\n".join(compare(*statements))


@pytest.mark.small
def test_a_number_that_autoincrements_is_found() -> None:
    book = BOOK.replace("    CONSTRAINT pk_book PRIMARY KEY (number),\n", "").replace(
        "number INTEGER NOT NULL",
        "number INTEGER NOT NULL CONSTRAINT pk_book PRIMARY KEY AUTOINCREMENT",
    )

    assert "AUTOINCREMENT" in "\n".join(compare(SHELF, book, INDEX))


@pytest.mark.small
def test_a_table_missing_from_the_database_is_found() -> None:
    assert "add_table" in "\n".join(compare(SHELF))


@pytest.mark.small
def test_a_table_nobody_declared_is_found() -> None:
    extra = "CREATE TABLE extra (id INTEGER PRIMARY KEY) STRICT"

    assert "remove_table" in "\n".join(compare(SHELF, BOOK, INDEX, extra))
