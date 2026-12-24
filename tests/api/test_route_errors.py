# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""The check that every route's errors are the problems its description names.

It walks the routes with FastAPI's ``iter_route_contexts``, which also sees
those of an included router (``docs/design/reference/fastapi-shared-checks.md``),
asks each one without a login and as another site would, and compares what
comes back with the API's description. An error only a route itself can give
is compared as far as the description goes; the route's own tests hold the rest.
"""

from typing import TYPE_CHECKING, Any, Final

import httpx2
import pytest
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from fastapi.routing import iter_route_contexts

from tests.support.login import WITHOUT_A_LOGIN_SESSION, HeaderLogin
from whatshisname.api.app import create_app
from whatshisname.api.problems import PROBLEM_MEDIA_TYPE
from whatshisname.api.schemas import Health

if TYPE_CHECKING:
    from collections.abc import Iterator

    from fastapi import FastAPI

    from whatshisname.api.login import Login

pytestmark = pytest.mark.small

NOT_DESCRIBED: Final = {
    "/api/openapi.json": "it is the description",
    "/api/docs": "a page for a person, made from the description",
    "/api/login": "a step of a browser's login, which answers with a page",
    "/api/login/callback": "a step of a browser's login, which answers with a page",
}
"""The routes the description leaves out, each with the reason."""

AS_ZOE: Final = {"x-test-user": "zoe"}


def _operations(app: FastAPI) -> Iterator[tuple[str, str, dict[str, Any] | None]]:
    """Every route's method and path, with its operation in the description."""
    paths = app.openapi()["paths"]
    for route in iter_route_contexts(app.routes):
        assert route.path is not None
        for method in sorted(route.methods or ()):
            yield method, route.path, paths.get(route.path, {}).get(method.lower())


def _type_described(app: FastAPI, answer: dict[str, Any]) -> str | None:
    """The one type of problem an answer in the description has, or ``None`` for anything else."""
    content = answer.get("content", {})
    if set(content) != {PROBLEM_MEDIA_TYPE}:
        return None
    name = content[PROBLEM_MEDIA_TYPE]["schema"].get("$ref", "").rpartition("/")[2]
    schema = app.openapi()["components"]["schemas"].get(name, {})
    described: str | None = schema.get("properties", {}).get("type", {}).get("const")
    return described


def _type_given(response: httpx2.Response) -> str | None:
    """The type of the problem a request was answered with, or ``None`` for another format."""
    if response.headers.get("content-type") != PROBLEM_MEDIA_TYPE:
        return None
    given: str = response.json()["type"]
    return given


async def _errors_that_differ(app: FastAPI) -> list[str]:
    """Name each described route's errors that are no problem, or not the one described."""
    found = []
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as http:
        for method, path, operation in _operations(app):
            if operation is None:
                continue
            answers = operation["responses"]
            errors = {key: value for key, value in answers.items() if key[0] not in "123"}
            types = {status: _type_described(app, answer) for status, answer in errors.items()}
            found += [f"{method} {path}: {key} is no problem" for key in types if not types[key]]
            # Without a login, and as another site makes a logged-in browser ask.
            for refusal, headers in (("401", {}), ("403", AS_ZOE)):
                response = await http.request(method, path, headers=headers)
                status = str(response.status_code)
                if refusal in types and status != refusal:
                    found.append(f"{method} {path}: lists {refusal} but gives {status}")
                if response.is_error and _type_given(response) != types.get(
                    status, types["default"]
                ):
                    found.append(f"{method} {path}: gives another {status} than described")
    return found


@pytest.mark.anyio
async def test_every_route_answers_the_errors_its_description_names() -> None:
    assert await _errors_that_differ(create_app(HeaderLogin())) == []


@pytest.mark.parametrize(
    "login", [HeaderLogin(), WITHOUT_A_LOGIN_SESSION], ids=["another-login", "the-notebooks-own"]
)
def test_every_route_is_described_or_named_with_a_reason(login: Login) -> None:
    app = create_app(login)
    missing = {path for _method, path, operation in _operations(app) if operation is None}
    assert missing - set(NOT_DESCRIBED) == set()


@pytest.mark.anyio
async def test_the_check_finds_the_routes_whose_errors_differ() -> None:
    app = create_app(HeaderLogin())
    router = APIRouter(prefix="/api")

    @router.get("/described-as-json", responses={409: {"model": Health}})
    async def describe_as_json() -> None: ...

    @router.get("/answered-as-json")
    async def answer_as_json() -> JSONResponse:
        return JSONResponse({"detail": "taken"}, 409)

    @router.get("/never-refused", responses={403: {"description": "Never given"}})
    async def never_refuse() -> None: ...

    app.include_router(router)

    assert await _errors_that_differ(app) == [
        "GET /api/described-as-json: 409 is no problem",
        "GET /api/answered-as-json: gives another 409 than described",
        "GET /api/never-refused: lists 403 but gives 200",
    ]
