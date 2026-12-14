# Review instructions

<!-- DOMAIN-REVIEW-START -->
## Tests

For a diff that adds or changes a test, fixture or conftest, report each
departure from the `writing-tests` skill as a written-rule violation,
citing the rule's section: a condition tested above the lowest level that
observes it or repeated at a higher level, a test larger than its behaviour
needs, another unit's private attributes asserted on or a unit's own
helpers patched, a fake defined inside one test file, a `time.sleep` or a
wall-clock assertion, a parametrized case that repeats another's branch, or
a bug fix without a regression test. Report a `small` client test that does
something its guard cannot see (#53, #54, #55) the same way.

## Source files

Report a new source file without the two header lines `AGENTS.md` names
under Conventions; no gate checks them.

## Verdict

The workflows `claude-code-review.yml` and `claude.yml` write Claude's
comment on a pull request by these rules.

- Run no build, no gate and not the test suite: CI has run them, and a
  second run gives the same result (one targeted command to confirm a
  finding is allowed, as "Investigate narrowly" says). Read CI's result for the commit you review: the run of the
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

## Investigate narrowly

You may run a single targeted command to confirm one specific hypothesis (for
example, one test or `mypy` on one file). This is for verifying a finding — not
for re-executing the suite.

## Focus

Report correctness bugs, security issues, and regressions introduced by this
diff. Behavior claims need a `file:line` citation in the source, not an
inference from naming.

## Converge

After the first review of a PR, suppress repeat nits and post Important
findings only. A one-line fix should not reach round seven on style.
