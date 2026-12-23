# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The notebook's database: how the server makes, opens, reads and writes it.

May import SQLAlchemy, Alembic, the standard library and
``whatshisname.domain``, never ``whatshisname.api``, which imports this package.
"""
