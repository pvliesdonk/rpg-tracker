---
type: Reference
title: 'Renaming a GitHub repository, and what it does to ghcr.io, SonarQube Cloud, Renovate, Scorecard and the Claude app'
description: What GitHub redirects and keeps when a repository is renamed, what happens to the container package its workflow publishes, and what SonarQube Cloud, Mend Renovate, OpenSSF Scorecard and the Claude GitHub app need afterwards, as this repository's CI depends on them.
subject_version: "GitHub.com, GitHub Packages and SonarQube Cloud docs as of 2026-12-20; Renovate source at 55504c7; scorecard-action at df56f2d (its cited files are identical at v2.6.0, 23f22cd, which scorecard.yml uses); scorecard-infra at 0e16c86; claude-code-action at 900b4e4"
valid_for: "GitHub.com and the hosted services of December 2026; none carries a version number, so the date is the expiry condition"
generated:
  by: process:researching-references
  at: 2026-12-20T18:30:00+00:00
stale_after: 2027-06-20T18:30:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-20T18:40:00+00:00
status: stable
sources:
  - id: gh-rename
    title: 'GitHub Docs, "Renaming a repository"'
    resource: https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository
    accessed: 2026-12-20
  - id: gh-remotes
    title: 'GitHub Docs, "Managing remote repositories", "Changing a remote repository''s URL"'
    resource: https://docs.github.com/en/get-started/git-basics/managing-remote-repositories
    accessed: 2026-12-20
  - id: gh-rest-practices
    title: 'GitHub Docs, "Best practices for using the REST API", "Follow redirects"'
    resource: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
    accessed: 2026-12-20
  - id: gh-api-redirects-2015
    title: 'GitHub developer changelog, "Preview repository redirects" (17 April 2015; the page says it may be out of date)'
    resource: https://developer.github.com/changes/2015-04-17-preview-repository-redirects/
    accessed: 2026-12-20
  - id: gh-api-redirects-ga
    title: 'GitHub developer changelog, "Repository redirects are coming" (26 May 2015)'
    resource: https://developer.github.com/changes/2015-05-26-repository-redirects-are-coming/
    accessed: 2026-12-20
  - id: gh-rest-repos
    title: 'GitHub Docs, "REST API endpoints for repositories", "Get a repository"'
    resource: https://docs.github.com/en/rest/repos/repos
    accessed: 2026-12-20
  - id: gh-transfer
    title: 'GitHub Docs, "Transferring a repository", "What''s transferred with a repository?"'
    resource: https://docs.github.com/en/repositories/creating-and-managing-repositories/transferring-a-repository
    accessed: 2026-12-20
  - id: gh-oidc
    title: 'GitHub Docs, "OpenID Connect reference", "Immutable subject claims" and "Example: Using system-generated GUIDs"'
    resource: https://docs.github.com/en/actions/reference/security/oidc
    accessed: 2026-12-20
  - id: gh-contexts
    title: 'GitHub Docs, "Contexts reference", "github context"'
    resource: https://docs.github.com/en/actions/reference/workflows-and-actions/contexts
    accessed: 2026-12-20
  - id: gh-container-registry
    title: 'GitHub Docs, "Working with the Container registry"'
    resource: https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry
    accessed: 2026-12-20
  - id: gh-package-visibility
    title: 'GitHub Docs, "Configuring a package''s access control and visibility"'
    resource: https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility
    accessed: 2026-12-20
  - id: gh-package-actions
    title: 'GitHub Docs, "Publishing and installing a package with GitHub Actions"'
    resource: https://docs.github.com/en/packages/managing-github-packages-using-github-actions-workflows/publishing-and-installing-a-package-with-github-actions
    accessed: 2026-12-20
  - id: gh-package-connect
    title: 'GitHub Docs, "Connecting a repository to a package"'
    resource: https://docs.github.com/en/packages/learn-github-packages/connecting-a-repository-to-a-package
    accessed: 2026-12-20
  - id: gh-package-delete
    title: 'GitHub Docs, "Deleting and restoring a package"'
    resource: https://docs.github.com/en/packages/learn-github-packages/deleting-and-restoring-a-package
    accessed: 2026-12-20
  - id: gh-package-permissions
    title: 'GitHub Docs, "About permissions for GitHub Packages", "About repository transfers"'
    resource: https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages
    accessed: 2026-12-20
  - id: gh-packages-rest
    title: 'GitHub Docs, "REST API endpoints for packages"'
    resource: https://docs.github.com/en/rest/packages/packages
    accessed: 2026-12-20
  - id: gh-app-access
    title: 'GitHub Docs, "Reviewing and modifying installed GitHub Apps", "Modifying repository access"'
    resource: https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps
    accessed: 2026-12-20
  - id: gh-rest-installations
    title: 'GitHub Docs, "REST API endpoints for GitHub App installations", "Add a repository to an app installation"'
    resource: https://docs.github.com/en/rest/apps/installations
    accessed: 2026-12-20
  - id: sonar-change-binding
    title: 'SonarQube Cloud docs, "Changing project binding"'
    resource: https://docs.sonarsource.com/sonarqube-cloud/managing-your-projects/administering-your-projects/changing-binding
    accessed: 2026-12-20
  - id: sonar-binding
    title: 'SonarQube Cloud docs, "Binding with the DevOps platform"'
    resource: https://docs.sonarsource.com/sonarqube-cloud/administering-sonarcloud/about-sonarqube-cloud-solution/resources-structure/binding-with-dop
    accessed: 2026-12-20
  - id: sonar-parameters
    title: 'SonarQube Cloud docs, "Parameters not settable in the UI"'
    resource: https://docs.sonarsource.com/sonarqube-cloud/analyzing-source-code/analysis-parameters/parameters-not-settable-in-ui
    accessed: 2026-12-20
  - id: sonar-server-key
    title: 'SonarQube Server docs, "Changing the project key" (the self-hosted product, not SonarQube Cloud)'
    resource: https://docs.sonarsource.com/sonarqube-server/project-administration/maintaining-project/changing-project-key
    accessed: 2026-12-20
  - id: renovate-hosted
    title: 'Renovate docs, "Mend Renovate Cloud-hosted"'
    resource: https://docs.renovatebot.com/mend-hosted/overview/
    accessed: 2026-12-20
  - id: renovate-scheduling
    title: 'Renovate docs, "Job scheduling", Renovate Status table'
    resource: https://docs.renovatebot.com/mend-hosted/job-scheduling/
    accessed: 2026-12-20
  - id: renovate-stateless
    title: 'Renovate source, docs/development/design-decisions.md, "Stateless"'
    resource: https://github.com/renovatebot/renovate/blob/55504c791e4ec4681c8e0f9a24469697ebea549d/docs/development/design-decisions.md
    accessed: 2026-12-20
  - id: renovate-init-repo
    title: 'Renovate source, lib/modules/platform/github/index.ts, initRepo'
    resource: https://github.com/renovatebot/renovate/blob/55504c791e4ec4681c8e0f9a24469697ebea549d/lib/modules/platform/github/index.ts#L670-L677
    accessed: 2026-12-20
  - id: renovate-repo-error
    title: 'Renovate source, lib/workers/repository/error.ts'
    resource: https://github.com/renovatebot/renovate/blob/55504c791e4ec4681c8e0f9a24469697ebea549d/lib/workers/repository/error.ts#L85-L88
    accessed: 2026-12-20
  - id: renovate-error-messages
    title: 'Renovate source, lib/constants/error-messages.ts'
    resource: https://github.com/renovatebot/renovate/blob/55504c791e4ec4681c8e0f9a24469697ebea549d/lib/constants/error-messages.ts#L70
    accessed: 2026-12-20
  - id: scorecard-main
    title: 'scorecard-action source, main.go'
    resource: https://github.com/ossf/scorecard-action/blob/df56f2da613afd0cc697279be0dc6885df9bce34/main.go#L93
    accessed: 2026-12-20
  - id: scorecard-options
    title: 'scorecard-action source, options/options.go'
    resource: https://github.com/ossf/scorecard-action/blob/df56f2da613afd0cc697279be0dc6885df9bce34/options/options.go#L173
    accessed: 2026-12-20
  - id: scorecard-signing
    title: 'scorecard-action source, signing/signing.go, ProcessSignature'
    resource: https://github.com/ossf/scorecard-action/blob/df56f2da613afd0cc697279be0dc6885df9bce34/signing/signing.go#L185
    accessed: 2026-12-20
  - id: scorecard-post
    title: 'scorecard-infra source, api/app/server/post_results.go'
    resource: https://github.com/ossf/scorecard-infra/blob/0e16c8657af5577c38257f90eabafc49ddeeb9e1/api/app/server/post_results.go#L156
    accessed: 2026-12-20
  - id: scorecard-get
    title: 'scorecard-infra source, api/app/server/get_results.go'
    resource: https://github.com/ossf/scorecard-infra/blob/0e16c8657af5577c38257f90eabafc49ddeeb9e1/api/app/server/get_results.go#L93
    accessed: 2026-12-20
  - id: fulcio-oids
    title: 'Sigstore Fulcio, docs/oid-info.md (main branch)'
    resource: https://github.com/sigstore/fulcio/blob/main/docs/oid-info.md
    accessed: 2026-12-20
  - id: claude-action-token
    title: 'claude-code-action source, src/github/token.ts, exchangeForAppToken'
    resource: https://github.com/anthropics/claude-code-action/blob/900b4e4012c91a2eec5090052a40db5ade04e996/src/github/token.ts#L103-L121
    accessed: 2026-12-20
