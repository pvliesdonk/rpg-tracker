# Publishing the checked image: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** CI builds the image when what goes into it changes, checks that same image, and on `main` publishes it to `ghcr.io/pvliesdonk/rpg-tracker` as `edge` and `sha-<short>`.

**Architecture:** an `image` job in `ci.yml` always runs. A script decides from the changed files whether to build. When it builds, it loads the image (`load: true`, `gha` cache) and checks it with `make image-check IMAGE=…`, which neither builds nor pulls. A `publish` job, on `main` only, waits for `CI Success`, loads the saved image and pushes it.

**Tech stack:** GitHub Actions, docker/setup-buildx-action, build-push-action, login-action, Docker Compose, and a stdlib Python script under `scripts/`.

**Spec:** `docs/superpowers/specs/2026-12-18-publish-image-design.md` (approved 18 December 2026). Issue #242. Reference: `docs/design/reference/container-image-ci.md`.

## Global constraints

- Pin every action by commit with the version in a comment:
  - `docker/setup-buildx-action@f87e5991a6d7451dcb8d9637bfbc97413f497069  # v4.4.1`
  - `docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc  # v7.4.0`
  - `docker/login-action@8aa5831fb8d48d8f76594c7ddde61ae58019f550  # v4.8.0`
  - checkout, upload-artifact and download-artifact at the SHAs `ci.yml` already uses.
