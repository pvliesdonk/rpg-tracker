# 0002. The repository root is the Python project; the client lives in `client/`

- Status: Accepted
- Date: 13 December 2026
- Decided by: proposed by the designing agent as a designer's call in the foundation design (`docs/superpowers/specs/2026-12-13-repo-foundation-design.md`, section 6), accepted by the owner when he approved the design

## Context

The repository holds two programs in two languages (decision [0001](0001-stack.md)) and its own tooling: hooks, checkers and scripts written in Python and run through `uv`. Each needs a place, and the choice is hard to undo once paths appear in CI, in `AGENTS.md`, in coverage reports and in habits.

## Options considered

- **The root is the Python project, the client in `client/`.** The repository's tooling and the server share one `pyproject.toml`, one environment and one lockfile.
- **Symmetric `server/` and `client/`.** Neither side sits at the root. The design rejected it because the repository's own tooling would then need a third place, with its own Python project or a borrowed one.

## Decision

The design's words: "the repository root is the Python project (`pyproject.toml`, `src/`, `tests/`, `scripts/`), and the client lives in `client/` with its own package manifest." Its reason: "the repository's own tooling (hooks, checkers, the references test) is Python run through `uv` from the root, and a symmetric `server/` plus `client/` layout would need a third place for it."

Also in section 6, and decided with it:

- names: repository, Python package and image are `rpg-tracker` and `rpg_tracker`; "Party notebook" is the name users see, and can change;
- documents: `docs/design/` describes the system as built, `docs/decisions/` holds these records, `docs/superpowers/specs/` holds the working specs.

## Consequences

- Every gate runs from the root through `make`, with one target per side; the client's targets change into `client/` first.
- Tools at the root must be told to leave the client alone where it matters, and the client's tools to stay inside `client/`. Examples on `main`: mypy skips what git ignores, so a Python file in the client's build output is not read; Vitest writes its coverage report with paths from the root (`client/src/...`), so that the changed-line check at the root can find them.
- The server is under `src/rpg_tracker/`, its tests under `tests/`, and the client's tests next to its code or under `client/tests/`. A newcomer looking for "the server" finds a Python project at the root rather than a `server/` directory; `README.md` and `docs/design/architecture.md` say where each side is.