---

# Renaming a GitHub repository, and what it does to ghcr.io, SonarQube Cloud, Renovate, Scorecard and the Claude app

What happens when `pvliesdonk/rpg-tracker` is renamed (to `pvliesdonk/whatshisname`, #330): what GitHub redirects and keeps, what becomes of the container package CI publishes, and what each outside service attached to the repository needs afterwards. GitHub documents a rename in one short page; much of what this repository depends on is documented only for a transfer, or not at all. The repository was renamed on 20 December 2026, and the checks after it, at the end, settled most of those claims by observation; what is still `[unverified]` is marked so.

## Scope

- Covers: GitHub's redirects and what a rename keeps; `github.repository` in workflows; ghcr.io package names, linking, visibility and deletion; SonarQube Cloud's binding and project key; the hosted Renovate app; OpenSSF Scorecard's published results; the Claude GitHub app's installation and token exchange.
- Does not cover: transferring a repository to another owner, renaming the account, GitHub Pages (this repository has no site), the OpenSSF Best Practices badge (not registered: `docs/contribute/openssf-criteria-map.md`) and badges (the README carries none).
- Depended on by: `.github/workflows/ci.yml` (the `image` job labels the image `org.opencontainers.image.source` with `${{ github.server_url }}/${{ github.repository }}`, the `publish` job pushes it to `ghcr.io/${{ github.repository }}`; the `sonar` job), `.github/workflows/protection.yml` (`repos/${{ github.repository }}` in the REST API), `sonar-project.properties` (`sonar.projectKey=pvliesdonk_rpg-tracker`), `renovate.json5`, `.github/workflows/scorecard.yml`, `.github/workflows/claude.yml` and `claude-code-review.yml`; `compose.yaml` and `README.md`, which name the image outright (`ghcr.io/pvliesdonk/whatshisname` since #330); `docs/design/architecture.md`, Image.

## Claims

### What GitHub redirects

- Everything except project site URLs is redirected to the new name; the page lists issues, wikis, stars and followers. [source: gh-rename]
- `git clone`, `git fetch` and `git push` against the old address keep working as if made on the new one; GitHub strongly recommends pointing existing clones at the new address, with `git remote set-url origin NEW_URL`. [source: gh-rename] [source: gh-remotes]
- GitHub does not redirect calls to an action hosted in a renamed repository: a workflow that uses it fails with `repository not found`. This repository hosts no action. [source: gh-rename]
- Creating a new repository under the old name ends the redirects. [source: gh-rename] For a transfer, a new repository or a fork at the old location deletes them permanently; the rename page names only a new repository. [source: gh-transfer]
- The REST API answers a moved resource with `301`, and a client should repeat the request at the `location` header and update the address it stores; the page does not mention renamed repositories. [source: gh-rest-practices] "Get a repository" lists `301` Moved permanently among its answers, again without naming a rename. [source: gh-rest-repos] GitHub's 2015 changelog previewed redirects from a repository's old location (`301` or `307` by request type) and made them the default for every API client from 21 July 2015. [source: gh-api-redirects-2015] [source: gh-api-redirects-ga] After this repository's rename, `GET api.github.com/repos/pvliesdonk/rpg-tracker` answered `301` to `/repositories/1494330548`, the repository by its id, and `.../issues/330` the same way; GraphQL's `repository(owner: "pvliesdonk", name: "rpg-tracker")` answered `pvliesdonk/whatshisname`. [observed: anonymous `curl` and `gh api graphql`, 2026-12-20, after the rename] `protection.yml` does not rely on it, since it reads the name from `github.repository`.
- On the web, without a login, the old address redirected (`301`) for the repository's root, its issue list, its milestones, a file under `blob/` and a pull request (`/pull/345`). Single issues (`/issues/330`, `/issues/125`) first answered `404`, about a quarter of an hour after the rename, while they answered `200` at the new address; at 19:51 UTC the same requests answered `301` to the new address, as the rename page's "Issues" says. [observed: anonymous `curl` with and without a browser's `User-Agent`, at 19:38 and 19:51 UTC, 2026-12-20] So the redirects for single issues can lag the rename. `git ls-remote` on the old address answered with the new repository's `main`. [observed: same day]

### What a rename keeps

- The rename page names no more than issues, wikis, stars and followers. [source: gh-rename] That webhooks, secrets and deploy keys stay is documented for a transfer only. [source: gh-transfer] This repository's rename kept them: CI's first run after it used `SONAR_TOKEN` and passed, the `protection` environment and the `protect-main` ruleset (active) were still listed, and pull requests answered under the new name. [observed: CI run 50669205121, `gh api .../environments` and `.../rulesets`, 2026-12-20, after the rename] That variables stay is [unverified]: the repository has none.
- The repository's id does not change on a rename: GitHub calls its "system-generated GUIDs" ones "that do not change between renames of entities (such as renaming a repository)", with `repository_id` as its example. [source: gh-oidc]
- A rename after 15 July 2026 moves the repository to the immutable subject format in Actions' OpenID Connect tokens, `repo:OWNER@OWNER-ID/REPO@REPO-ID:...`; that format carries the names as well as the ids, so the subject still changes on a rename. [source: gh-oidc]
- `github.repository` is the owner and repository name, `octocat/Hello-World`; `github.repository_id` is a separate id. [source: gh-contexts] In runs after the rename it held the new name: CI's `publish` job pushed to `ghcr.io/pvliesdonk/whatshisname`, and a Claude run answered `pvliesdonk/whatshisname` when asked for the repository's name. [observed: CI run 50669205121 and the `@claude` reply on #330, 2026-12-20, after the rename]

### The container package on ghcr.io

- A container package belongs to the account, not to a repository, and an image can be associated with a repository; an image pushed from the command line is not linked even when its name matches a repository's. [source: gh-container-registry]
- This repository's package is linked to the repository and public today: its page at `github.com/users/pvliesdonk/packages/container/package/rpg-tracker` resolves to `github.com/pvliesdonk/rpg-tracker/pkgs/container/rpg-tracker`, and an anonymous pull token is granted. [observed: an HTTP request to each address and an anonymous token request to ghcr.io, 2026-12-20]
- Because CI names the image `ghcr.io/${{ github.repository }}`, the first publish after the rename goes to `ghcr.io/pvliesdonk/whatshisname`, a package of its own, while `ghcr.io/pvliesdonk/rpg-tracker` keeps its name. Neither the rename page nor the packages pages say what a rename does to a package, and the REST API has get, list, delete and restore operations for packages but none to rename one. [source: gh-rename] [source: gh-packages-rest] The first publish after this repository's rename created `whatshisname`, public from that publish on (an anonymous pull token is granted) and linked to the renamed repository (its page resolves to `github.com/pvliesdonk/whatshisname/pkgs/container/whatshisname`); `rpg-tracker` was still there. [observed: CI run 50669205121, anonymous requests to ghcr.io and github.com, 2026-12-20, after the rename]
- A publish from a workflow with `GITHUB_TOKEN` links the package to the workflow's repository automatically; for a push from the command line GitHub recommends the `org.opencontainers.image.source` label. [source: gh-container-registry]
- GitHub's pages disagree on a new package's visibility: the registry and visibility pages say a first publish is private, and the visibility page that a linked package inherits the repository's access permissions "(but not the visibility)", while the Actions page says a package a workflow creates "inherits the visibility and permissions model of the repository where the workflow is run". [source: gh-container-registry] [source: gh-package-visibility] [source: gh-package-actions] This repository's first package was public from its first publish ([Building, checking and publishing the server's container image](container-image-ci.md)), as the Actions page says.
- A public package cannot be made private again. [source: gh-package-visibility]
- On a transfer to another GitHub account, the package's account does not change and its link to the repository is removed. [source: gh-package-permissions] A rename keeps it: after this repository's rename, the old package's page resolved to `github.com/pvliesdonk/whatshisname/pkgs/container/rpg-tracker`, under the renamed repository. [observed: anonymous request to `github.com/users/pvliesdonk/packages/container/package/rpg-tracker`, 2026-12-20, after the rename]
- A whole public package can be deleted only while no version has more than 5,000 downloads; past that, GitHub's answer is to contact GitHub Support. For a package that inherits its access from a repository, admin on that repository is enough. [source: gh-package-delete]
- A deleted package can be restored within 30 days, and only while no new package has taken its name; a new package may take it in that time. [source: gh-package-delete]
- `GITHUB_TOKEN` cannot push to a package of the same name that was pushed before but never connected to the repository. [source: gh-container-registry]
- A package is linked from its page ("Connect repository", under the package's versions) and unlinked under its settings ("Repository source"); moving a package to another repository is unlinking and linking. [source: gh-package-connect]

### SonarQube Cloud

- A project imported from GitHub is bound to its repository; a manually created project is not, and is tied to the code only by `sonar.organization` and `sonar.projectKey`. [source: sonar-binding]
- Pull-request decoration is set up automatically on a bound project when the CI tool is integrated with SonarQube Cloud, and automatic analysis is available only for bound projects. [source: sonar-binding]
- After the repository is renamed, the binding can be updated: Administration, General Settings, Repository binding, re-select the repository, Save. [source: sonar-change-binding]
- `sonar.projectKey` and `sonar.organization` are mandatory analysis parameters, and the pull-request parameters (key, branch, base) do not name the repository. [source: sonar-parameters]
- The CI analysis after this repository's rename passed under the unchanged key. [observed: the `SonarQube` job of CI run 50669205121, 2026-12-20, after the rename] Whether pull-request decoration works under the new name is [unverified]: no pull request was analysed between the rename and these observations.
- This project is bound, and its binding names the repository by its address: SonarQube Cloud's `api/navigation/component` for `pvliesdonk_rpg-tracker` answers `"alm": {"key": "github", "url": "https://github.com/pvliesdonk/rpg-tracker"}`, with the project's display name `rpg-tracker`. [observed: an anonymous `GET https://sonarcloud.io/api/navigation/component?component=pvliesdonk_rpg-tracker`, 2026-12-20]
- The binding followed the rename by itself: without the repository being re-selected (the owner, 20 December 2026), the same call answered `"url": "https://github.com/pvliesdonk/whatshisname"` and the display name `whatshisname`, with an analysis after the rename. [observed: the same call, 2026-12-20, after the rename] So the re-selection the documentation describes was not needed here.
- A project key can be changed under Administration, Update Key. [source: sonar-change-binding] The SonarQube Server docs say history is kept when the key changes; [source: sonar-server-key] for SonarQube Cloud that is [unverified], and only a key change shows it. A changed key also has to be written into `sonar-project.properties` in the same step; what an analysis under the old key does then is [unverified].

### Mend Renovate (the hosted app)

- The hosted app schedules Renovate jobs against every installed repository. [source: renovate-hosted]
- Renovate's design keeps no state of its own: its source of truth is the repository's branches, issues and pull requests. [source: renovate-stateless] The page describes Renovate itself; Mend's hosted app also keeps a status per repository. A rename redirects issues; [source: gh-rename] that the Dependency Dashboard (#125), Renovate's branches and its open pull requests carry over is [unverified].
- A Renovate run that is given the old name and finds the repository under another name stops with "Repository has been renamed" and skips the repository; that error is one of those that mark a repository disabled. [source: renovate-init-repo] [source: renovate-repo-error] [source: renovate-error-messages]
- On the hosted app, a repository whose status is `disabled` runs only monthly. [source: renovate-scheduling] That Renovate's "considered as disabled" errors give that status is [unverified]: no source links the two.
- Whether the hosted app picks up the new name by itself is [unverified]; the job log in Mend's Developer Portal after the rename shows it, and was not read for this page.

### OpenSSF Scorecard

- scorecard-action takes the repository it scores from `GITHUB_REPOSITORY` (outside a pull request), and posts its results to `/projects/github.com/OWNER/REPO` built from that variable. [source: scorecard-options] [source: scorecard-main] [source: scorecard-signing]
- The Scorecard API accepts a publish only when the repository in the signing certificate matches the owner and name in that address; the certificate carries the repository claim of the run's OpenID Connect token. [source: scorecard-post] [source: fulcio-oids] So a publish from a run after the rename passes, under the new name; it did after this repository's rename. [observed: the Scorecard run on `main` after the rename succeeded, 2026-12-20, after the rename]
- Results are stored and looked up by host, owner and repository name, falling back to the weekly scan's results when none were published. [source: scorecard-post] [source: scorecard-get] The source has no code that moves results from an old name. After this repository's rename, `api.scorecard.dev/projects/github.com/pvliesdonk/whatshisname` answered the run of 19:24 UTC on commit 7596003, and the old name still answered `200`. [observed: anonymous requests, 2026-12-20, after the rename]

### The Claude GitHub app

- An app is installed on all of an account's repositories or on selected ones, and the REST API adds a selected repository by its id, not its name. [source: gh-app-access] [source: gh-rest-installations] No GitHub page says that a selected-repositories installation survives a rename; the Claude app's did here. [observed: an `@claude` mention on #330 answered, 2026-12-20, after the rename]
- claude-code-action exchanges the run's OpenID Connect token for an app token at `api.anthropic.com`. [source: claude-action-token] Whether that exchange depends on the token's subject, which a rename after 15 July 2026 moves to the immutable format, is not documented: the service is not public. The exchange worked after this repository's rename, which falls after that date. [observed: the same run]

## Where this project departs from the subject

None. Two consequences of how this project names its image: CI names it after the repository (`ghcr.io/${{ github.repository }}` in `ci.yml`), so the published name follows the repository's rename, not a change in the code; and `compose.yaml` and `README.md` name the image outright, so they and the repository's name have to change together: since #330 they name `ghcr.io/pvliesdonk/whatshisname`, which exists only once CI has published after the repository's rename.

## Not covered

- How long the redirects for single issues can lag a rename.
- Whether Mend's hosted Renovate followed the rename, and whether SonarQube Cloud decorates a pull request under the new name.
- Whether a deleted package's name is held for a time after deletion, beyond its 30-day restore window.
- Whether SonarQube Cloud also stores the repository's id in a binding, beside the address it shows.

## Checks after the rename

Each step settles one or more `[unverified]` claims above.

1. Point the local clone at the new address: `git remote set-url origin https://github.com/pvliesdonk/whatshisname.git`.
2. Check that SonarQube Cloud's `api/navigation/component` shows the new address; it did here without anyone acting. Re-select the repository under the project's Repository binding only when it does not. The key stays.
3. Run CI on `main` (a merge, or `gh workflow run ci.yml --ref main`) and check that the `sonar` job passes, that `publish` pushed `ghcr.io/pvliesdonk/whatshisname:edge`, that the new package is public and linked to the repository, and that `ghcr.io/pvliesdonk/rpg-tracker` is still there; delete the old one when nothing pulls it.
4. Check the next Renovate job in Mend's Developer Portal for "Repository has been renamed"; trigger a job if the repository shows as disabled.
5. Check the next `protection.yml` run and the rulesets page, and that the next Scorecard run published.
6. Mention `@claude` once on an issue and check that it answers.