- The workflow keeps `permissions: contents: read` at its top; only `publish` gets `packages: write`. No secret of the project's own; `GITHUB_TOKEN` only.
- Image name: `ghcr.io/pvliesdonk/rpg-tracker`. Tags: `edge` and `sha-<first 7 of github.sha>`. No `latest`, no versions (#11).
- The script must run on the runner's own `python3` (3.12 or later), with the standard library only.
- Every source file starts with the two SPDX header lines. Every public function gets a Google-style docstring and type hints.
- Ship as a `gh stack` (`gh stack init`, `gh stack submit --auto`, merged with `gh stack merge`; #256). Before each push: `make format`, `make check`, the `self-reviewing` skill, and a recorded review.

## Review focus

1. **A merge to `main` that touches only docs (`README.md` excepted), tests outside `client/`, or CI publishes nothing**, and a pull request that leaves the recipe alone builds nothing. Pinned by the script's tests (Task 1).
2. **`github.event.before` is all zeros on `main`** (a new branch, or a force push): the job builds rather than diffing against nothing. Pinned by the decide step's explicit branch (Task 2). Check it by reading the step.
3. **The check runs against something other than the new build**, such as a stale local tag or the published `edge`: `make image-check IMAGE=<missing tag>` must fail, not pull or build (Task 2, step 4).
4. **Two merges in quick succession publish out of order:** a concurrency group on `publish` (Task 3).
5. **A `.dockerignore` allow line with a wildcard** (`!src/*.py`) is refused loudly rather than matched wrong (Task 1).

---

## PR 1: `ci: build and check the image when its recipe or contents change`

Branch `feat/image-ci-check`, base `main`. Refs #242.

### Task 1: Which changes affect the image

**Files:**
- Create: `scripts/image_inputs.py`
- Test: `tests/scripts/test_image_inputs.py` (small)

**Interfaces:**
- Produces:
  - `RECIPE: tuple[str, ...]` = `("Dockerfile", ".dockerignore", "compose.yaml", ".python-version", "client/.node-version", "Makefile", ".github/workflows/ci.yml", "scripts/image_inputs.py")`;
  - `context_paths(dockerignore: str) -> tuple[str, ...]`;
  - `changes_recipe(changed: Iterable[str]) -> bool`;
  - `changes_image(changed: Iterable[str], dockerignore: str) -> bool`;
  - `main(argv: Sequence[str] | None = None, stdin: TextIO = sys.stdin, root: Path = Path()) -> int`.
- CLI: `python3 -m scripts.image_inputs pr|main` reads changed paths, one per line, on stdin. It prints `true` or `false` and exits 0. A bad mode exits 2.

- [ ] **Step 1: Write the failing tests**
  - `context_paths` of this repository's real `.dockerignore` is `("pyproject.toml", "uv.lock", "README.md", "LICENSE", "src", "client")`, with the trailing `/` dropped and comments and blank lines skipped.
  - `context_paths("*\n!src/*.py\n")` raises `ValueError` naming the line.
  - `changes_image` with the real `.dockerignore`:
    - `["src/rpg_tracker/api/app.py"]` → True;
    - `["client/src/routes/+page.svelte"]` → True;
    - `["uv.lock"]` → True;
    - `["Dockerfile"]` → True;
    - `["docs/design/architecture.md", "tests/api/test_app.py", ".github/workflows/ci.yml"]` → False;
    - `["srcfoo.py"]` → False, because a prefix match without `/` must not count.
  - `changes_recipe`:
    - `["compose.yaml"]` → True;
    - `["client/.node-version"]` → True;
    - `["src/rpg_tracker/api/app.py"]` → False.
  - `main(["main"], stdin=StringIO("src/x.py\n"), root=<repo root>)` prints `true` and returns 0. `main(["other"], …)` returns 2.

- [ ] **Step 2:** `uv run pytest tests/scripts/test_image_inputs.py -q`. Expected: fails with ModuleNotFoundError.
- [ ] **Step 3:** Implement `scripts/image_inputs.py`. A path matches an entry when it equals it or starts with `entry + "/"`. `changes_image` also counts `Dockerfile` and `.dockerignore`. The module docstring says why: the main-branch list is read from `.dockerignore`, so it cannot drift from what Docker copies.
- [ ] **Step 4:** Run the tests again. Expected: pass.
- [ ] **Step 5:** Commit: `ci: tell which changes affect the image`.

### Task 2: The image job, checking the image it built

**Files:**
- Modify: `Makefile` (`image-check`)
- Modify: `compose.yaml` (`image:`)
- Modify: `.github/workflows/ci.yml` (new `image` job; add it to `ci-success` needs)
- Modify: `docs/design/architecture.md` (Image)
- Modify: `docs/design/reference/container-image-ci.md` ("departs" section; claims on `load` and passing images, from the actions' docs)

**Interfaces:**
- Consumes: Task 1's CLI.
- Produces: job `image` with outputs `built: 'true'|'false'`. On `main` with `built == 'true'`, it uploads artifact `image` holding `image.tar` (`docker save rpg-tracker:ci`), with `retention-days: 1`.

- [ ] **Step 1:** In `compose.yaml`, set `image: ${RPG_TRACKER_IMAGE:-rpg-tracker:local}` and keep `build: .`.
- [ ] **Step 2: Makefile.**
  - `IMAGE ?=` (empty).
  - `image-check` exports `RPG_TRACKER_IMAGE = $(or $(IMAGE),rpg-tracker:local)`. When `IMAGE` is empty it runs `$(MAKE) image` first.
  - It then runs `docker compose up --no-build --pull never --detach --wait`, and the existing exec and down.
  - The help text names `IMAGE=`.
- [ ] **Step 3:** `make image-check`. Expected: it builds `rpg-tracker:local` and passes.
- [ ] **Step 4:** `make image-check IMAGE=rpg-tracker:no-such-tag`. Expected: compose fails because the image is missing, and nothing is pulled or built. Then `make image-check IMAGE=rpg-tracker:local` passes without building.
- [ ] **Step 5: The `image` job in `ci.yml`** (name `Image`, `timeout-minutes: 20`).
  - Checkout with `fetch-depth: 0` and `persist-credentials: false`.
  - A decide step with `id: decide` writes `built=true|false` to `$GITHUB_OUTPUT`:
    - `workflow_dispatch` → true;
    - `pull_request` → `git diff --name-only "$BASE" HEAD | python3 -m scripts.image_inputs pr`, where `BASE` is `github.event.pull_request.base.sha`;
    - `push`: if `github.event.before` is forty zeros → true; otherwise `git diff --name-only "$BEFORE" "$GITHUB_SHA" | python3 -m scripts.image_inputs main`.

    Values come through `env:`, never interpolated into the script.
  - When it builds:
    - setup-buildx;
    - build-push-action with `context: .`, `load: true`, `push: false`, `tags: rpg-tracker:ci`, `cache-from: type=gha`, `cache-to: type=gha,mode=max`, and `labels: org.opencontainers.image.source=${{ github.server_url }}/${{ github.repository }}` plus `org.opencontainers.image.revision=${{ github.sha }}`;
    - `make image-check IMAGE=rpg-tracker:ci`.
  - On `main` only (`github.ref == 'refs/heads/main' && github.event_name != 'pull_request'`): `docker save rpg-tracker:ci -o image.tar`, then upload-artifact.
  - Job `outputs: built: ${{ steps.decide.outputs.built }}`.
  - Add `image` to `ci-success`'s needs. No skip exception, because the job always runs.
  - Add `workflow_dispatch:` to `on:` with a comment: a manual run on `main` publishes (PR 2) without an image change.
- [ ] **Step 6: Docs.**
  - `architecture.md` Image says CI builds and checks the image when its recipe changes on a pull request, or its contents change on `main`.
  - It drops "No CI job builds the image", and says Renovate's Dockerfile updates are now checked by CI.
  - The reference's "departs" bullet is updated the same way. Add claims, from the build-push-action and upload-artifact READMEs, on `load`, `docker save` and the artifact, each with a `[source:]` and a `[pins:]` where a test exists.
  - `make references` passes.
- [ ] **Step 7:** `make format`, then `make check`. Commit: `ci: build and check the image when its recipe or contents change`.
- [ ] **Step 8:** Run `self-reviewing` against `main`, record it, then `gh stack init --base main feat/image-ci-check` and `gh stack submit --auto`. Fix the title and body with `gh pr edit`, using the PR template, `Refs #242` and the footer. The PR's own CI must show the image job building (this PR changes `ci.yml`) and passing.

---

## PR 2: `ci: publish the checked image to ghcr.io as edge`

Branch `feat/image-publish`, stacked on `feat/image-ci-check` (`gh stack add`). Closes #242.

### Task 3: Publish, and run from the published image

**Files:**
- Modify: `.github/workflows/ci.yml` (new `publish` job)
- Modify: `compose.yaml` (default image, no `build`)
- Modify: `Makefile` (`image-check` without `IMAGE` still builds `rpg-tracker:local` and passes it explicitly, so it never falls back to the default)
- Modify: `README.md` (Running the image)
- Modify: `docs/design/architecture.md`, `docs/design/threat-model.md`

**Interfaces:**
- Consumes: Task 2's `image.outputs.built` and artifact `image`.

- [ ] **Step 1: The `publish` job.**
  - `needs: [ci-success, image]`.
  - `if: github.ref == 'refs/heads/main' && github.event_name != 'pull_request' && needs.image.outputs.built == 'true'`.
  - `permissions: contents: read, packages: write`.
  - `concurrency: { group: publish-edge, cancel-in-progress: false }`, with a comment explaining why.
  - Steps:
    - download-artifact `image`;
    - `docker load -i image.tar`;
    - login-action to `ghcr.io` with `${{ github.actor }}` and `${{ secrets.GITHUB_TOKEN }}`;
    - tag `rpg-tracker:ci` as `ghcr.io/pvliesdonk/rpg-tracker:edge` and `:sha-${GITHUB_SHA::7}`, then `docker push` both.
- [ ] **Step 2: `compose.yaml`.**
  - Default `image: ${RPG_TRACKER_IMAGE:-ghcr.io/pvliesdonk/rpg-tracker:edge}`; remove `build: .`.
  - Comment: update with `docker compose up -d --pull always`, and set `RPG_TRACKER_IMAGE` to a `sha-` tag to go back.
  - Makefile: `image-check` always exports an explicit image.
- [ ] **Step 3:** `make image-check` and `docker compose config` (with the range set). Expected: the check passes on the local build, and the config shows the ghcr default.
- [ ] **Step 4: Docs.**
  - **README** "Running the image": pull and run the published image; the update step; going back with a `sha-` tag; building locally with `make image`.
  - **architecture** Image: what is published, when, with which tags; the manual run for a first or forced publish; the package being made public once.
  - **threat model:**
    - Assets row 34: a published image now exists.
    - New threat row: the publish job could push an image nobody checked, or `packages: write` is misused. Mitigations:
      - the token sits only in that job, on `main`, after `CI Success`;
      - it pushes the artifact the image job checked;
      - pull requests never reach it.
    - Trust boundary 5 gains ghcr.io as where the host pulls from.
- [ ] **Step 5:** `make format`, then `make check`. Commit: `ci: publish the checked image to ghcr.io as edge`, with `Closes #242`.
- [ ] **Step 6:** Run `self-reviewing` against `feat/image-ci-check`, record it, and run `gh stack submit --auto`. (Create the branch with `gh stack add feat/image-publish` before Task 3.) Set the title and body, with `Stacked on #<PR 1>` and `Closes #242`.

### After the stack merges (with the owner)

- The owner merges with `gh stack merge` or the stack's merge in the web UI.
- PR 2 changes `README.md`, which goes into the image, so merging the stack publishes the first image itself (ruled at the final review). If it did not, start the first publish with `gh workflow run ci.yml --ref main`, after the owner agrees, and watch `publish` push both tags.
- The owner makes the package public (Package settings → Change visibility). Then check an anonymous pull: `docker logout ghcr.io; docker pull ghcr.io/pvliesdonk/rpg-tracker:edge`.
