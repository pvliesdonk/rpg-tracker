# How the notebook stores the whole domain model (#390)

Status: agent-authored, 22 December 2026, from the owner's answers in the conversation that researched it. The agent put 26 numbered questions to the owner in five rounds, each with a recommended answer. The owner agreed to each as proposed, except where their words are quoted, and confirmed the whole ("24 25 agreed"), then agreed to one more question the draft raised ("Q26 agreed"). After the page merged, the owner agreed to a 27th, the marker for a stop that was not clean (§6), and approved the verdict: "Q27 was agreed. Lets do this" ([comment on #390](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7947328366), 22 December 2026). The same day, in the conversation that orchestrated [#404](https://github.com/pvliesdonk/whatshisname/pull/404), the owner answered three questions the decision records raised ("Yes to the questions"): Q28, rewording four lines of decisions 0006 and 0007 that this page answers; Q29, a record for backups, restores and the generation (§10); Q30, the columns that describe a picture kept in `picture_content` and declared before its bytes (§2, §9). The wording and the details below the level of those answers are the agent's, and a line that the owner was not asked about says so. Issue: [#390](https://github.com/pvliesdonk/whatshisname/issues/390), milestone Storage and the API; the working notes and every round are comments there.

The owner approved this page on 22 December 2026, and its decisions are recorded in [0009](../../decisions/0009-current-and-versions-tables.md) (the layout), [0010](../../decisions/0010-identifiers-and-moments.md) (identifiers and moments), [0011](../../decisions/0011-database-access.md) (database access), [0012](../../decisions/0012-pictures-in-the-database.md) (pictures), [0013](../../decisions/0013-sqlite-from-uv-python.md) (the image's SQLite) and [0014](../../decisions/0014-backups-and-restores.md) (backups, restores and the generation). Once a feature builds a part of it, that part is described in `docs/design/`, and this page stays the plan for what is not built yet.

This page answers #390 together with these, and repeats none of them:

- **The terms:** the [ontology](../../design/ontology.md). Every concept below is defined there.
- **What is recorded and what is worked out:** the [model page](2026-12-19-domain-model.md), sections 2, 3 and 7. This page says where each of those facts sits.
- **The decisions it builds on:** [0003](../../decisions/0003-single-server-process.md) (one server process), [0006](../../decisions/0006-one-change-log.md) (every write is one database transaction that records its change, numbered in commit order) and [0007](../../decisions/0007-sqlite.md) (SQLite, one file).
- **The evidence:** the reference pages under [`docs/design/reference/`](../../design/reference/index.md), each cited where it decides something.

## 1. How to read this page

- **Words.** The ontology's, with no other meaning. A database concept that shares a word with a domain term is qualified: a database transaction, the database's journal (its write-ahead log), a login session. A *table of record* holds facts the model records; a *derived table* holds what can be worked out again from them.
- **Names.** Table and column names are this page's proposal and follow the ontology (`transaction` is an SQL keyword, which SQLAlchemy quotes); a feature that builds a table may rename a column if the ontology's words still hold, and says so in `docs/design/`.
- **Provisional.** A fact the model left as the product spec sketches it (a list's colour and place, a picture's sizes, the order of coin kinds) is placed here and marked provisional; the milestone that builds it decides (Q6).
- **Not here.** How a route, an identifier, a position in the history or one change looks in the API is research issue [#391](https://github.com/pvliesdonk/whatshisname/issues/391)'s, which waits on this page.

## 2. The shape

Every concept the model records gets two tables:

- **its current table**: one row for each thing that exists now, holding what the model records about it (model §2);
- **its versions table**: one row for each change that touched the thing, holding the whole thing as that change left it, the change's number, and whether that change removed it.

A `change` table holds the changes themselves. Containers with nothing recorded on them (the notebook, a journal, the purse, a roster, a history) get no table: each is identified by what it belongs to.

Why two tables (Q8): SQLite holds the model's storage rules (model §7) only on rows that stand for one thing each. A view of the latest versions can take writes through INSTEAD OF triggers, but it can be neither indexed nor the parent of a foreign key, and "the latest version" needs a subquery, which a partial index cannot hold ([`sqlite-constraints.md`](../../design/reference/sqlite-constraints.md), Writing through a view). So the current state is kept as a stored copy of the latest versions, and storage holds the rules on it. The model's sentence that the present state "is no second fact" stays true of the model: storage keeps the copy so that it can hold rules, and the write path keeps the two in step.

### The tables of record

Every table is `STRICT` (Q13). Every identifier is a UUIDv7 stored as a 16-byte BLOB (§4). Every campaign-owned table carries `campaign_id` and declares `UNIQUE (campaign_id, id)`, so that its children can point at it with a key that includes the campaign (§3).

| Table | Columns, besides `id` and `campaign_id` | Rules storage holds |
|---|---|---|
| `user` | `issuer`, `subject` (no `campaign_id`) | `UNIQUE (issuer, subject)` |
| `campaign` | `name`, `archived`, `first_session_number` (no `campaign_id`) | |
| `list` | `name`, `has_checkbox`, `archived`; provisional: `colour`, `place` | |
| `session` | `date`, `title` (nullable), `place` (its place among the campaign's sessions of the same date) | `UNIQUE (campaign_id, date, place)` |
| `entity` | `list_id`, `title`, `summary`, `parent_id` (nullable), `done_session_id` (nullable), `deleted` | the parent is in the same campaign and the same list, through `UNIQUE (campaign_id, list_id, id)` (§3); the session of done is in the same campaign |
| `entry` | `entity_id` (null for the campaign's own journal), `session_id`, `text` | one entry per journal and session |
| `picture` | `entry_id`, `place`, `content_id` | |
| `picture_content` | `media_type`; provisional: `width`, `height`; then `data`, declared last | written once, never changed; no column after `data` (Q30) |
| `coin_kind` | `short_name`; provisional: `place` | |
| `transaction` | `session_id`, `text` | |
| `transaction_amount` | `transaction_id`, `coin_kind_id`, `amount` (no `id`) | one amount per transaction and coin kind; never zero |
| `member` | `name`, `user_id` (nullable), `archived` | one member per user per campaign |
| `character` | `member_id`, `entity_id` | an entity played by at most one member at a time |
| `mark` | `name`, `scope` (`session` or `campaign`), `archived`, `is_present` | one Present per campaign |
| `mark_held` | `mark_id`, `member_id`, `session_id` (nullable) | a mark held once per member, and per session for a mark with session scope |
| `change` | `number`, `campaign_id` (nullable), `user_id` (nullable), `moment`, `request_id` (nullable), `request_fingerprint` (nullable) | `UNIQUE (number, campaign_id)`, the parent of every version's key to its change; a `request_id` once per user |

How the model's containers map:

- **The journal.** An entry with an `entity_id` is in that entity's journal; an entry without one is in the campaign's own journal. "One entry per journal and session" is two partial unique indexes: `(entity_id, session_id) WHERE entity_id IS NOT NULL` and `(campaign_id, session_id) WHERE entity_id IS NULL`. Both columns are `NOT NULL` where they apply, since a `UNIQUE` treats two NULLs as different ([`sqlite-constraints.md`](../../design/reference/sqlite-constraints.md), UNIQUE, PRIMARY KEY and NULL).
- **Sessions that share a date** are ordered by `place`. SQLite's `UNIQUE` cannot be deferred to the commit, so swapping two places in place would collide partway through; the write path reorders them by moving a row through a free place, such as a negative one, inside the one database transaction.
- **A mark held** is unique by two partial indexes: `(mark_id, member_id) WHERE session_id IS NULL`, for a mark with campaign scope, and `(mark_id, member_id, session_id) WHERE session_id IS NOT NULL`, for one with session scope. That `session_id` is set exactly when the mark's scope is `session` is the write path's, since a `CHECK` cannot read another table.
- **The purse** is the campaign's transactions; **the roster** is the campaign's members; **a history** is the changes whose `campaign_id` names the campaign, or is null for the notebook's own. A change belongs to the history of the campaign it is about, including the change that makes the campaign, its lists and its roster; the notebook's own history holds only changes about no campaign, such as a user first seen (Q26).
- **A change that adds something keeps the request that asked for it** (added on 23 December 2026 with [#391](https://github.com/pvliesdonk/whatshisname/issues/391)'s Q7, which the owner agreed to that day): `request_id`, the random value the client sent, as 16 bytes, and `request_fingerprint`, a hash of the request's content. The server recognises a repeated save by them ([API design](2026-12-23-api-design.md), section 4). Unique by a partial index, `(user_id, request_id) WHERE request_id IS NOT NULL`. They are a device of storage, not a fact the model records, and the history does not show them.
- **An entry with no text and no picture does not exist.** Emptying one removes its current row; its versions stay. `text` may be the empty string only while the entry has a picture, which the write path holds.
- **A character that ends**, a mark taken back, a session taken back (§12) and an emptied entry are all the same storage event: the current row goes, and the change records a version that says the thing no longer exists. "Played by at most one member at a time" is then a plain `UNIQUE (entity_id)` on `character`, since an ended character has no current row.
- **Present** is the mark whose `is_present` is 1, held unique per campaign by a partial index. The model records no such fact; the agent added it so that code can find Present without naming a mark. The owner was not asked.
- **A transaction's amounts** are rows of their own, one per coin kind the transaction moves, because a transaction moves any number of coin kinds at once (the ontology). The purse's totals are a `SUM` and are never stored. That no coin kind goes below nothing is checked by the write path inside the database transaction that adds or changes a transaction.

### The versions tables

Each table of record except `picture_content` has a versions table, named after it with `_version`:

- the same columns as the current table, with the same types;
- `change_number`, a foreign key to `change`;
- `removed`: 0, or 1 when the change removed the thing, in which case the other columns repeat what it was;
- primary key `(id, change_number)`, or the current table's own key with `change_number` for `transaction_amount`;
- an index on `change_number`, so that everything one change touched can be read without scanning.

A versions table has no foreign keys to current tables, since a version may name a thing that no longer exists. A campaign-owned versions table has the composite foreign key `(change_number, campaign_id)` to `change (number, campaign_id)`, so a version can only belong to a change in its own campaign's history. `campaign_version` uses the campaign's own `id` as its campaign: its key `(change_number, id)` references `change (number, campaign_id)`, so even the change that makes a campaign is in that campaign's history (Q26). `change` declares `UNIQUE (number, campaign_id)` in its own `CREATE TABLE`, since SQLite refuses a foreign key whose parent columns are not declared unique. A test holds every current table's columns equal to its versions table's (Q9).

`picture_content` has no versions: its rows are written once and never changed or removed, and versions of `picture` point at them.

## 3. Nothing pointing across campaigns

Every foreign key between campaign-owned tables includes the campaign: `entity (campaign_id, list_id)` references `list (campaign_id, id)`, and so on for every link. One `campaign_id` column on a row serves all of its keys, so an entry's entity and its session must be in the entry's campaign. Every cross-campaign write tried was refused ([`sqlite-constraints.md`](../../design/reference/sqlite-constraints.md), Composite foreign keys that carry the campaign id) (Q10).

This repeats the campaign on every row, where the model records it once and works it out from the parent. The repeated id is a storage device the database holds consistent: a row whose campaign disagrees with its parent's cannot be written. The model stays normalised. It leaks in three ways, each closed:

- a null campaign id: every `campaign_id` is `NOT NULL`;
- foreign keys off: the start-up check (§6);
- a parent made unique by a separate `CREATE UNIQUE INDEX`: every parent declares its `UNIQUE (campaign_id, id)` in its own `CREATE TABLE`.

An entity's parent goes further: `(campaign_id, list_id, parent_id)` references `entity (campaign_id, list_id, id)`, which `entity` declares unique for it, so storage holds that a parent is in the same list. A move takes the subtree along in one database transaction, so this key is deferred to the commit. That a parent is never in a cycle is the write path's, with a recursive query before the write.

A mention sits inside text, so no foreign key can hold that it names an entity of the same campaign. The write path checks it.

## 4. Values

- **Identifiers.** A UUIDv7, made by the server with Python's `uuid.uuid7()` and stored as its 16 bytes in a `BLOB` column with `CHECK (length(id) = 16)`. It sorts in creation order, takes a little over half the space of its text, and is never handed out twice, not after a restore and not after a table rebuild ([`sqlite-values.md`](../../design/reference/sqlite-values.md), A 16-byte identifier as BLOB or TEXT). Python's `sqlite3` cannot bind a `uuid.UUID`; the access layer converts (Q11).
- **The change number** is an `INTEGER PRIMARY KEY`, without AUTOINCREMENT. Changes are never deleted, so the next number is always one past the largest, and a table rebuild cannot lose it; AUTOINCREMENT's high-water mark is lost by a rebuild ([`sqlite-schema-migrations.md`](../../design/reference/sqlite-schema-migrations.md)) (Q8). The single writer makes the order of numbers the order of commits ([`database-commit-order.md`](../../design/reference/database-commit-order.md)).
- **Moments.** UTC text in one form, `YYYY-MM-DDTHH:MM:SS.sssZ`, from the server's clock, with a named `CHECK` that refuses any other form. Text moments sort correctly only in one form ([`sqlite-values.md`](../../design/reference/sqlite-values.md), Moments in SQLite). A moment never orders anything; the change number does (Q2, Q12).
- **Dates.** A session's date is `YYYY-MM-DD`, held the same way; it is the date on the phone that started it.
- **Yes or no.** `INTEGER` with `CHECK (x IN (0, 1))`.
- **Text** is plain text with line breaks. A mention is the token `@[e:<id>]`, with the entity's id in the canonical lower-case hyphenated UUID form. An export turns the token into its target's own link form (Q24). This spelling is the agent's, which the owner left to this page.
- **Python's default datetime adapters**, deprecated since Python 3.12, are not used; the access layer writes the text forms above itself.

STRICT tables accept only `INTEGER`, `REAL`, `TEXT`, `BLOB` and `ANY`, and every `CHECK` has a name, because Alembic's batch mode drops unnamed ones when it rebuilds a table ([`sqlite-schema-migrations.md`](../../design/reference/sqlite-schema-migrations.md), Alembic). Nothing uses `ON DELETE CASCADE` or `INSERT OR REPLACE`, since both delete rows nobody removed ([`sqlite-constraints.md`](../../design/reference/sqlite-constraints.md), Actions and deferral) (Q13).

## 5. One write

Every write goes through one path, which in one database transaction (decision 0006, Q9):

1. begins with `BEGIN IMMEDIATE`, so a read followed by a write cannot fail half-way on another commit ([`python-sqlite-access.md`](../../design/reference/python-sqlite-access.md));
2. inserts the `change` row: its history (the campaign, or null for the notebook's own), the user who made it (null when the notebook itself made it), and the moment;
3. writes each touched thing's current row (insert, update or delete) and its version with the change's number;
4. brings the derived tables in step (§8);
5. commits, and then wakes the open streams (decision 0006's hint).

Nothing else writes a table of record: no trigger, no migration outside its revision, no tool. A migration reshapes the versions as it reshapes the current rows (§7), and is not a change.

Undoing, restoring and bringing back a deleted entity are writes like any other: a new change whose versions bring earlier ones back (model §5).

### What is worked out, and from where

| Worked out (model §3) | From |
|---|---|
| A session's number | the campaign's sessions ordered by `date` and `place`, counted from `first_session_number` |
| The purse's totals | `SUM(amount)` over `transaction_amount`, by coin kind |
| Who wrote an entry | the users of the changes that made its versions |
| When an entity was made and last changed | the moments of the first and latest changes in its versions |
| When a session started | the moment of the change that made its first version |
| The session a change belongs to | the moment, against the sessions' starts |
| The lines of a timeline | consecutive versions of the entity |
| Where an entity is mentioned | the derived `mention` table (§8) |
| Search results | the derived search tables (§8) |

## 6. The machinery

- **SQLAlchemy 2.1 Core and Alembic, synchronous** (Q14). Tables are declared once in SQLAlchemy Core; no ORM is required by this design, no SQLModel, and no async, which buys nothing on SQLite ([`python-sqlite-access.md`](../../design/reference/python-sqlite-access.md), Async: aiosqlite and SQLAlchemy's asyncio extension). FastAPI runs a synchronous route in its thread pool.
- **One engine factory** owns every connection setting, and a test pins each:
  - on every connection: `PRAGMA foreign_keys = ON`, set where it takes effect, since inside an open database transaction it does nothing and says nothing; `journal_mode = WAL`; `synchronous = NORMAL`; a busy timeout;
  - a write engine whose database transactions begin with `BEGIN IMMEDIATE`, and a separate read engine whose don't, so that reads do not queue behind the writer ([`python-sqlite-access.md`](../../design/reference/python-sqlite-access.md));
  - the way to begin with `IMMEDIATE` that works today uses the legacy way Python's `sqlite3` controls database transactions, which SQLAlchemy says Python 3.16 removes; the test that pins it fails when that happens.
- **`synchronous = NORMAL`** (Q19). Under `FULL`, small writes stalled for seconds while any large copy ran; under `NORMAL`, during a one-step backup, none waited more than 0.14 s, on 3.46.1 and on 3.55.0 ([`sqlite-pictures-at-scale.md`](../../design/reference/sqlite-pictures-at-scale.md)). sqlite.org's pragma page: WAL with `NORMAL` "is safe from corruption", and a commit "might roll back following a power loss or system crash"; a crash of the server process loses nothing.
- **A stop that was not clean** (the agent's addition, which the owner agreed to as Q27 on 22 December 2026; §15). Under `NORMAL`, a power loss may roll back commits whose changes the streams already sent, and their numbers would then be handed out again for other changes. So a single-row marker in the database says the server is running. At start-up the server reads it: if it is set, the last run did not stop cleanly and commits may have been lost, so before it serves anything the server writes a new generation (§10), which tells every device to start over; then it sets the marker. A clean stop clears it. The marker's writes use `synchronous = FULL` on the connection that makes them; in WAL mode a `FULL` commit syncs the database's journal, which also makes every earlier `NORMAL` commit durable. That last point is the agent's reading of sqlite.org's description of `synchronous`, unverified until the feature that builds the marker observes it. A power loss then costs devices a reload, never a silently different change under a number they saw.
- **Start-up checks.** The server refuses to start when `PRAGMA foreign_keys` reads 0 on a connection from either engine, or when SQLite is older than 3.55.0, the release uv's managed Python carries today. A development host reaches it with uv 0.13.15 or later and a fresh install of Python 3.15 (an installed Python keeps the SQLite it came with), which the image's feature brings into the project's uv range.
- **The SQLite in the image** (Q18, Q20). The owner: "I see no reason to use older versions than the latest available today". Debian's `python:3.15-slim` carries 3.46.1 and cannot reach the latest; uv's managed Python carries 3.55.0 from uv 0.13.15 and loads extensions ([`sqlite-in-the-image.md`](../../design/reference/sqlite-in-the-image.md)). So the image's final stage becomes `debian:trixie-slim` with uv's managed Python, and development, CI and production run one SQLite, moved by Renovate with uv. If a security fix lags in python-build-standalone, building SQLite in the image is the fallback. This is a feature of its own in Storage and the API, built before the first table.

## 7. Changing the schema

- **Every migration is an Alembic revision written by hand**, never autogenerated alone, and reshapes the current tables and their versions tables together, in one database transaction (model §8, Q14). A whole migration, DDL included, can be one database transaction in SQLite ([`sqlite-schema-migrations.md`](../../design/reference/sqlite-schema-migrations.md), DDL inside a database transaction, user_version and schema_version).
- **Alembic is set up so that a failing revision leaves nothing behind.** Its SQLite defaults left a revision half applied in the observations. One setup was run end to end on SQLite 3.55.0 with SQLAlchemy 2.1 and Alembic 1.20 ([`sqlite-schema-migrations.md`](../../design/reference/sqlite-schema-migrations.md), In combination: SQLAlchemy 2.1, Alembic 1.20.1 and SQLite 3.55.0):
  - the migration engine is the application's engine with one difference: its connections turn foreign keys off when they connect, the one place the pragma takes effect;
  - its `begin` hook sends `BEGIN IMMEDIATE`, so each revision is exactly one database transaction;
  - a hook on each applied revision runs `PRAGMA foreign_key_check` inside that database transaction and raises if it finds a row, which rolls the revision back;
  - a revision that raised at the end, and one that orphaned a row, both left schema, rows and Alembic's version exactly as before.
  
  A test makes a revision fail and checks that nothing changed.
- **A table rebuild** (SQLite's twelve steps, or Alembic's batch mode, which performs them) runs with foreign keys off, recreates the indexes and views it drops, and is gated by the `foreign_key_check` above rather than by the commit. In the end-to-end run, a batch rebuild kept STRICT, every named constraint, the composite foreign key, and an `INTEGER PRIMARY KEY`'s next number; it dropped AUTOINCREMENT, which is one more reason the change number has none (§4). On 3.55.0, adding or dropping a `CHECK` or a `NOT NULL` needs no rebuild; a `UNIQUE` or a foreign key still does ([`sqlite-constraints.md`](../../design/reference/sqlite-constraints.md)).
- **Every constraint has a name**, through a naming convention on SQLAlchemy's metadata.
- **Tests.** Each revision is tested by migrating to just before it, writing chosen rows, current and versions, and migrating one step (pytest-alembic). `alembic check` fails when a declared table and the database disagree, which is the check the milestone's acceptance asks for ("a check catches ... a table that departs from them"). The tests run on the image's SQLite.

## 8. Derived data

Derived tables hold nothing that is not worked out from the tables of record. They have no versions, are kept in step by the write path in the same database transaction, and can be rebuilt from scratch by a command.

- **Text search** (Q17). Only FTS5 ignores accents without an extension, and no SQLite mechanism maps one letter to two, such as ß to ss ([`sqlite-text-search.md`](../../design/reference/sqlite-text-search.md)). So:
  - one normalising function in Python, used for every indexed text and every query: case folded, decomposed (NFKD), combining marks dropped;
  - a `search_document` table holding the normalised current text of each title, summary, entry and transaction, with the thing it comes from;
  - two FTS5 tables over it with `search_document` as their external content: one with the `unicode61` tokenizer, for "starts with" and "a word starts with", and one with `trigram`, for "contains". The mention popup's order ([flow page](2026-12-20-capture-flow.md), section 4) is the union of the three, each row in its best tier. (Agent's note, 25 December 2026: the titles that match what is typed are found in Python for now, by the same order; [Storage](../../design/storage.md), Reading, has why);
  - only current text is indexed. The history keeps every earlier text, so earlier versions are not searched;
  - user input never reaches `MATCH` raw: it is quoted.
- **Mentions.** A `mention` table, one row for each mention token in a current text: the text's thing and the entity named. It answers "Mentioned in", and is rebuilt from the texts.
- **Pictures' smaller sizes**, provisional: made from the original, kept in `picture_content` and named in a derived table; the Pictures milestone decides the sizes.
- **Vectors for search by meaning** (Q22, Q23) live in a separate file beside the database, because their source is an endpoint outside the server that no write may wait on:
  - the file records the model's identity: the endpoint's address, the provider, the model, the prompt format and the dimensions; any difference means every vector is made again ([`semantic-search-embeddings.md`](../../design/reference/semantic-search-embeddings.md));
  - each vector is stored with the hash of the text it came from, so which texts lack a vector is worked out by comparing hashes;
  - vectors are scored by brute force in Python, with numpy; no extension is loaded;
  - the file is not backed up, and losing it costs only making the vectors again;
  - the notebook works fully without it: a search falls back to text search, and says so, when the endpoint does not answer.

  Whether search by meaning is built at all is research issue [#394](https://github.com/pvliesdonk/whatshisname/issues/394)'s, in Finding it again. The owner: "The case for semantic search looks weak though. But worth adding an additional research to finding it again".

## 9. Pictures

The owner asked "when do pictures in the database become unwieldy slow" rather than which is faster (Q15). Measured with 10 to 5,000 phone pictures ([`sqlite-pictures-at-scale.md`](../../design/reference/sqlite-pictures-at-scale.md)):

- reading a picture by id stays flat as the database grows, about 12 ms cold for an original;
- copying the whole database grows with its size, and copying a folder of the same pictures grows the same way: a backup passes 10 seconds at about 500 pictures and a minute at about 2,900, on the disk measured;
- only `VACUUM` in place grows badly, and nothing needs it routinely.

So a picture's bytes are in the database, in `picture_content`, written once and never changed. No column comes after the bytes: `media_type`, and the provisional `width` and `height`, are declared before `data`, because a small column stored after a large value in one row is slow to read (Q30). One copy of the file holds the rows and the pictures in the same snapshot, which files beside it cannot.

## 10. Backups and restores

Decision [0014](../../decisions/0014-backups-and-restores.md) records this section.

- **A backup** is one step of SQLite's online backup API, from a connection opened for it, while the server runs. A step-wise backup restarts on every commit and may never finish under writes; one step copies the moment it starts and lets writers go on ([`sqlite-backup-and-blobs.md`](../../design/reference/sqlite-backup-and-blobs.md)). Q16 allowed this or `VACUUM INTO`; the re-measurement on 3.55.0 chose: with the writer at `synchronous=NORMAL`, small writes never waited more than 0.14 s during a one-step backup, but single writes waited 3 to 7 s during `VACUUM INTO` ([`sqlite-pictures-at-scale.md`](../../design/reference/sqlite-pictures-at-scale.md)).
- **A restore** is a notebook command run with the server stopped. It puts the copy in place, deletes any `-wal` and `-shm` beside it, which would otherwise be replayed over the restored file and mix two databases without an error, writes a new generation (below), and ends every login session (Q5).
- **The generation.** Nothing inside the file tells a restored copy from the original, and a restore hands change numbers out again ([`sqlite-backup-and-blobs.md`](../../design/reference/sqlite-backup-and-blobs.md)). So a single-row table `generation` holds a random 16-byte value, written when the database is made, by every restore, and at a start-up after a stop that was not clean (§6). Decision 0006's "part that changes on restore" of a stream's position is this value; how a position looks is #391's.
- **A restore by hand**, bypassing the command, is not noticed. The README says so.
- The vectors' file is not backed up (§8).
- **Deleted bytes in a copy.** uv's build of SQLite leaves `secure_delete` off, so the bytes of a removed row stay in the file's free pages, and in a backup-API copy, until a `VACUUM`; Debian's build overwrote them ([`sqlite-backup-and-blobs.md`](../../design/reference/sqlite-backup-and-blobs.md)). Nothing here depends on that: the notebook keeps every earlier version on purpose, so nothing a user removes is meant to leave the file, and a login session's id is stored only as a hash. The agent's reading; the owner was not asked.

## 11. Login sessions

A table `login_session`, in the same file, outside the history and without versions (Q5, #279):

- the SHA-256 hash of the login session's id, never the id itself, so a copy of the file cannot log anyone in;
- the user, the name the login service gave, and the moments of the login and of the last use, for the idle and absolute timeouts `login.md` describes;
- login sessions survive a restart of the server, and a restore ends all of them.

A user's first login is a change in the notebook's own history, which makes the `user` row.

## 12. The open questions, as seams

Each of these is left to the milestone the model names, and storage allows either answer.

| Open | What storage gives |
|---|---|
| The children of a deleted entity, and what restoring brings back (Nothing is lost) | Deleting is one change that records a version of every entity it touches; restoring is a new change that brings back the versions that change replaced, children included (Q3) |
| A session started by mistake (Nothing is lost) | A session that nothing names can be taken back by a change after which it no longer exists, as an emptied entry no longer exists; its versions stay. Foreign keys without `CASCADE` refuse to remove a session that an entry, a transaction, a done or a mark held still names, so storage itself holds "nothing names it" (Q4). Nothing is lost builds the screen |
| Whether the export carries the history (Taking it with you) | The versions are typed tables, readable without the app's code |
| Whether a user sees only the campaigns they have a member in (#328) | Every campaign-owned row and every change names its campaign, so one filter covers reads and the history |
| Who wrote what, beyond the member's name | Every change names its user |

## 13. Where this departs from earlier pages

| Page | Says | This page |
|---|---|---|
| Model page, §2 | "the present state of a thing is its latest version and is no second fact" | Still true of the model; storage keeps the current state as a copy so that it can hold the rules (§2) |
| Model page, §5 | One numbering run or one per history left open | One run for the notebook (Q1) |
| Model page, §7 | Layout left to the first feature that stores something | Decided here, for the whole model |
| Model page, §10 | A picture in the database or a file: open | In the database (Q15) |
| Decision 0007 | Three SQLite behaviours not researched; "a write waits for the one before it" | Researched; a write waits up to the busy timeout and then fails ([`python-sqlite-access.md`](../../design/reference/python-sqlite-access.md)) |
| Decision 0006 | "A restore rewinds the numbering ... Nothing is lost settles how" | The generation (§10) |
| Ontology, History | "A change that is about no campaign (a user first seen, a campaign created) belongs to the notebook's own history" | The change that makes a campaign belongs to that campaign's history (Q26); reworded in this pull request |
| Ontology, Open | How a session started by mistake is taken back | Answered (Q4); the line moves to Session, reworded in this pull request |
| Flow page, §8 | "the campaign's making in the notebook's own history" | In the campaign's history (Q26) |
| Product spec, §5 | Mention token `@[e:01HX…]`, exact format the builder's call | `@[e:<canonical UUID>]` |
| `login_sessions.py` | Login sessions in memory, lost on restart | A table (§11), built by #279 |

## 14. What it means for the roadmap

The agent's proposal, for the roadmap's consequence and for refining Storage and the API (#392):

- **#390 no longer blocks** the refinements of Capture at the table, Nothing is lost, Finding it again, Pictures and The purse; #391 still blocks those it names, and now has this page to start from.
- **Storage and the API's features** for storage, each one behaviour: the image on uv's managed Python (§6); the engine factory, the start-up checks and the write path with the `change` table (§5, §6); the migration environment and its tests (§7); the versions-table check (§2); backup and restore commands with the generation (§10); login sessions in the database (§11, #279); the derived-table rebuild command (§8). Each product milestone then adds its own tables by following this page.
- **Finding it again** gains research issue #394, which blocks its refinement.
- **The threat model** grows when each part is built: the login session table, pictures in the database, and the vectors' endpoint, which is a trust boundary of its own.
- **Decision records**, added once the owner approved the verdict: [0009](../../decisions/0009-current-and-versions-tables.md) (the layout), [0010](../../decisions/0010-identifiers-and-moments.md) (identifiers and moments), [0011](../../decisions/0011-database-access.md) (database access), [0012](../../decisions/0012-pictures-in-the-database.md) (pictures), [0013](../../decisions/0013-sqlite-from-uv-python.md) (the image's SQLite) and [0014](../../decisions/0014-backups-and-restores.md) (backups, restores and the generation).

## 15. What the agent filled in without asking

- `is_present` on `mark` (§2).
- The partial unique indexes on `mark_held` and `entry`, and the deferred same-list key on `entity` (§2, §3). No observation ran a deferred composite key through a move of a subtree; the feature that builds moving verifies it.
- The mention token's spelling (§4).
- The table and column names throughout.
- The hash of a login session's id being SHA-256 (§11).
- A derived-table rebuild command (§8).
- `UNIQUE (number, campaign_id)` on `change`, `UNIQUE (campaign_id, list_id, id)` on `entity`, and `campaign_version`'s key to its change through the campaign's own id (§2, §3). Claude's review of the pull request found that the keys could not be declared without them.
- Reordering the sessions of one date through a free place, since SQLite's `UNIQUE` cannot be deferred (§2).
- The marker for a stop that was not clean, its `FULL` writes, and the new generation it triggers (§6, §10). The owner agreed to it afterwards, as Q27, on 22 December 2026.
