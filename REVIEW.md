# Review instructions

Claude Code's `/code-review` reads this file from `main` when it reviews a pull request here. It adds to the rules in `AGENTS.md`; the rules for the review's verdict are in the Review section there.

## Do not repeat CI

Run no test, build or gate. CI has run them on the commit under review, and a second run gives the same result.

## Leave out

- What a gate of `make check` fails on: formatting, a lint finding, a type error, a test without a size, coverage below a floor. CI reports those on the pull request.
- Files that are generated or copied: `uv.lock`, `client/package-lock.json`, `tests/support/size_guard.py` and `prototype/`.
- The wording of documentation and of instructions, unless a sentence is false of the code or contradicts another sentence.

## Weigh more

No gate checks these rules of `AGENTS.md` yet, so only a review catches a break. Grade a break of one as important:

- An item that the change, its description or a comment leaves for later, without the number of an issue that tracks it written where the item is listed.
- A finding the description calls justified: weigh the argument for it under "What this pull request deliberately does not do", and report the finding when that argument is missing, is a bare "justified", or does not convince you. Such a finding needs no issue.
- A source file without the two licence header lines.
- A text a user reads that does not come from `client/messages/en.json`.
- A test that does something its checks cannot see: the blind spots are listed in the Testing section of `AGENTS.md`.

## Check as well

- A test that would still pass if the behaviour its name states were broken.

## Minor findings

Report a finding graded as a nit only when it is worth a change in this pull request or an issue of its own. Leave out one that is worth neither.
