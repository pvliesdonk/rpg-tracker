---
type: Reference
title: GitHub squash merges and the sign-off line
description: What happens to the commits' Signed-off-by and Co-authored-by lines when GitHub squash-merges a pull request with the pull request's body as the message.
subject_version: "GitHub.com pull request merges, as of 2026-12-17"
valid_for: "GitHub.com squash merges; re-check when GitHub changes its squash message options"
generated:
  by: process:researching-references
  at: 2026-12-17T21:30:00+01:00
stale_after: 2027-06-17T21:30:00+01:00
verified:
  - by: process:researching-references
    at: 2026-12-17T21:40:00+01:00
status: stable
sources:
  - id: merges
    title: About pull request merges
    resource: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges
    accessed: 2026-12-17
  - id: squashing
    title: Configuring commit squashing for pull requests
    resource: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests
    accessed: 2026-12-17
  - id: signoff
    title: Managing the commit signoff policy for your repository
    resource: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-the-commit-signoff-policy-for-your-repository
    accessed: 2026-12-17
---

# GitHub squash merges and the sign-off line

This page records why `scripts/check_sign_off.py` checks a pull request's own commits and not the commit a squash merge writes on `main` (#213). It covers squash merges with the message set to the pull request's title and body (`squash_merge_commit_message: PR_BODY` in `.github/repository-settings.json`), and web-based sign-off. It leaves out merge commits and rebase merges, which this repository does not allow.

## Scope

- Covers: the trailers of a squash commit, and GitHub's web sign-off setting.
- Depended on by: `scripts/check_sign_off.py` (its module docstring); `.github/workflows/ci.yml`, the `sign-off` job, which runs on pull requests only.
- Not pinned: no test can squash-merge. A later squash commit on `main` that lacks its commits' sign-off would show the claim broken.

## Claims

### The squash commit's message

- A squash merge turns every commit of the pull request into one commit on the base branch, and GitHub writes a default message that can be edited. [source: merges] ("Squash and merge your commits") Its content can include the pull request's title, its description or the commits' details, depending on the repository's settings. [source: squashing]
- The documentation does not say whether the commits' trailers are kept. [source: merges] [source: squashing]
- With the message set to the title and body, GitHub adds the commits' `Signed-off-by` and `Co-authored-by` lines after the body, once each. [observed: `git log -1 --format=%B` of f899419 (#221, one commit) and 7f88729 (#217, two commits, both signed off by the same person): each ends with one `Signed-off-by` and one `Co-authored-by` line after the pull request body]
- A pull request whose commits carry no sign-off gets a squash commit with none. [observed: 8663ed9 (#209) and 1fb8b07 (#210), made before sign-off was required, end with a `Co-authored-by` line only]

### Web-based sign-off

- With "Require contributors to sign off on web-based commits" on, every commit made through GitHub's web interface is signed off by its author; commits made with git must be signed off with `--signoff`. [source: signoff]
- The documentation does not say whether it covers the commit a merge writes. [source: signoff] It matters little here, because the squash commit already carries the commits' lines.
- The setting is on for this repository. [observed: `gh api repos/pvliesdonk/rpg-tracker --jq .web_commit_signoff_required` gave `true`, 2026-12-17] It is not one of the settings `.github/repository-settings.json` holds.
