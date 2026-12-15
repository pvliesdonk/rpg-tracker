# Renovate stack, rebuilt on the ported foundation

Pull requests #145, #147 and #149 were written under the instructions #169 replaced. The owner asked for each to be rebuilt on `main`: rebased, self-reviewed, and opened again as a new pull request under the ported template and instructions. The old pull requests are closed with a pointer to their replacements. After the stack merges, the owner reruns Renovate.

Each section below is one pull request, bottom first. Every section ends with the same task: pass the gates in `AGENTS.md` (`make format`, then `make check`), run the `self-reviewing` skill against the PR's base and fix or justify every finding, push, and open the PR as a draft with `--base <base>`.

Common to all three:

- Drop every `AGENTS.md` hunk. Each one amended the "only the owner merges, except Renovate" rule, which #169 removed. Where Renovate's merge policy lives now: `renovate.json5`'s comments and threat-model T11.
- Re-read each hunk against today's text, and grep the tree at the PR's tip for `renovate.yml`, `RENOVATE_TOKEN`, `renovate-version`, `gitAuthor`, "only the owner" and "owner's rule".
- Every Renovate behaviour a PR relies on is checked against Renovate's documentation, and recorded in `docs/design/reference/renovate.md` (the `researching-references` skill), which lands in PR 1.

## PR 1: build: let every non-major Renovate update merge through GitHub's auto-merge

Branch `build/87-renovate-platform-automerge`, base `main`. Refs #87. Replaces #145.

- `renovate.json5`: leave `platformAutomerge` at its default. Lift the holds on GitHub Actions, Python, `typescript-eslint` and the lockfile refresh, as the owner decided on #145. Keep their groups. Major updates and `uv_build` still wait for a person.
- `.github/repository-settings.json`: `allow_auto_merge: true` (already live).
- `.github/workflows/protection.yml` header and the `renovate.yml` schedule comment.
- `docs/contribute/repository-protection.md`: the settings row names auto-merge. The `repository-protection` skill stays markdown-vault-mcp's text; it lists no settings.
- Threat model: T8 and T11.
- `docs/design/reference/renovate.md`: the reference page, with the claims this stack depends on.
- Not done: #128 (fixed in PR 2), #129, #115.

Status: committed; self-review, push and PR open.

## PR 2: build: run Renovate only as Mend's hosted app

Branch `build/146-renovate-hosted-app`, base `build/87-renovate-platform-automerge`. Closes #146, closes #128. Replaces #147.

- Delete `.github/workflows/renovate.yml`.
- `Makefile`: `RENOVATE_VERSION := 45.32.5`, kept current by a custom regex manager in `renovate.json5`, in a group of its own.
- `renovate.json5`: drop `gitAuthor` and `timestamp-optional`; the sign-off names `renovate[bot]` as a fixed string (#138). It exists for the check #26 plans, not one that runs today.
- `ci.yml`: the comment on the `check-renovate` job.
- Threat model: the secrets row and T11.
- The body says #146's `AGENTS.md` outcome lapsed with #169.
- After merging: the owner deletes `RENOVATE_TOKEN` (#132); #126 is closed, since its file is gone.

Status: not started.

## PR 3: ci: skip Claude's review of Renovate's pull requests on the author too

Branch `ci/112-review-skip-renovate-author`, base `build/146-renovate-hosted-app`. Closes #112. Replaces #149.

- `claude-code-review.yml`: only the `if:` and its comment, applied by hand to the workflow #169 left.
- Threat model: T11 drops the #112 item.
- The body says the PR gets no automatic review: it changes the review workflow.

Status: not started.
