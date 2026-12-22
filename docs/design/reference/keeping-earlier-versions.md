---
type: Reference
title: "Keeping every earlier version of a row: temporal tables, history tables and version logs"
description: How the temporal-database literature, SQL:2011, four database engines and five versioning tools keep the earlier versions of rows; what each layout stores twice, how one transaction's versions are grouped, what a schema change does to history, and how changes are read in commit order.
subject_version: "Snodgrass 1999; consensus glossary 1998; Kulkarni and Michels 2012 (SQL:2011); Fowler 2005; Darwen's slides 2004; sqlite.org at SQLite 3.55.0; Python 3.14.9 with SQLite 3.54.1 and Python 3.15.2 with SQLite 3.53.1; PostgreSQL 19; SQL Server docs (view sql-server-ver17) and MariaDB docs of 19 December 2026; Hibernate ORM 7.4.18.Final; django-reversion 6.3.0; PaperTrail README on master (latest release 17); SQLAlchemy-Continuum 1.3.6; Datomic docs, build 6ae997fb"
valid_for: "SQLite 3.x; PostgreSQL 19; Hibernate ORM 7.x; django-reversion 6.x; PaperTrail 17; SQLAlchemy-Continuum 1.3.x; the other pages as of December 2026 (re-read on review)"
generated:
  by: process:researching-references
  at: 2026-12-19T20:15:00+01:00
