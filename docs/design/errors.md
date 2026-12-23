# Errors

What the server answers under `/api` when a request fails. Every such answer is an [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html) problem, `application/problem+json` (decision [0017](../decisions/0017-one-format-for-errors.md); [API design](../superpowers/specs/2026-12-23-api-design.md), section 5), except the answers under Not yet a problem, below. It is made in one place, `problem_response` in `whatshisname.api.problems`, whose three exception handlers replace FastAPI's own ([reference](reference/http-api-errors.md), Replacing the answers).

This page is also where the address in a problem's `type` leads. **Neither this page nor a heading under Types may move or be renamed once released**: the address is part of the API, and `tests/api/test_problems.py` holds it.

## What a problem holds

```json
{ "type": "about:blank", "title": "Not Found", "status": 404 }
```

| Member | Holds |
|---|---|
| `type` | Which error it is: an address on this page, or `about:blank` when the error says no more than its status. A client decides by it |
| `title` | What the type means, in English; for `about:blank`, the status's own phrase |
| `status` | The HTTP status again |
| `detail` | Left out unless there is more to say about this one occurrence, in English |

- `title` and `detail` are for whoever builds a client. Each client writes the text its user reads.
- **No error repeats what was sent**, and a failure of the server says nothing about itself: its traceback goes to the server's log only.
- A client ignores a member it does not know, and treats a `type` it does not know by its status.
- Every problem carries `Cache-Control: no-store`, and keeps the header fields its error came with, such as the `Allow` of a 405. The answer to a `HEAD` request has the same status and header fields.

## Errors without a type of their own

They have `about:blank`:

| Status | When |
|---|---|
| 404 | No such address under `/api`, whoever asks: a browser opening it gets the 404 too, never the client's page |
| 405 | The address does not take this method; `Allow` names one it does |
| 500 | The server failed |

Any other error a route or FastAPI raises as an `HTTPException` is answered the same way, with its text as `detail` when that adds something to the status. FastAPI itself does so for one more: 400 for a JSON body that is not UTF-8.

## Types

### invalid-request

`https://github.com/pvliesdonk/whatshisname/blob/main/docs/design/errors.md#invalid-request`, status 422. The request does not fit the API's description. No route takes input yet; the first that does can answer it.

One more member, `errors`, lists each mistake:

```json
{
  "type": "https://github.com/pvliesdonk/whatshisname/blob/main/docs/design/errors.md#invalid-request",
  "title": "The request does not fit the API's description",
  "status": 422,
  "errors": [{ "place": ["body", "name"], "kind": "missing" }]
}
```

- `place` leads to the mistake: the part of the request (`body`, `query`, `path`, `header` or `cookie`), then names and, in a list, positions counted from 0. For a body that is not JSON, the number after `body` is the character where reading it stopped.
- `kind` is [Pydantic's name](https://docs.pydantic.dev/latest/errors/validation_errors/) for what is wrong, such as `missing`, `string_type` or `json_invalid`. The names come from the library, so an update of it can change one.
- Neither holds a value that was sent. A field the description does not know is named in `place`, by the name it was sent under, so that a typing mistake shows. Pydantic's own message is left out, since it can quote the value.

## In the API's description

Every operation has a `default` answer, `PlainProblem`, whose `type` is always `about:blank`: an error the operation does not list by its status says no more than that status. An error with a type of its own is listed by its status, with a model that fixes the `type`, so that a client can tell the types apart by checking it. An operation that takes input lists `InvalidRequest` as its 422, in place of FastAPI's `HTTPValidationError`, which the description no longer holds (`describe_problems`).

## Not yet a problem

- The refusals not logged in (401) and forged request (403), and logging out under a login without a logout (404), still answer `{"detail": ...}` as JSON ([Login](login.md)). They follow in the next pull request for [#441](https://github.com/pvliesdonk/whatshisname/issues/441).
- A body that is too large: nothing limits the size of a body today, so no request is refused for it, and no route takes a body yet. Setting FastAPI's `max_body_size` is not enough to get a problem: the 413 decided from `Content-Length` is plain text that no exception handler sees ([reference](reference/http-api-errors.md), Replacing the answers).

The two steps of a browser's login, `/api/login` and `/api/login/callback`, answer their own failures with a small page, since a person's browser opens them and no client calls them ([Login](login.md), The notebook's own login).

Outside `/api` errors stay as the framework and the login make them: those answers are for a browser opening a page. A WebSocket to an address that does not exist is closed.
