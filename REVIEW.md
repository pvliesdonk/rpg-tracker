# Review instructions

<!-- DOMAIN-REVIEW-START -->
## Tests

Report a `small` client test that does something its guard cannot see:
the guards list those cases in their own comments
(`client/tests/support/small-guard.ts`, `client/tests/support/no-warnings.ts`;
#53, #54, #55).

## Source files

Report a source file without the two header lines `AGENTS.md` names under
Conventions; no gate checks them.

## Leave out

Files that are generated or copied unchanged: `uv.lock`,
`client/package-lock.json`, the test-practice plugin's assets in
`tests/support/` and `prototype/`.

## Verdict

The workflows `claude-code-review.yml` and `claude.yml` write Claude's
comment on a pull request by these rules.

- Run no test, build or gate: CI has run them, and a second run gives the
  same result. Read CI's result for the commit you review: the run of the
  workflow `CI` on that commit, the latest one that was not cancelled. Runs
  of other workflows do not count.
- Report a finding only when it is worth a change in this pull request or
  an issue of its own, and say which: "fix here", or "fix here or track in
  an issue". Leave out what is worth neither. "Worth considering in a
  follow-up" is not a finding.
- An item that the change, its description or a comment leaves for later is
  left out unless an issue tracks it and the issue's number stands where the
  item is listed. Report every one that is not. A finding the description
  declines with its reason, in its section on what the pull request
  deliberately does not do, is not left for later: report it again only when
  the reason does not convince you.
- Open the report with the commit you reviewed and one of two verdicts:
  - `Ready to merge`: that CI run succeeded, the review posted no finding,
    and nothing is left out without an issue. A finding declined with a
    reason that convinces you is not left out.
  - `Actions required`: followed by the actions as a numbered list, each
    with its place (`file:line`) and what to do. Every finding posted on a
    line is an action, and so is a CI run that failed, has not finished or
    does not exist.
<!-- DOMAIN-REVIEW-END -->

## Don't reproduce CI

CI already enforces the full gate: Ruff, ESLint and Prettier (lint and
format), mypy and `svelte-check`, the pytest and Vitest suites with their
coverage floors, the boundary checks, the API contract, the client build,
the browser tests, the reference pages, the Renovate settings, the
dependency audits, the secret scan and SonarQube Cloud's quality gate. Do
**not** report findings those checks already cover, and do **not** re-run
them. When you need a check's result, read it from CI with the CI tools
your workflow gives you instead of running it yourself.

## Focus

Report correctness bugs, security issues, regressions introduced by this
diff, and breaks of the rules in this file. Behavior claims need a `file:line` citation in the source, not an
inference from naming.