stale_after: 2027-06-19T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-19T20:25:00+01:00
status: stable
sources:
  - id: snodgrass
    title: Snodgrass, "Developing Time-Oriented Database Applications in SQL" (Morgan Kaufmann, 1999/2000)
    resource: https://www2.cs.arizona.edu/~rts/tdbbook.pdf
    accessed: 2026-12-19
  - id: glossary
    title: Jensen, Dyreson et al., "The Consensus Glossary of Temporal Database Concepts - February 1998 Version" (LNCS 1399)
    resource: https://www2.cs.arizona.edu/~rts/pubs/LNCS1399.pdf
    accessed: 2026-12-19
  - id: sql2011
    title: Kulkarni and Michels, "Temporal features in SQL:2011", SIGMOD Record 41(3), 2012
    resource: https://sigmodrecord.org/publications/sigmodRecord/1209/pdfs/07.industry.kulkarni.pdf
    accessed: 2026-12-19
  - id: fowler-time
    title: Martin Fowler, "Temporal Patterns" (2005, marked as draft)
    resource: https://martinfowler.com/eaaDev/timeNarrative.html
    accessed: 2026-12-19
  - id: darwen-slides
    title: Hugh Darwen, "Temporal Data and The Relational Model", lecture slides with notes (University of Warwick, 2004)
    resource: https://www.dcs.warwick.ac.uk/~hugh/TTM/TemporalData.Warwick.pdf
    accessed: 2026-12-19
  - id: sqlite-session
    title: SQLite, "The Session Extension"
    resource: https://www.sqlite.org/sessionintro.html
    accessed: 2026-12-19
  - id: sqlite-preupdate
    title: SQLite, "The pre-update hook"
    resource: https://www.sqlite.org/c3ref/preupdate_blobwrite.html
    accessed: 2026-12-19
  - id: sqlite-trigger
    title: SQLite, "CREATE TRIGGER"
    resource: https://www.sqlite.org/lang_createtrigger.html
    accessed: 2026-12-19
  - id: sqlite-omitted
    title: SQLite, "SQL Features That SQLite Does Not Implement"
    resource: https://www.sqlite.org/omitted.html
    accessed: 2026-12-19
  - id: pg-temporal
    title: PostgreSQL 19, "5.7. Temporal Tables"
    resource: https://www.postgresql.org/docs/current/ddl-temporal-tables.html
    accessed: 2026-12-19
  - id: mssql-overview
    title: Microsoft Learn, SQL Server, "Temporal Tables"
    resource: https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/overview?view=sql-server-ver17
    accessed: 2026-12-19
  - id: mssql-schema
    title: Microsoft Learn, SQL Server, "Change the Schema of a System-Versioned Temporal Table"
    resource: https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/change-schema?view=sql-server-ver17
    accessed: 2026-12-19
  - id: mariadb-sysver
    title: MariaDB Documentation, "System-Versioned Tables"
    resource: https://mariadb.com/docs/server/reference/sql-structure/temporal-tables/system-versioned-tables
    accessed: 2026-12-19
  - id: envers
    title: Hibernate ORM User Guide 7.4.18.Final, chapter 25 (Envers)
    resource: https://docs.hibernate.org/orm/current/userguide/html_single/#envers
    accessed: 2026-12-19
  - id: reversion-api
    title: django-reversion 6.3.0 documentation, "django-reversion API"
    resource: https://django-reversion.readthedocs.io/en/latest/api.html
    accessed: 2026-12-19
  - id: reversion-problems
    title: django-reversion 6.3.0 documentation, "Common problems"
    resource: https://django-reversion.readthedocs.io/en/latest/common-problems.html
    accessed: 2026-12-19
  - id: papertrail
    title: PaperTrail, README on master
    resource: https://github.com/paper-trail-gem/paper_trail/blob/master/README.md
    accessed: 2026-12-19
  - id: ptat
    title: paper_trail-association_tracking, README on master
    resource: https://github.com/westonganger/paper_trail-association_tracking
    accessed: 2026-12-19
  - id: continuum-schema
    title: SQLAlchemy-Continuum 1.3.6 documentation, "Continuum Schema"
    resource: https://sqlalchemy-continuum.readthedocs.io/en/latest/schema.html
    accessed: 2026-12-19
  - id: continuum-alembic
    title: SQLAlchemy-Continuum 1.3.6 documentation, "Alembic migrations"
    resource: https://sqlalchemy-continuum.readthedocs.io/en/latest/alembic.html
    accessed: 2026-12-19
  - id: datomic-txdata
    title: Datomic documentation, "Transaction Data"
    resource: https://docs.datomic.com/transactions/transaction-data-reference.html
    accessed: 2026-12-19
  - id: datomic-filters
    title: Datomic documentation, "Database Filters"
    resource: https://docs.datomic.com/reference/filters.html
    accessed: 2026-12-19
  - id: datomic-log
    title: Datomic documentation, "Log API"
    resource: https://docs.datomic.com/reference/log.html
    accessed: 2026-12-19
  - id: datomic-schema
    title: Datomic documentation, "Changing Schema"
    resource: https://docs.datomic.com/schema/schema-change.html
    accessed: 2026-12-19
---

# Keeping every earlier version of a row: temporal tables, history tables and version logs

How the temporal-database literature, the SQL standard, database engines
and versioning tools keep the earlier versions of rows, and what each
layout stores more than once. Read it before designing how domain data is
stored. Quotes are from the authors' own pages and keep their spelling;
what they mean for this notebook is in research issue #310, not here.

## Scope

- Covers: valid time and transaction time; the named table layouts and
  what each repeats; what SQLite, Python's `sqlite3` and PostgreSQL 19
  ship, with SQL Server and MariaDB as layouts; how five versioning tools
  group the versions of one transaction; schema change with history;
  reading changes in commit order.
- Does not cover: event sourcing, the outbox, audit logging, Replicache,
  Rails broadcasts, Electric and django-simple-history, which are in
  [change-history-and-live-update-patterns.md](change-history-and-live-update-patterns.md);
  SQLite's single writer, AUTOINCREMENT, backups, Python's transaction
  control and PostgreSQL sequences and NOTIFY, which are in
  [database-commit-order.md](database-commit-order.md).
- Depended on by: no code yet; informs research issue #310 and the design
  of the first feature that stores data.

## Claims

### Valid time and transaction time

- Snodgrass defines "Valid time: when a fact was true in the modeled
  reality" and "Transaction time: when a fact was stored in the database",
  and calls the two "orthogonal". [source: snodgrass] (ch. 1, p. 4)
