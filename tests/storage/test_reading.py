# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of reading one state of the notebook, with its position."""

from typing import TYPE_CHECKING

import pytest
from sqlalchemy import func, select

from tests.support.database import read_generation, rows
from whatshisname.storage.campaigns import make_first_campaign
from whatshisname.storage.reading import read_notebook
from whatshisname.storage.tables import CAMPAIGN, CHANGE
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from pathlib import Path

    from whatshisname.storage.engines import Database

pytestmark = pytest.mark.medium


def test_a_position_has_the_generation_and_0_before_any_change(
    database: Database, tmp_path: Path
) -> None:
    with read_notebook(database) as reading:
        assert reading.position.number == 0
        assert reading.position.generation == read_generation(tmp_path / "notebook.db")


def test_a_position_has_the_number_of_the_latest_change_in_any_history(
    database: Database,
) -> None:
    make_first_campaign(database, "The Salt Road")
    # In the notebook's own history, and so of no campaign.
    find_or_add_user(database, issuer="https://login.example.org", subject="anna")
    with read_notebook(database) as reading:
        assert reading.position.number == max(change["number"] for change in rows(database, CHANGE))


def test_a_change_made_while_reading_is_in_neither_the_data_nor_the_position(
    database: Database,
) -> None:
    with read_notebook(database) as reading:
        make_first_campaign(database, "The Salt Road")
        campaigns = reading.connection.scalar(select(func.count()).select_from(CAMPAIGN))
        assert (reading.position.number, campaigns) == (0, 0)
    with read_notebook(database) as reading:
        assert reading.position.number == 1
