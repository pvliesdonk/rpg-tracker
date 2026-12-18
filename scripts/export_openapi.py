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
from ipaddress import ip_network

from rpg_tracker.api.app import create_app
from rpg_tracker.api.login import LoginSettings

# The description does not depend on the login's settings; the application
# needs some to be built.
_ANY_LOGIN = LoginSettings(trusted_proxies=(ip_network("127.0.0.1/32"),), user_header="Remote-User")


def render() -> str:
    """Return the API description as indented JSON, with a final newline."""
    return json.dumps(create_app(_ANY_LOGIN).openapi(), indent=2, ensure_ascii=False) + "\n"


def main() -> None:
    """Write the API description to standard output."""
    sys.stdout.write(render())


if __name__ == "__main__":
    main()