- The 1998 consensus glossary defines transaction time as "the time when
  the fact is current in the database and may be retrieved". Such times
  "are consistent with the serialization order of the transactions" and
  "may be implemented using transaction commit times".
  [source: glossary] (§3.2)
- SQL:2011 has its own names: "transaction time support is provided by
  system-versioned tables, which in turn contain the system-time period,
  and valid time support is provided by tables containing an
  application-time period". [source: sql2011] (§2.1)
- In a system-versioned table an UPDATE "first inserts a copy of the old
  row with its system-time period end time set to the transaction
  timestamp", a DELETE only sets the end time, and users cannot change
  historical rows. [source: sql2011] (§2.3)
- Fowler renames the two: "What I call actual time he calls valid time,
  what I call record time he calls transaction time", where "he" is
  Snodgrass. [source: fowler-time] (Other Readings)
- Darwen's slides use a fourth pair of names, stated time and logged time,
  for the same two dimensions. [source: darwen-slides] (slides 54-55)
- Beyond the names, the sources disagree on whether transaction time is a
  moment or a period. Snodgrass's short definition and Fowler's record
  time ("the time we knew about it") name a moment; the glossary and the
  SQL:2011 paper ("the time period during which a row is committed to or
  recorded in the database") name a period.
  [source: snodgrass] [source: fowler-time] [source: glossary]
  [source: sql2011]

### The named layouts and what each repeats

- Snodgrass's tracking log "captures the sequence of modifications that
  have been applied to a single table" and "can contain before-images (the
  row before the indicated change occurred), after-images, or a
  combination of both". With a column for the operation it is called a
  backlog. [source: snodgrass] (ch. 8 overview, p. 219; §8.5, p. 233)
- Before-image log: the log holds the old values and "the current values
  can be found in the monitored table". Without an INSERT trigger,
  reconstruction must assume that "the table was originally constituted
  with insertions, and thereafter the only changes were updates and
  deletions". [source: snodgrass] (§8.1, pp. 221-222; §8.4, p. 230)
- After-image log: "If after-images are used in the tracking log, then the
  monitored table itself is superfluous." The monitored table "is simply a
  cached version of the reconstruction as of now" and could be a view, "at
  the expense of more expensive retrieval of that information".
  [source: snodgrass] (§8.6, pp. 235-239)
- A period-stamped state table "associates with each row the period of
  time that row was present in the monitored table". It is "somewhat
  redundant, in two senses": it contains every row of the monitored table,
  with a stop date of forever, and many other stop dates are paired with
  an identical start date.
  [source: snodgrass] (ch. 9 overview, p. 253; §9.2.1, pp. 256-257)
- He gives two variants of the state table: one defines the monitored
  table as a view on it (§9.2.2, p. 257). The other splits it into a
  current store, which is the monitored table with a start date added, and
  an archival store (§9.4.1, p. 263), "at the expense of requiring more
  effort to express some queries" (§9.4). [source: snodgrass]
- His advice on choosing: "If space is at a premium, maintaining an
  instant-stamped tracking log (specifically, the after-image organization)
  with triggers is the way to go." The period-stamped table is for when
  "sequenced queries or sequenced integrity constraints are important".
  [source: snodgrass] (ch. 9 introduction, p. 253)
- On when to split, Snodgrass says temporal partitioning "should be one of
  the last considerations in physical design", and that tables are
  decomposed until all attributes of a table have the same temporal
  support. [source: snodgrass] (§11.1, p. 344; §11.3, p. 362; read in part)
- Darwen's slides keep the current state in a "since" relvar and history in
  "during" relvars that carry an interval, one relvar for each property
  that varies independently ("vertical decomposition"), each in sixth
  normal form. [source: darwen-slides] (slides 25-29)
- They call the split between the two "horizontal decomposition": "Keep
  S_SINCE for current state. Use S_DURING, S_NAME_DURING, S_STATUS_DURING
  and S_CITY_DURING for history only." Keeping the current state in the
  "during" relvars is "a choice of evils", and "We reject any notion of a
  special marker, NOW, as an interval bound."
  [source: darwen-slides] (slides 30-31)
- For logged time the slides propose a separate log relvar, with the
  relvar's attributes "and a third one, for logged times". Slide 2 warns:
  "Caveat: not about technology available anywhere today!"
  [source: darwen-slides] (slides 2, 54-55)
- That the book by Date, Darwen and Lorentzos says what the slides say.
  [unverified] Only Darwen's own summary slides were read; the book's
  chapters on database design and on stated and logged times would verify
  it.
- The two authors disagree on where the split belongs. Snodgrass places it
  in physical design (above); Darwen's slides present it under "Database
  Design" as relvars of different types, where "the current state tuples
  are not of exactly the same type as the historical ones".
  [source: snodgrass] [source: darwen-slides] (slides 26-31)
- No source read calls a current table beside a history table a
  denormalisation, and the words "normal form" and "denormal" do not occur
  in Snodgrass's book. [unverified] Found by a search of the extracted
  text; several chapters were not read, and reading them would verify it.

### What the engines ship

- No SQLite page read describes temporal or system-versioned tables: the
  keyword index and the keyword list have no entry, and the page of omitted
  features does not list them. [unverified] The absence is inferred from
  the missing syntax; a statement by the SQLite project would settle it.
- SQLite's session extension records changes to tables in a changeset. It
  is disabled by default, "only works with tables that have a declared
  PRIMARY KEY", and keeps the net change, not every version: "if a row is
  updated multiple times within the same session, all updates are
  coalesced into a single update". [source: sqlite-session] (§1, §2.3)
- The pre-update hook is "only available if SQLite is compiled using the
  SQLITE_ENABLE_PREUPDATE_HOOK compile-time option". Its callback "is
  invoked prior to each INSERT, UPDATE, and DELETE operation on a database
  table" and can read the row's old values. [source: sqlite-preupdate]
- "At this time SQLite supports only FOR EACH ROW triggers, not FOR EACH
  STATEMENT triggers." A trigger reads the row as `OLD.column-name` and
  `NEW.column-name`. [source: sqlite-trigger]
- "INSTEAD OF triggers work only on views." With an INSTEAD OF INSERT
  trigger on a view, "No actual insert occurs" and the trigger's
  statements run instead. [source: sqlite-trigger]
- So a view of the current rows over a table of versions can take writes
  in SQLite. A view with INSTEAD OF triggers took INSERT, UPDATE and DELETE,
  each trigger inserting a version; the view itself can be neither indexed
  nor the parent of a foreign key.
  [observed: the INSTEAD OF scripts of [sqlite-constraints.md](sqlite-constraints.md), python:3.15-slim with SQLite 3.46.1, 21 December 2026]
- Python's `sqlite3` exposes neither the session extension nor the
  pre-update hook. `dir(sqlite3.Connection)` shows no session, preupdate or
  hook member on Python 3.14.9 (SQLite 3.54.1, whose `PRAGMA
  compile_options` list both features) or on Python 3.15.2 (SQLite 3.53.1,
  whose options list neither).
  [observed: dir(Connection), PRAGMA compile_options; Python 3.14.9, 3.15.2]
- The third-party `apsw` module exposes sessions and the pre-update hook.
  [unverified] From memory; the apsw documentation would verify it.
- "PostgreSQL does not currently support system time, but it could be
  emulated using triggers, and there are external extensions that provide
  such functionality." [source: pg-temporal] (§5.7.2)
- SQL Server: "System-versioning for a table is implemented as a pair of
  tables: a current table, and a history table." The history table
  "contains each previous value (the old version) for each row, if any".
  [source: mssql-overview]
- MariaDB keeps history in the same table by default: "In current rows,
  row_end holds the maximum TIMESTAMP value." [source: mariadb-sysver]
- The engines disagree on the layout. SQL Server uses a pair of tables and
  MariaDB one; in the SQL:2011 paper "a row in a system-versioned table"
  is a "current system row" or "a historical system row".
  [source: mssql-overview] [source: mariadb-sysver] [source: sql2011] (§2.3)

### Grouping the versions of one user action

- Envers adds a table per audited entity, "entity_table_AUD, which stores
  the historical data, whenever you commit a transaction". Its primary key
  is the entity's id with the revision number.
  [source: envers] (§25.1, §25.20)
- Envers keeps one global revision row for each transaction: "A row is
  inserted into this table on each new revision, that is, on each commit of
  a transaction, which changes audited data." By default it holds an id and
  a timestamp; a custom revision entity can add more, "such as who made a
  change or the IP address from which the request came".
  [source: envers] (§25.20, §25.5.2)
- Envers names what its layout repeats: "The current entity data is stored
  in the original table and in the audit table. This is a duplication of
  data". [source: envers] (§25.20)
- An Envers deletion is a row that "will only contain the id of the entity
  and no data (all fields NULL)" unless `store_data_at_delete` is set.
  [source: envers] (§25.20, §25.2)
- django-reversion groups in the same way: "All versions in a revision
  block are associated with a single reversion.models.Revision." The
  revision holds `date_created`, `user` and a comment; each version is a
  serialised copy of the instance in one generic table.
  [source: reversion-api]
- A SQLAlchemy-Continuum version table's primary key is the parent's key
  with `transaction_id`; it also has `operation_type` and
  `end_transaction_id`: "If this is the current version record then this
  field is null." The transaction table "only contains two fields by
  default: id and issued_at". [source: continuum-schema]
- Datomic makes each transaction an entity: "By default, this entity has
  one attribute, :db/txInstant", and "every datom in a transaction refers
  to the transaction entity through its :tx". More attributes can record
  "the user who caused it to execute".
  [source: datomic-txdata] (Reified Transactions)
- Datomic's as-of, since and history are filters on one database. Without
  a filter it "sees only the present", and queries about now "pay no
  penalty for history, no matter how much history is stored in the
  system". [source: datomic-filters]
- PaperTrail differs on which image it keeps: it "stores the pre-change
  version of the model" in one `versions` table and "does not waste space
  storing a version of the object as it currently stands".
  [source: papertrail] (§1.c)
- PaperTrail puts who and when on every version row, in `whodunnit` and
  `created_at`, with an `event` column for create, update or destroy.
  [source: papertrail]
- A separate gem adds grouping: "The `transaction_id` is a unique id for
  version records created in the same transaction." [source: ptat]
- PaperTrail itself has no such grouping. [unverified] Its README does not
  contain `transaction_id`; the gem's schema would verify it.

### Changing the schema when history exists

- The glossary separates schema evolution, where "No support for previous
  schemas is required", from schema versioning, which "requires that a
  history of changes be maintained to enable the retention of past schema
  definitions". [source: glossary] (§3.23-3.24)
- MariaDB's page says "SQL:2011 does not allow ALTER TABLE on
  system-versioned tables". [source: mariadb-sysver]
- That the standard says so. [unverified] ISO/IEC 9075-2:2011 was not
  read, and the Kulkarni and Michels paper does not mention ALTER TABLE;
  the standard's text would verify it.
- MariaDB refuses ALTER TABLE on such a table by default. With
  `system_versioning_alter_history` set to KEEP, "ALTER TABLE will be
  allowed, but the history will become incorrect". [source: mariadb-sysver]
- SQL Server takes the other course: "The Database Engine propagates the
  schema change to the history table, depending on the type of change."
  [source: mssql-schema]
- That `DROP COLUMN` on a SQL Server temporal table also removes the
  column's past values from the history table. [unverified] Inferred from
  "propagates"; the page does not say it, and a test would verify it.
- SQLite supports "Only the RENAME TABLE, ADD COLUMN, RENAME COLUMN, and
  DROP COLUMN variants of the ALTER TABLE command". [source: sqlite-omitted]
- django-reversion: "the migrations are not applied to the stored JSON
  data. Therefore it can happen that an old version can no longer be
  restored." [source: reversion-problems] (Incompatible version data)
- Continuum: "Each time you make changes to database structure you should
  also change the associated history tables." [source: continuum-alembic]
- Datomic reads the past through today's schema: "a database value
  utilizes the single schema associated with its current basis. Thus
  traveling back in time does not take the working schema back in time".
  [source: datomic-schema]
- Across these sources, tools that keep versions in typed columns read
  them through the current schema and none keeps past schemas, while
  serialised versions keep the old shape and may fail to load.
  [unverified] This page's comparison of the claims above, not a statement
  in any source; a test of each tool would verify it.

### Reading everything after a position, and commit order

- Snodgrass warns that a timestamp on a version is not the commit order:
  "Because the commit time is not stored in the tracking log, the
  reconstruction algorithm must approximate this time". His remedy: "We
  add a transaction identifier to the tracking log to make this
  distinction." [source: snodgrass] (§8.8, pp. 243-244)
- "SQL:2011 leaves it up to SQL-implementations to pick an appropriate
  value for the transaction timestamp of a transaction", but requires it
  "to remain fixed during the entire transaction".
  [source: sql2011] (§2.3, footnote 3)
- SQL Server stamps the begin time: "all rows inserted within a single
  transaction have the same UTC time recorded in the column corresponding
  to the start of the SYSTEM_TIME period". [source: mssql-overview]
- MariaDB says of its timestamps: "A point in time when a row was inserted
  or deleted does not necessarily mean that a change became visible at the
  same moment." Its transaction-precise history stores "not timestamps,
  but transaction identifier per row".
  [source: mariadb-sysver] (Transaction-Precise History in InnoDB)
- So the engines disagree on the stamp: the transaction's begin time (SQL
  Server), the current timestamp or a transaction identifier (MariaDB), or
  the implementation's choice (SQL:2011).
  [source: mssql-overview] [source: mariadb-sysver] [source: sql2011]
