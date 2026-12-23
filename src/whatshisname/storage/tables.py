# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Every table of the notebook's database, declared once, on ``METADATA``.

There is none yet. How to add one, and what is checked of it, is in
``docs/design/storage.md``, Adding a table.
"""

from typing import Final

from sqlalchemy import MetaData

METADATA: Final = MetaData(
    # Each name holds every column, since a key within a campaign starts with
    # the campaign's: the first column alone would give two keys one name.
    naming_convention={
        "pk": "pk_%(table_name)s",
        "fk": "fk_%(table_name)s_%(column_0_N_name)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    }
)
"""What the tables are declared on. It names every constraint and index.

A CHECK needs a word of its own for its name.
"""
