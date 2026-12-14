---
name: repository-protection
description: >-
  Use when changing branch or tag rulesets, required checks, or the protection workflow: how repository protection is applied and kept in sync.
---

# Repository Protection

## Repository protection (rulesets)

`.github/rulesets/*.json` are the source of truth for this repository's branch rulesets — required PRs + the `CI Success` check on `main` (not strict: a PR need not be up to date with `main` to merge), squash as the only merge method, deletion/force-push protection for `main` — and `protection.yml` applies them (upsert by name), with the merge settings in `.github/repository-settings.json`, on pushes to `main` touching those files and on manual dispatch, and checks the live state against them every week. Never adjust protection in the GitHub UI: the next protection run resets it to the checked-in state. Change the JSON files instead. `protection.yml` applies them with `RELEASE_TOKEN` (a repository admin's PAT), which bypasses these rules **by design** via the admin-role bypass entry.

A check that is not a job in `ci.yml` cannot join the `CI Success` aggregate — `needs:` only reaches jobs in the same workflow — so a workflow this project adds is advisory until its context is required outright. Add its context to `required_status_checks` in `.github/rulesets/protect-main.json`, next to `CI Success`. Every context listed there must report on *every* PR to a protected branch: a `paths:` filter or a false job-level `if:` reports nothing, and the merge then waits forever for a check that is not coming.
