# Review instructions

Claude Code's `/code-review` reads this file from `main` when it reviews a pull request here. It adds to the rules in `AGENTS.md` and repeats none of them.

## Leave out

- What a gate of `make check` fails on: formatting, a lint finding, a type error, a test without a size, coverage below a floor. CI reports those on the pull request.
- Files that are generated or copied: `uv.lock`, `client/package-lock.json`, `tests/support/size_guard.py` and `prototype/`.
- The wording of documentation and of instructions, unless a sentence is false of the code or contradicts another sentence.

## Weigh more

No gate checks these rules of `AGENTS.md` yet, so only a review catches a break. Grade a break of one as important:

- An item the change leaves out that carries no issue number.
- A source file without the two licence header lines.
- Code under `src/rpg_tracker/domain/` or `client/src/lib/domain/` that imports from outside the domain.
- A text a user reads that does not come from `client/messages/en.json`.
- A test that does something its checks cannot see: the blind spots are listed in the Testing section of `AGENTS.md`.

## Check as well

- A test that would still pass if the behaviour its name states were broken.

## Minor findings

Report at most three findings graded as a nit.
