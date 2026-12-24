# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Refuses a query parameter the API's description does not name.

FastAPI ignores one, so a typing mistake would answer as if nothing had been
asked (``docs/design/errors.md``, invalid-request). Why it is one dependency
that reads the description:
``docs/design/reference/fastapi-shared-checks.md``, A check on the query
parameters.
"""

from typing import TYPE_CHECKING, Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError

if TYPE_CHECKING:
    from collections.abc import Mapping


class RefuseUnknownParameters:
    """The check, as one dependency for a router every route of the API hangs on.

    A parameter counts as known when the description names it for the
    operation, whether the route declares it or a dependency of a router
    around it does. A route the description leaves out takes none.
    """

    def __init__(self) -> None:
        """Read nothing yet: routes may still be added."""
        self._known: Mapping[str, frozenset[str]] | None = None

    async def __call__(self, request: Request) -> None:
        """Let a request through when the description names all its query parameters.

        Args:
            request: The request, already matched to its route.

        Raises:
            RequestValidationError: It has others; each is named, as Pydantic
                names a field it forbids.
        """
        if not request.query_params:
            return
        if self._known is None:
            # Once per process, for a few milliseconds.
            self._known = _query_parameters(request.app.openapi())
        # The route function's name is the operation id (_operation_id in app.py).
        known = self._known.get(request.scope["route"].name, frozenset())
        unknown = [name for name in request.query_params if name not in known]
        if unknown:
            raise RequestValidationError(
                [{"type": "extra_forbidden", "loc": ("query", name)} for name in unknown]
            )


def _query_parameters(description: Mapping[str, Any]) -> dict[str, frozenset[str]]:
    """The names of each operation's query parameters, by operation id."""
    return {
        operation["operationId"]: frozenset(
            parameter["name"]
            for parameter in operation.get("parameters", ())
            if parameter["in"] == "query"
        )
        for operations in description["paths"].values()
        for operation in operations.values()
    }
