---
name: repository-protection
description: >-
  Use when changing branch rulesets, required checks, merge settings or the protection workflow: how repository protection is applied and kept in sync.
---

# Repository protection

## The files own the state

- `.github/rulesets/*.json` are the branch rulesets. `protect-main` covers the default branch: a pull request is required (zero approvals), the `CI Success` check must pass (not strict: a pull request need not be up to date with `main` to merge), squash is the only merge method, and force pushes and deletion are refused.
- `.github/repository-settings.json` holds the merge settings, which are repository settings rather than rules: squash merges only, with the pull request's title and description as the commit message, and auto-merge allowed, which Renovate uses to merge its updates (`renovate.json5`).
- `.github/workflows/protection.yml` applies both with `RELEASE_TOKEN` on a push to `main` that touches them and on `workflow_dispatch`: it PATCHes the settings and upserts each ruleset by name, replacing it whole. It then runs `scripts/check_protection.py`, which fails when the live state differs from the files, and pushes an empty commit to `main` with `GITHUB_TOKEN`, which must be refused with `GH013`. Every Monday it runs the check alone. Its jobs run only on `main`: a manual run started on another branch does nothing. The guard is in the workflow file itself, so a branch that changes it can still reach `RELEASE_TOKEN` (#94).

Never change protection in GitHub's settings: the next apply resets it, and the weekly check fails until then. Change the files. A ruleset with a name no file has is left in place by the apply and reported by the check; delete it by hand or give it a file.

The check compares only the keys a file sets, so write every parameter of a rule out in the file: a parameter left out is whatever GitHub defaults it to, and a change made to it by hand goes unseen. The one left out is a required check's `integration_id` (which app must report it): an app pinned there by hand is not seen (#95).

## Who bypasses

A bypass list names roles, teams or apps, not accounts. The one entry is the repository admin role (`actor_id` 5) with `bypass_mode: always`, as in the sibling projects: an admin can push to `main` directly (GitHub prints "Bypassed rule violations") and merge a pull request whose checks have not passed. That is the owner's way out of a broken check; it also means the rules bind everyone but the owner. Whether they should bind the owner too (`bypass_mode: pull_request`) is #93. `RELEASE_TOKEN` acts as the owner, so it bypasses too.

Everyone else is held: collaborators, `GITHUB_TOKEN` in any workflow, and the Claude GitHub App, which pushes branches and opens pull requests but never writes to `main`. A GitHub App that must bypass needs an entry with `actor_type: Integration` and the app's id.

Never remove the admin entry or set `enforcement` to `disabled` in a file without the owner's word: the first leaves the owner no way past a broken check except changing the rules by hand.

## Requiring a check

`CI Success` is the only required check. It passes when every job in `ci.yml` passed, so a gate added to `ci.yml` needs no change here: add its job id to `needs` of `ci-success`.

A check from another workflow cannot join `CI Success` (`needs` reaches only jobs of the same workflow). To require it, add its name to `required_status_checks` in `protect-main.json`, next to `CI Success`. Write the name as it appears on the pull request: the job's `name:`, or its id when it has none. `tests/scripts/test_check_protection.py` checks that each required name is a job name in `ci.yml`; extend it when you require a check from elsewhere.

A required check must report on every pull request to `main`. A `paths:` filter, a job-level `if:` that is false, or a workflow that runs only on `push` reports nothing, and the pull request then waits for ever. Let the workflow run on every pull request and decide inside the job whether there is work, exiting zero when there is none.

## Applying by hand

Without the workflow (for instance before `RELEASE_TOKEN` exists):

```bash
gh api -X PATCH "repos/OWNER/REPO" --input .github/repository-settings.json
gh api -X POST "repos/OWNER/REPO/rulesets" --input .github/rulesets/protect-main.json
```

or import the ruleset under **Settings → Rules → Rulesets → New ruleset → Import a ruleset**. Then run the workflow by hand, so that the check and the push probe run.

## Plan limits

GitHub enforces rulesets on public repositories on every plan; a private repository needs a paid plan, or the apply fails.
