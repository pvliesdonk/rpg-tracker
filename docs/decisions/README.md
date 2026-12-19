# Decision records

One file per decision that shapes the system and would be costly to reverse, numbered in the order they were taken: `NNNN-short-title.md`. A record is not edited once accepted, except to change its status; a decision that is reversed gets a new record that supersedes the old one, and the old one's status names it.

Each record has the same sections: status, context, the options that were considered, the decision, and its consequences. Where a line rests on what the owner said, it quotes the source; everything else is the reasoning of whoever wrote the record, and says so.

| Record | Decision | Status |
|---|---|---|
| [0001](0001-stack.md) | A FastAPI server and a SvelteKit single-page client, in one image | Accepted |
| [0002](0002-repository-layout.md) | The repository root is the Python project; the client lives in `client/` | Accepted |
| [0003](0003-single-server-process.md) | The notebook runs as one server process | Accepted; two of its lines are read as [0007](0007-sqlite.md) says |
| [0004](0004-claude-commands-unisolated.md) | Claude's commands in CI run without the env scrub or the sandbox | Accepted |
| [0005](0005-own-login.md) | The notebook logs people in itself, with OpenID Connect, and keeps its own session | Accepted |
| [0006](0006-one-change-log.md) | Every write is recorded once, in a change log the live-update stream tails | Accepted |
| [0007](0007-sqlite.md) | The notebook keeps its data in SQLite, in one file | Accepted |
