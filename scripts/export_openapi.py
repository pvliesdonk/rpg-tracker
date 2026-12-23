# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Write the server's API description, from which the client is generated.

The description is built from the application itself, with no server
running, and written the same way every time, so that the contract check can
compare the generated client with the committed one.

Usage: ``python -m scripts.export_openapi > openapi.json``; `make api-client` runs it.
"""

import json
import sys
from typing import TYPE_CHECKING

from whatshisname.api.app import create_app

if TYPE_CHECKING:
    from fastapi import FastAPI

    from whatshisname.storage.engines import Database


class _NoLogin:
    """Stands where the application takes a login; the description depends on none.

    Nothing is ever asked of this application, so nobody needs to be named.
    """

    def put_in_front_of(self, app: FastAPI, database: Database | None) -> None:
        """Leave the application as it is."""


def render() -> str:
    """Return the API description as indented JSON, with a final newline."""
    return json.dumps(create_app(_NoLogin()).openapi(), indent=2, ensure_ascii=False) + "\n"


def main() -> None:
    """Write the API description to standard output."""
    sys.stdout.write(render())


if __name__ == "__main__":
    main()
