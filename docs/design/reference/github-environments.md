---
type: Reference
title: GitHub Actions deployment environments, as the protection workflow uses them
description: Which jobs can read an environment's secrets, and how a deployment branch policy limits which refs can use the environment.
subject_version: "GitHub Actions documentation and REST API 2022-11-28, as of 2026-12-17"
valid_for: "GitHub.com Actions environments, REST API version 2022-11-28"
generated:
  by: process:researching-references
  at: 2026-12-17T16:30:00+01:00
stale_after: 2027-06-17T16:30:00+01:00
verified:
  - by: process:researching-references
    at: 2026-12-17T16:40:00+01:00
status: draft
sources:
  - id: envs
    title: Deployments and environments
    resource: https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments
    accessed: 2026-12-17
  - id: env-api
    title: REST API endpoints for deployment environments
    resource: https://docs.github.com/en/rest/deployments/environments
    accessed: 2026-12-17
  - id: manage
    title: Managing environments for deployment
    resource: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments
    accessed: 2026-12-17
  - id: policy-api
    title: REST API endpoints for deployment branch policies
    resource: https://docs.github.com/en/rest/deployments/branch-policies
    accessed: 2026-12-17
---

# GitHub Actions deployment environments, as the protection workflow uses them

This page records what `protection.yml` relies on when its jobs name the environment `protection` (#94), and what a later move of an admin credential into that environment would rely on (#220). It leaves out required reviewers, wait timers and custom protection rules, which the environment does not use.

## Scope

- Covers: environment secrets, deployment branch policies, and the API calls that set them up.
- Does not cover: reviewers, wait timers, custom deployment protection rules, environment variables.
- Depended on by: `.github/workflows/protection.yml` (`environment: protection` on `apply` and `check`); `docs/contribute/repository-protection.md`; `docs/design/threat-model.md`, T6.
- Not pinned: no test asserts these claims. The proof of a move would be a `protection.yml` run on `main` that passes with the secret in the environment only.

## Claims

### Secrets

- An environment's secrets are available only to workflow jobs that reference the environment. [source: envs] ("Environment secrets")
- On GitHub Free, environment secrets are available only in public repositories. This repository is public. [source: envs] ("Environment secrets", note) [observed: `gh api repos/pvliesdonk/rpg-tracker -q .visibility` gave `public`, 2026-12-17]

### Deployment branch policy

- An environment's deployment branches are one of three settings: no restriction; protected branches only; or selected branches and tags, where only refs that match the given name patterns can deploy to the environment. [source: envs] ("Deployment branches and tags")
- A selected-branches rule is matched against the workflow run's `GITHUB_REF`. [source: envs] ("Deployment branches and tags") So a run for a pull request (`refs/pull/<n>/merge`) or on any branch other than `main` does not match a rule named `main` of type `branch`.
- "Protected branches only" lets every branch deploy when no branch protection rules exist. [source: envs] So this repository uses a selected-branch rule, not that setting. [unverified] whether a ruleset counts as a protection rule there.
- `PUT /repos/{owner}/{repo}/environments/{name}` takes `deployment_branch_policy` with `protected_branches` and `custom_branch_policies`, both required booleans. [source: env-api] ("Create or update an environment")
- `POST /repos/{owner}/{repo}/environments/{name}/deployment-branch-policies` takes `name`, a name pattern (required), and `type`, `branch` or `tag`. [source: policy-api] ("Create a deployment branch policy")
- A job that names an environment its ref may not deploy to fails without running its steps. [unverified] The documentation says which refs "can deploy", not how a refused job ends. A manual run of `protection.yml` on a branch would show it, but the workflow's own `github.ref` guards skip those jobs first.
- A workflow run that references an environment that does not exist creates an environment of that name. [source: manage] Such an environment has no branch policy. [observed: `gh api repos/pvliesdonk/rpg-tracker/environments/protection` after run 50086387943 on 03a4748 reported `deployment_branch_policy: null`] A job that names an environment without the secret still reads the repository secret of that name. [observed: run 50086387943 on 03a4748, `apply` and `check` succeeded with `RELEASE_TOKEN` only at repository level, `gh secret list --env protection` empty]
