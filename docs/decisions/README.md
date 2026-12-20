# Decision records

One file per decision that shapes the system and would be costly to reverse, numbered in the order they were taken: `NNNN-short-title.md`.

What a record decided stays as it was accepted. A decision that is reversed or replaced gets a new record that supersedes the old one, and the old one's status names it.

A record's wording may be corrected after it is accepted, so that it says what was decided more exactly, or in the terms of the [ontology](../design/ontology.md). Most records are drafted by an agent from what the owner said, and such a draft can carry a decision and miss its nuances. Each correction needs the owner's approval. It adds a `Reworded` line under the record's status, with the date, what changed and where the owner approved it; git keeps the earlier wording.

Each record has the same sections: status, context, the options that were considered, the decision, and its consequences. Where a line rests on what the owner said, it quotes the source; everything else is the reasoning of whoever wrote the record, and says so.

| Record | Decision | Status |
|---|---|---|
| [0001](0001-stack.md) | A FastAPI server and a SvelteKit single-page client, in one image | Accepted |
| [0002](0002-repository-layout.md) | The repository root is the Python project; the client lives in `client/` | Accepted |
| [0003](0003-single-server-process.md) | The notebook runs as one server process | Accepted |
| [0004](0004-claude-commands-unisolated.md) | Claude's commands in CI run without the env scrub or the sandbox | Accepted |
| [0005](0005-own-login.md) | The notebook logs its users in itself, with OpenID Connect, and keeps its own login session | Accepted |
| [0006](0006-one-change-log.md) | Every write is recorded once, in a history the live-update stream tails | Accepted |
| [0007](0007-sqlite.md) | The notebook keeps its data in SQLite, in one file | Accepted |
| [0008](0008-material-look.md) | The client's look is Material 3, built on m3-svelte, in the phone's own typeface | Accepted |
