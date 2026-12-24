# API

What the routes under `/api` share, and the resources they serve. It is the built part of the [API design](../superpowers/specs/2026-12-23-api-design.md) (decisions [0015](../decisions/0015-api-resources.md) and [0018](../decisions/0018-shape-of-a-change.md)): reading. What fails is in [Errors](errors.md), who may ask in [Login](login.md). The shapes themselves are in the API's description (`/api/openapi.json`, or `/api/docs` for a person), which the client's types are made from ([Architecture](architecture.md), Contract between server and client).

## Resources

| `GET` | Answers |
|---|---|
| `/api/campaigns` | Every campaign, in the order they were made |
| `/api/campaigns/{campaign_id}` | One campaign: `id`, `name`, `archived`, `first_session_number` |
| `/api/campaigns/{campaign_id}/lists` | The campaign's lists in their order, the archived ones too: `id`, `name`, `place`, `has_checkbox`, `archived` |
| `/api/campaigns/{campaign_id}/members` | The campaign's members in the order they were added, the archived ones too: `id`, `name`, `user_id`, `archived` |
| `/api/campaigns/{campaign_id}/entities` | The campaign's entities, whatever their list, in the order they were added: `id`, `list_id`, `title`, `summary` |
| `/api/campaigns/{campaign_id}/entities/{entity_id}` | One entity |

The client does not use them yet.

- **Everything in a campaign has its address under that campaign.** A campaign there is not gives a 404 on every one of them, with the `detail` "There is no such campaign". An entity that is not in the campaign of the address is a 404 too, also when another campaign has it, with the `detail` "There is no such entity in this campaign". An identifier that is no UUID gives a 422.
- **An identifier is a UUID as text.** A client reads nothing from it.
- **Names** are the ontology's words in `snake_case`: collections in the plural, fields as storage names them.
- **A collection comes whole.** Two lists with the same `place` come in the order of their `id`.
- **An entity's `summary` is empty when nobody wrote one.** Its title and summary come as they are stored, with whatever a user typed: a client shows them as text and never as markup.
- **An entity's parent, and whether it is deleted, are on no answer yet.** Storage has a place for both ([Storage](storage.md), The tables of the history) and nothing sets them. They come with what does.
- **Every user who is logged in reads every campaign** ([threat model](threat-model.md), What users can and cannot expect). Nobody has to be a member to read, only to change something (Who may change something in a campaign, below).
- **A member names their user by `user_id`**, the user's identifier in the database, or null for a member who never logs in. The login service's issuer and subject for that user are on no answer. A user has at most one member in a campaign, so a `user_id` is there at most once. No answer tells a client its own user's identifier yet: `/api/me` has the name only.

## The envelope

Every read of what the notebook records answers this:

```json
{ "position": "AAECAwQFBgcICQoLDA0ODwAAAAAAAAAB", "data": { "id": "…", "name": "The Salt Road", "…": "…" } }
```

`data` is one resource, or an array of them for a collection. `/api/health`, `/api/me` and `/api/version` give nothing the notebook records, and have no envelope.

### Positions

`position` says up to which change the answer is true. It is read in the same database transaction as the data, so a change made meanwhile is in both or in neither.

- **A client keeps it and hands it back, and reads nothing from it.** It is at most 100 letters, digits, `-` and `_`, so it needs no quoting in an address or as the id of a server-sent event. That one position differs from another says only that there was a change in between, somewhere in the notebook, or a new generation.
- **What is in it is the server's business**: the database's generation ([Storage](storage.md), The generation) and the number of the latest change, in whichever campaign's history or the notebook's own, 0 before the first. `position_text` in `whatshisname.api.reads` writes the 16 bytes of the one and the 8 of the other as base64url, 32 characters. It hides neither: whoever decodes it learns how many changes there have been, and a random value that opens nothing.
- **No route takes one back yet.** Corrections ([#452](https://github.com/pvliesdonk/whatshisname/issues/452)) and the history ([#453](https://github.com/pvliesdonk/whatshisname/issues/453)) will.

## A route that reads

```python
@campaign_router.get("/lists")
def read_lists(campaign_id: CampaignId, database: DatabaseDep) -> Answer[list[List]]:
    with read_notebook(database) as reading:
        existing_campaign(reading.connection, campaign_id)
        ...
        return answer(reading.position, lists)
```

- **`DatabaseDep`** (`whatshisname.api.reads`) gives the open database the application was made with, never a connection: FastAPI may run a dependency and its route on different threads ([reference](reference/python-sqlite-access.md), FastAPI: its tutorial and its threads), and a connection is one thread's at a time. In an application made without a database, as to export the description, the routes are there and fail when asked.
- **The route is a `def`**, so FastAPI runs it in a thread and the event loop never waits for the disk.
- **One `read_notebook` block** (`whatshisname.storage.reading`) holds everything the route reads: one database transaction, whose first read is the position.
- **A route in a campaign hangs on `campaign_router`** (`whatshisname.api.campaigns`), itself or in a router that one includes, as `entities_router` (`whatshisname.api.entities`) is, and takes `campaign_id` as `CampaignId`, from the address and nowhere else ([reference](reference/fastapi-shared-checks.md), A check that reads a path parameter). It has the check for a member, which lets every read pass.

## Who may change something in a campaign

A user who has a member there; being a member is the notebook's one permission ([ontology](ontology.md), Member). `require_member` in `whatshisname.api.campaigns` checks it, in one place: it is a dependency of `campaign_router`, so a route that hangs there has it without naming it. No route there changes anything yet; the first one adds an entity ([#451](https://github.com/pvliesdonk/whatshisname/issues/451)).

- **It asks by the method.** A request with one of `SAFE_METHODS` (`whatshisname.api.forgery`) reads and passes. Any other needs the user's member in the campaign of the address, and is refused without one ([Errors](errors.md), not-a-member).
- **An archived member does not count**: archived means no longer in use. Nothing archives a member yet, and the owner has not been asked; the part that does ([Campaigns and their setup](https://github.com/pvliesdonk/whatshisname/milestone/9)) settles it.
- **It comes after the login and the check for a forged request, and before the rest.** A campaign there is not is a 404 to anyone who is logged in. Only a query parameter the description does not name, an identifier that is no UUID and a body that is no JSON are refused earlier: FastAPI reads the body before any dependency runs, whoever sent it ([reference](reference/fastapi-shared-checks.md), What an application-wide dependency covers). Whether the body fits is only looked at for a member.
- **The check and the write are two database transactions.** That does no harm today: nothing removes or archives a member, or links one to another user, while the server serves, except the roster file, which is read before it serves ([Storage](storage.md), Temporary: the roster from a file). **Whatever comes to do so in the app has to settle this**, by checking the member again in the database transaction of the write, or by accepting that a write which was under way still arrives.

## What holds the conventions

Tests walk every route, and each has a second test that shows it finds a departure:

- `tests/api/test_conventions.py`: every name is `snake_case`; every read has the envelope, or is listed there with a reason; every route in a campaign gives a 404 for a campaign there is not; every route that may change something asks for a member, or is listed there with a reason, as logging out is.
- `tests/api/test_route_errors.py`: every error is the one described, and a query parameter the description does not name is refused ([Errors](errors.md)).
- `tests/api/test_app.py`: every route is under `/api`.

`tests/storage/test_reading.py` makes a change in the middle of a read; `tests/api/test_reads.py` holds the form of a position.
