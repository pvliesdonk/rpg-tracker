---
type: Reference
title: GitHub repository rulesets, as the protection files use them
description: How a branch ruleset's bypass list behaves, by bypass mode, how to read which bypass the calling account holds, and how a required status check is tied to the app that must report it.
subject_version: "GitHub REST API 2022-11-28 (repository rules) and GitHub's ruleset documentation, as of 2026-12-17"
valid_for: "GitHub.com repository rulesets, REST API version 2022-11-28"
generated:
  by: process:researching-references
  at: 2026-12-17T10:00:00+01:00
stale_after: 2027-06-17T10:00:00+01:00
verified:
  - by: process:researching-references
    at: 2026-12-17T10:10:00+01:00
status: stable
sources:
  - id: rest-rules
    title: REST API endpoints for rules (repository rulesets)
    resource: https://docs.github.com/en/rest/repos/rules
    accessed: 2026-12-17
  - id: rest-repos
    title: REST API endpoints for repositories
    resource: https://docs.github.com/en/rest/repos/repos
    accessed: 2026-12-17
  - id: creating
    title: Creating rulesets for a repository
    resource: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository
    accessed: 2026-12-17
---

# GitHub repository rulesets, as the protection files use them

This page records how GitHub's repository rulesets behave, as far as `.github/rulesets/protect-main.json`, `protection.yml` and `scripts/check_protection.py` depend on it. It starts with the bypass list, for the owner's decision on #93. The other Foundation protection issues (#117, #129, #78) extend it with the facets they depend on. It leaves out push rulesets, tag rulesets and organization rulesets.

## Scope

- Covers: bypass actors and their modes, how to read the calling account's bypass, pinning a required status check to an app, and strict status checks.
- Does not cover yet: code scanning merge protection (#78).
- Depended on by: `.github/rulesets/protect-main.json`; `docs/contribute/repository-protection.md`, "Who bypasses, and how".
- Pinned: the required check's app, by `tests/scripts/test_check_protection.py`. Not pinned: the bypass claims; `protection.yml`'s `probe` job pushes to `main` with `GITHUB_TOKEN`, which is no bypass actor, so it does not exercise the bypass list.

## Claims

### Bypass list

- A bypass actor has an `actor_type`, one of `Integration`, `OrganizationAdmin`, `RepositoryRole`, `Team`, `DeployKey` or `User`, an `actor_id`, and a `bypass_mode`, one of `always`, `pull_request` or `exempt`. The default is `always`. [source: rest-rules] ("Create a repository ruleset", body parameter `bypass_actors`)
- `pull_request` means the actor can bypass the rules only on pull requests. It applies only to branch rulesets, and not to the `DeployKey` actor type. [source: rest-rules] (`bypass_mode`)
- With "For pull requests only", the actor has to open a pull request to change the branch, and can then bypass the branch's rules and merge that pull request. [source: creating] ("Granting bypass permissions for your branch or tag ruleset", step 3) So the admin can still merge a pull request whose required check failed, and cannot push to the branch directly.
- With `exempt`, the rules are not run for the actor, and no bypass audit entry is created. [source: rest-rules] (`bypass_mode`)
- Repository admins, organization and enterprise owners, the maintain and write roles and roles based on them, teams, and apps are eligible for bypass. [source: creating] ("Granting bypass permissions for your branch or tag ruleset")

### Reading the bypass the calling account holds

- `GET /repos/{owner}/{repo}/rulesets/{ruleset_id}` returns `current_user_can_bypass`, one of `always`, `pull_requests_only`, `never` or `exempt`. [source: rest-rules] (response schema) This is a way to see the owner's bypass without pushing.
  - Before #93 the owner's token read `always`, with `bypass_actors` `[{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]`. [observed: `gh api repos/pvliesdonk/rpg-tracker/rulesets/<id>`, 2026-12-17]
  - After #93 is applied it should read `pull_requests_only`. [unverified] The same call after the apply run confirms it.

### Required status checks and the app that reports them

- Each entry of `required_status_checks` has a `context`, the name the status check must have on the commit, and an optional `integration_id`, "the optional integration ID that this status check must originate from". Both the create and the update endpoints accept it. [source: rest-rules] (`required_status_checks` rule parameters) [pins: tests/scripts/test_check_protection.py::test_every_required_check_must_come_from_github_actions]
- Without `integration_id`, nothing in the rule says who must report the check, so a status of that name from any account or app allowed to post statuses counts. [source: rest-rules] (the parameter is optional and is the only one naming a source) [unverified] that GitHub then accepts a status from any poster; #117's "Done when" asks for a throwaway status posted by a token other than GitHub Actions' to settle it.
- `GET /repos/{owner}/{repo}/rulesets/{id}` returns an unpinned check with no `integration_id` key: `[{"context": "CI Success"}]`. [observed: the live `protect-main` ruleset before #117, 2026-12-17] `scripts/check_protection.py` compares every key the file sets, so once the file pins the check, a live check without the key, or with another app, is reported as a difference.
- The GitHub Actions app has id 15368, and CI's `CI Success` check runs on `main` carry that app. [observed: `gh api /apps/github-actions` and `gh api repos/pvliesdonk/rpg-tracker/commits/<sha>/check-runs`, field `app.id`, 2026-12-17]
- `strict_required_status_checks_policy` (required, boolean) decides "whether pull requests targeting a matching branch must be tested with the latest code"; it "will not take effect unless at least one status check is enabled". [source: rest-rules] (`required_status_checks` rule parameters)
- The repository setting `allow_update_branch` is described as "`true` to always allow a pull request head branch that is behind its base branch to be updated even if it is not required to be up to date before merging". [source: rest-repos] ("Update a repository", `allow_update_branch`) That the update offer appears anyway once the check is strict is [unverified]; a pull request behind `main` after #129 merges shows it.
