# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What the database holds of a campaign's members, whoever writes them."""

from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid7

import pytest
from sqlalchemy.exc import IntegrityError

from tests.support.database import rows
from whatshisname.storage.campaigns import make_first_campaign
from whatshisname.storage.changes import record_change
from whatshisname.storage.tables import CAMPAIGN, MEMBER
from whatshisname.storage.users import find_or_add_user

if TYPE_CHECKING:
    from whatshisname.storage.engines import Database

pytestmark = pytest.mark.medium


def add_two_members(database: Database, user_id: UUID | None) -> None:
    """Add two members to the one campaign, both linked to this user, or to none."""
    [campaign] = rows(database, CAMPAIGN)
    with record_change(database, user_id=None, campaign_id=campaign["id"]) as write:
        for name in ("Anna", "Bram"):
            member = {"id": uuid7(), "campaign_id": campaign["id"], "name": name}
            write.add(MEMBER, {**member, "user_id": user_id, "archived": 0})


def test_a_user_has_at_most_one_member_in_a_campaign(database: Database) -> None:
    make_first_campaign(database, "The Salt Road")
    anna = find_or_add_user(database, issuer="https://login.example.org", subject="a")

    with pytest.raises(IntegrityError, match=r"member\.campaign_id, member\.user_id"):
        add_two_members(database, anna)

    assert rows(database, MEMBER) == []


def test_any_number_of_members_have_no_user(database: Database) -> None:
    make_first_campaign(database, "The Salt Road")

    add_two_members(database, None)

    assert len(rows(database, MEMBER)) == 2
