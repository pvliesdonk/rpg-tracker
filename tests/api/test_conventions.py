# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The checks that every route keeps the API's conventions (``docs/design/api.md``).

Each check returns what departs, so that a second test can show that it
finds a departure. The errors have a walk of their own, in
``test_route_errors.py``.
"""

import re
from typing import TYPE_CHECKING, Annotated, Any, Final
from uuid import uuid7

import httpx2
import pytest
from fastapi import APIRouter, Query, Request, Response
from fastapi.routing import iter_route_contexts
from pydantic import BaseModel

from tests.support.login import AS_DEVELOPER
from whatshisname.api.app import create_app
from whatshisname.api.campaigns import NO_SUCH_CAMPAIGN, campaign_router, require_member
from whatshisname.api.forgery import REQUEST_HEADER, SAFE_METHODS
from whatshisname.api.schemas import Answer, User

if TYPE_CHECKING:
    from collections.abc import Iterator

    from fastapi import FastAPI
    from fastapi.dependencies.models import Dependant

    from whatshisname.storage.engines import Database

WITHOUT_THE_ENVELOPE: Final = {
    "/api/health": "whether the server is up, for the image's health check",
    "/api/me": "who is asking, which no change in the history alters",
    "/api/version": "which software answers",
}
"""The reads that give nothing of what the notebook records, each with the reason."""

WITHOUT_A_MEMBER: Final = {
    "POST /api/logout": "ends the user's own login session, and touches no campaign",
}
"""The writes anyone who is logged in may make, each with the reason."""

WHAT_MAKES_IT_SAFE: Final = {"request_id", "based_on", "follows"}
"""What a write carries, so that it can meet another one and arrive twice."""

WITHOUT_WHAT_MAKES_IT_SAFE: Final = {
    "POST /api/logout": "touches none of the notebook's data, and has no body",
}
"""The writes that carry none of those, each with the reason."""

RECOGNISED_BY_FOLLOWS: Final = {
    "POST /api/campaigns/{campaign_id}/sessions/start": "a repeat finds the session it started",
}
"""The writes that add something without a request_id, each with the reason."""

IN_A_CAMPAIGN: Final = "/api/campaigns/{campaign_id}"

_SNAKE_CASE: Final = re.compile(r"[a-z][a-z0-9]*(_[a-z0-9]+)*")


def _resolve(description: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    """The schema itself, where the description only refers to it."""
    name = schema.get("$ref", "").rpartition("/")[2]
    found: dict[str, Any] = description["components"]["schemas"][name] if name else schema
    return found


def names_that_are_not_snake_case(app: FastAPI) -> set[str]:
    """Every such name of a field, a parameter or a part of an address."""
    description = app.openapi()
    names = {
        field
        for schema in description["components"]["schemas"].values()
        for field in schema.get("properties", {})
    }
    for path, operations in description["paths"].items():
        names |= {part.strip("{}") for part in path.split("/") if part}
        names |= {
            parameter["name"]
            for operation in operations.values()
            for parameter in operation.get("parameters", ())
        }
    return {name for name in names if not _SNAKE_CASE.fullmatch(name)}


def reads_without_the_envelope(app: FastAPI) -> set[str]:
    """The addresses whose GET gives something else than a position and data."""
    description = app.openapi()
    found = set()
    for path, operations in description["paths"].items():
        if "get" not in operations:
            continue
        content = operations["get"]["responses"]["200"]["content"]
        schema = _resolve(description, content.get("application/json", {}).get("schema", {}))
        if not {"position", "data"} <= set(schema.get("required", ())):
            found.add(path)
    return found


def _fields(
    description: dict[str, Any], part: object, seen: frozenset[str] = frozenset()
) -> set[str]:
    """The name of every field a part of the description has, at any depth."""
    if isinstance(part, list):
        return {name for each in part for name in _fields(description, each, seen)}
    if not isinstance(part, dict):
        return set()
    names = set(part.get("properties", {}))
    reference = part.get("$ref")
    if reference and reference not in seen:
        names |= _fields(description, _resolve(description, part), seen | {reference})
    return names.union(*(_fields(description, each, seen) for each in part.values()))


def answers_that_name_a_user_at_the_login_service(app: FastAPI) -> set[str]:
    """Every operation with an answer, an error included, that has a subject or an issuer."""
    description = app.openapi()
    return {
        f"{method.upper()} {path}"
        for path, operations in description["paths"].items()
        for method, operation in operations.items()
        if _fields(description, operation["responses"]) & {"subject", "issuer"}
    }


def _routes_in_a_campaign(app: FastAPI) -> Iterator[tuple[str, str]]:
    """The method and address of every route in a campaign, one campaign itself included."""
    for route in iter_route_contexts(app.routes):
        path = route.path or ""
        if path.startswith("/api/campaigns/"):
            yield from ((method, path) for method in route.methods or ())


async def routes_that_miss_an_unknown_campaign(app: FastAPI) -> set[str]:
    """The routes that answer something else than the 404 for a campaign there is not."""
    found = set()
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(
        transport=transport, base_url="http://testserver", headers={REQUEST_HEADER: "tests"}
    ) as http:
        for method, path in _routes_in_a_campaign(app):
            response = await http.request(method, re.sub(r"\{\w+\}", str(uuid7()), path))
            if response.status_code != 404 or response.json().get("detail") != NO_SUCH_CAMPAIGN:
                found.add(f"{method} {path}")
    return found


def _asks_for_a_member(dependant: Dependant | None) -> bool:
    """Whether the check for a member is among what a route depends on."""
    if dependant is None:
        return False
    return dependant.call is require_member or any(
        _asks_for_a_member(each) for each in dependant.dependencies
    )


def writes_without_the_member_check(app: FastAPI) -> set[str]:
    """Every route that may change something and lets anyone who is logged in do so."""
    return {
        f"{method} {route.path}"
        for route in iter_route_contexts(app.routes)
        for method in (route.methods or set()) - SAFE_METHODS
        # A plain Starlette route has no dependencies at all.
        if not _asks_for_a_member(getattr(route, "dependant", None))
    }


def _bodies(app: FastAPI) -> Iterator[tuple[str, dict[str, Any], dict[str, Any]]]:
    """Every operation that may change something, with the schema of its body, if it has one."""
    description = app.openapi()
    for path, operations in description["paths"].items():
        for method, operation in operations.items():
            if method.upper() in SAFE_METHODS:
                continue
            content = operation.get("requestBody", {}).get("content", {})
            schema = content.get("application/json", {}).get("schema", {})
            yield f"{method.upper()} {path}", operation, _resolve(description, schema)


def writes_that_do_not_say_what_makes_them_safe(app: FastAPI) -> set[str]:
    """Every write whose body need not have one of the three, or that adds without a request_id."""
    found = set()
    for name, operation, body in _bodies(app):
        carried = WHAT_MAKES_IT_SAFE & set(body.get("required", ()))
        adds = "201" in operation["responses"]
        if not carried or (adds and "request_id" not in carried):
            found.add(name)
    return found


def bodies_that_take_an_unknown_field(app: FastAPI) -> set[str]:
    """Every request whose body may have a field the description does not name."""
    return {
        name
        for name, _operation, body in _bodies(app)
        if body and body.get("additionalProperties") is not False
    }


@pytest.mark.small
def test_every_name_is_in_snake_case() -> None:
    assert names_that_are_not_snake_case(create_app(AS_DEVELOPER)) == set()


@pytest.mark.small
def test_every_read_has_the_envelope_or_is_named_with_a_reason() -> None:
    assert reads_without_the_envelope(create_app(AS_DEVELOPER)) == set(WITHOUT_THE_ENVELOPE)


@pytest.mark.small
def test_only_the_user_asking_is_told_a_subject() -> None:
    app = create_app(AS_DEVELOPER)
    assert answers_that_name_a_user_at_the_login_service(app) == {"GET /api/me"}


@pytest.mark.small
def test_the_check_finds_a_subject_deep_in_an_answer_and_in_an_error() -> None:
    app = create_app(AS_DEVELOPER)

    @app.get("/api/users")
    async def read_users() -> Answer[list[User]]:
        return Answer(position="", data=[])

    @app.get("/api/refused", responses={409: {"model": User}})
    async def refuse() -> None: ...

    assert answers_that_name_a_user_at_the_login_service(app) == {
        "GET /api/me",
        "GET /api/users",
        "GET /api/refused",
    }


@pytest.mark.medium
@pytest.mark.anyio
async def test_nothing_is_found_in_a_campaign_there_is_not(notebook: Database) -> None:
    app = create_app(AS_DEVELOPER, notebook)
    assert ("GET", f"{IN_A_CAMPAIGN}/lists") in set(_routes_in_a_campaign(app))
    assert await routes_that_miss_an_unknown_campaign(app) == set()


@pytest.mark.small
def test_every_write_asks_for_a_member_or_is_named_with_a_reason() -> None:
    assert writes_without_the_member_check(create_app(AS_DEVELOPER)) == set(WITHOUT_A_MEMBER)


@pytest.mark.small
def test_every_write_says_what_makes_it_safe_or_is_named_with_a_reason() -> None:
    app = create_app(AS_DEVELOPER)
    assert writes_that_do_not_say_what_makes_them_safe(app) == {
        *WITHOUT_WHAT_MAKES_IT_SAFE,
        *RECOGNISED_BY_FOLLOWS,
    }
    assert bodies_that_take_an_unknown_field(app) == set()


class _Correction(BaseModel):
    """A body that has what a correction needs, and takes any field."""

    based_on: str
    request_id: str = ""


@pytest.mark.small
def test_the_check_finds_the_writes_that_are_not_safe() -> None:
    app = create_app(AS_DEVELOPER)

    @app.patch("/api/corrected")
    async def correct(_body: _Correction) -> None: ...

    @app.post("/api/added", status_code=201)
    async def add(_body: _Correction) -> None: ...

    @app.post("/api/bare")
    async def write_bare() -> None: ...

    assert writes_that_do_not_say_what_makes_them_safe(app) == {
        *WITHOUT_WHAT_MAKES_IT_SAFE,
        *RECOGNISED_BY_FOLLOWS,
        "POST /api/added",
        "POST /api/bare",
    }
    assert bodies_that_take_an_unknown_field(app) == {"PATCH /api/corrected", "POST /api/added"}


class _Odd(BaseModel):
    """A field with a name the API does not use."""

    listId: int  # noqa: N815 -- what the check has to find


@pytest.mark.medium
@pytest.mark.anyio
async def test_the_checks_find_what_departs(notebook: Database) -> None:
    app = create_app(AS_DEVELOPER, notebook)
    router = APIRouter(prefix=IN_A_CAMPAIGN)

    @router.get("/oddThings/{thingId}")
    async def read_odd(
        thingId: str,  # noqa: N803 -- as above
        sortBy: Annotated[str, Query()] = "",  # noqa: N803 -- as above
    ) -> _Odd:
        return _Odd(listId=len(thingId + sortBy))

    # In a campaign, but not on the router with the check.
    @router.post("/things")
    async def add_unasked() -> None: ...

    guarded = APIRouter(dependencies=campaign_router.dependencies)

    @guarded.post(f"{IN_A_CAMPAIGN}/guarded")
    async def add_guarded() -> None: ...

    async def write_past_fastapi(_request: Request) -> Response:
        return Response()

    app.include_router(router)
    app.include_router(guarded)
    app.add_route("/api/plain", write_past_fastapi, methods=["PUT"])
    path = f"{IN_A_CAMPAIGN}/oddThings/{{thingId}}"

    assert names_that_are_not_snake_case(app) == {"oddThings", "thingId", "sortBy", "listId"}
    assert reads_without_the_envelope(app) == {*WITHOUT_THE_ENVELOPE, path}
    assert await routes_that_miss_an_unknown_campaign(app) == {
        f"GET {path}",
        f"POST {IN_A_CAMPAIGN}/things",
    }
    assert writes_without_the_member_check(app) == {
        *WITHOUT_A_MEMBER,
        f"POST {IN_A_CAMPAIGN}/things",
        "PUT /api/plain",
    }
