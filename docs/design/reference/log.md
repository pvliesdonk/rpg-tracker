# Reference research log

## 2026-12-15

- Extended: [claude-code-action's subprocess isolation and Claude Code's
  sandbox](claude-code-action.md), for #185 and #171. Read the action's
  settings, SDK-options, run, restore-config and tag-mode source at the
  pinned commit, Claude Code's settings reference (the `sandbox` keys), its
  sandbox reference, and setup-uv's caching page; observed `/code-review`,
  `gh`, the tests and the gates under the scrub and under the sandbox
  settings, locally on Arch Linux with Claude Code 2.1.347. The claim that
  the scrub alone requires the sandbox is gone: the observation on #172
  stands, and the new claims say what the scrub and the settings each
  isolate. The refute pass narrowed the observation of the review settings
  to "or parts of them", and marked unverified why the skill gives up under
  the scrub.
- Extended: [Renovate's auto-merge, release age, custom managers and commit
  author](renovate.md), for #182. Read `enabled` and `pruneStaleBranches`
  on the configuration options page; added the section Disabled updates.
  The refute pass re-read both entries.
- Observed: [Renovate's auto-merge, release age, custom managers and commit
  author](renovate.md), after the hosted app's first run on the merged
  stack (#172, #173, #174). The `matchManagers: ['custom.regex']` claim,
  unverified until then, is now observed on #178, and the auto-merge and
  sign-off claims gained the run's pull requests and commits as evidence.
- New: [claude-code-action's subprocess isolation and Claude Code's sandbox](claude-code-action.md),
  for #176. Read the action's `action.yml` and `docs/security.md` at the
  pinned commit and Claude Code's env-vars and sandbox-setup pages; observed
  the failure in the review runs on #172 and #173. The refute pass re-read
  each sourced claim in the pages' Markdown and the action's source; the
  claim that the scrub alone requires the sandbox is marked unverified,
  because no page says so. Next review: 2027-06-15.
- New: [Renovate's auto-merge, release age, custom managers and commit
  author](renovate.md), for #87 and #146. Read Renovate's configuration
  options (`platformAutomerge`, `minimumReleaseAge`,
  `minimumReleaseAgeBehaviour`, `platformCommit`, `gitAuthor`,
  `enabledManagers`), the automerge and minimum-release-age pages, the regex
  manager, the npm datasource and the GitHub platform page; observed the
  author of the hosted app's commit on #131. The refute pass narrowed two
  claims to what the pages say, and marked one unverified: that
  `matchManagers` matches `custom.regex`. Next review: 2027-06-15.

## 2026-12-13

- New: [SonarQube Cloud analysis from CI](sonarqube-cloud-ci-analysis.md),
  for #24. Read SonarQube Cloud's pages on JavaScript/TypeScript and Python
  coverage, the coverage parameters, GitHub Actions, the parameters not
  settable in the UI, quality gates, pull-request analysis and the
  JavaScript language page; observed the scan in CI on pull request #83,
  with a passing gate, a gate failed on purpose, and a run without the
  token. The refute pass re-read each sourced claim in the pages' Markdown;
  two claims were narrowed to what the pages say, and two that no page or
  run settles are marked unverified. After review, the job fails on a
  missing token unless the pull request comes from a fork; both paths were
  observed, the fork one with the fork test forced (#90). Next review:
  2027-06-13.
- New: [OpenSSF Best Practices badge criteria](openssf-best-practices-criteria.md),
  for #31, carried over from the research for PR #73: the passing, silver
  and gold criteria pages, the all-levels page and the criteria discussion
  on bestpractices.dev, with 67, 55 and 23 criteria. The refute pass fetched
  the three criteria pages again and compared every quoted criterion, 145 of
  145, for equality with its page's text, markings and section heading, and
  read the discussion and all-levels pages again. Seven quotes were wrong
  and are fixed: `updateable_reused_components` (silver) stopped halfway,
  after "; or", and six carried a stray space before a `)`, `,` or `.`
  where a link ended (`tests_documented_added`, `crypto_password_storage`,
  `dco`, `version_tags_signed`, `build_reproducible`, `license_per_file`).
  The counts, the sixteen short names that recur
  across levels, the absence of `{Future}`, and the claims on how the
  criteria work (against the discussion page) held. Next review: 2027-06-13.
- The bundle starts empty, with `index.md` and this log (#31).
