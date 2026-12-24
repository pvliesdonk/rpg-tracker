# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Shapes of what the API sends and receives."""

from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field
from pydantic.json_schema import SkipJsonSchema


class Health(BaseModel):
    """That the server is up, and nothing else."""

    status: Literal["up"]


class User(BaseModel):
    """The user asking, named as the login names them."""

    name: str


class VersionInfo(BaseModel):
    """Which software is answering, and which version of it."""

    name: str
    version: str


class Answer[Data](BaseModel):
    """What every read of the notebook's data answers (``docs/design/api.md``, The envelope)."""

    # Pydantic leaves the docstring out of the description of Answer[...].
    position: str = Field(
        description="Up to which change the data is true: a text to keep and hand back, not to read"
    )
    data: Data


class Campaign(BaseModel):
    """A campaign of the group's."""

    id: UUID
    name: str
    archived: bool
    first_session_number: int


class List(BaseModel):
    """A list of a campaign's. The lists come in the order of their ``place``."""

    id: UUID
    name: str
    place: int
    has_checkbox: bool
    archived: bool


class Member(BaseModel):
    """A member of a campaign's, one of the group.

    ``user_id`` is the user they log in as, null for a member who never does.
    """

    id: UUID
    name: str
    user_id: UUID | None
    archived: bool


class Entity(BaseModel):
    """An entity of a campaign's.

    ``summary`` is one line that says what it is now, empty when nobody wrote one.
    """

    id: UUID
    list_id: UUID
    title: str
    summary: str


Title = Annotated[str, Field(pattern=r"\S")]
"""An entity's title as a user gives it: not blank, and otherwise anything."""

Summary = Annotated[str, Field(pattern=r"^[^\r\n]*$")]
"""An entity's summary as a user gives it: one line, or empty for none."""


class RequestBody(BaseModel, extra="forbid"):
    """What every request's body is made from: one that refuses a field it does not know."""


class Addition(RequestBody):
    """A request that adds something, once however often it arrives."""

    request_id: UUID = Field(
        description="A random UUID the client makes for the text it has not saved yet, "
        "and keeps with it, also when the text is edited, until a save is confirmed"
    )


class EntityToAdd(Addition):
    """An entity to add to a list of the campaign's.

    ``title`` holds more than spaces. ``summary`` is one line, or empty for none.
    """

    list_id: UUID
    title: Title
    summary: Summary


def _without_default(schema: dict[str, Any]) -> None:
    """Describe a member that is left out when it has no value, not sent as null."""
    del schema["default"]


class Problem(BaseModel):
    """What every error under /api answers (RFC 9457).

    Each kind of problem is a subclass that fixes its ``type``, the member a
    client decides by. ``title`` and ``detail`` are for whoever builds a
    client; neither repeats what was sent.
    """

    type: str
    title: str
    status: int
    detail: str | SkipJsonSchema[None] = Field(default=None, json_schema_extra=_without_default)


class PlainProblem(Problem):
    """An error that says no more than its status."""

    type: Literal["about:blank"]


class NotLoggedIn(Problem):
    """A request without a live login session."""

    type: Literal[
        "https://github.com/pvliesdonk/whatshisname/blob/main/docs/design/errors.md#not-logged-in"
    ]


class ForgedRequest(Problem):
    """A request that may change something and did not come from the notebook's page."""

    type: Literal[
        "https://github.com/pvliesdonk/whatshisname/blob/main/docs/design/errors.md#forged-request"
    ]


class NotAMember(Problem):
    """A write in a campaign by a user who has no member there, or an archived one."""

    type: Literal[
        "https://github.com/pvliesdonk/whatshisname/blob/main/docs/design/errors.md#not-a-member"
    ]


class RequestIdReused[Data](Problem):
    """An addition whose ``request_id`` the user sent before with another request, which was saved.

    ``data`` is what that one added, as it is now, and ``position`` up to
    which change that is true.
    """

    type: Literal[
        "https://github.com/pvliesdonk/whatshisname/blob/main/docs/design/errors.md#request-id-reused"
    ]
    position: str
    data: Data


class Mistake(BaseModel):
    """One thing in a request that does not fit the API's description.

    ``place`` leads to it: the part of the request (``body``, ``query``,
    ``path``, ``header`` or ``cookie``), then names and positions inside it.
    ``kind`` is Pydantic's name for what is wrong, such as ``missing``.
    """

    place: list[str | int]
    kind: str


class InvalidRequest(Problem):
    """A request that does not fit the API's description, and each mistake in it."""

    type: Literal[
        "https://github.com/pvliesdonk/whatshisname/blob/main/docs/design/errors.md#invalid-request"
    ]
    errors: list[Mistake]
