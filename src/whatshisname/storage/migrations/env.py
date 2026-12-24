# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""What Alembic runs around the revisions, on the connection it is handed.

Alembic runs this file by its path; nothing imports it. The setup is the one
observed whole in ``docs/design/reference/sqlite-schema-migrations.md``, In
combination, with the revisions of one run in one database transaction, so
that a failure undoes them all.
"""

from alembic import context

from whatshisname.storage.revisions import refuse_orphans
from whatshisname.storage.tables import METADATA

context.configure(
    connection=context.config.attributes["connection"],
    # One database transaction for the run; without it, one for each revision.
    transactional_ddl=True,
    on_version_apply=refuse_orphans,
    # Names what a revision makes as the declared tables are named.
    target_metadata=METADATA,
)
with context.begin_transaction():
    context.run_migrations()