- "Datomic's database log is a recording of all transaction data in
  historic order, organized for efficient access by transaction." Its
  `tx-range` takes a start that is inclusive and an end that is exclusive.
  [source: datomic-log]
- Datomic on which to read: what happened in a span of time "can be
  answered directly from the log, which is a time index. Answering the
  same question via as-of and since would require a filtering scan of the
  entire database." [source: datomic-filters] (Filter or Log?)
- Envers by default does not track which entity types a revision changed:
  "This implies the necessity to query all tables storing audited data in
  order to retrieve changes made during the specified revision." An
  optional `REVCHANGES` table lists the entity names changed in each
  revision. [source: envers] (§25.6)
- That Envers revision numbers follow commit order when several writers
  run at once. [unverified] The guide says only "on each commit of a
  transaction" and that the number "should always be increasing"; the
  Envers source or a test would verify it.

## Where this project departs from the subject

Nothing is built yet.

## Not covered

- Cut for size: Fowler's Audit Log and other temporal patterns;
  bitemporal tables; SQL:2011's period columns and query syntax; the
  end-of-time marker; Darwen's packed form; SQLite's update hook and
  undo/redo recipe; PostgreSQL's application time; SQL Server's
  zero-duration rows and read-only history table; MariaDB's
  `transaction_registry` and history partitions; revert and undelete
  calls; how django-reversion records a delete; Envers's and Continuum's
  strategies and range queries; Datomic's serialised writes; bulk
  operations that bypass ORM events.
- Not said by the sources read: reading all changes after a position
  (SQL:2011, Fowler, Darwen's slides, django-reversion, PaperTrail); a
  restore call or schema change in Envers.
- Performance and storage measurements: none collected.
- Oracle Flashback, Db2, XTDB, Dolt, PostgreSQL extensions, anchor
  modelling and Data Vault: not opened. The ISO standard: not free.
