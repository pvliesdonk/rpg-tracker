# Publishing the checked image: design

Issue: [#242](https://github.com/pvliesdonk/rpg-tracker/issues/242), milestone "Running at home". Short design: a small change.

## Intent

The owner deploys an image that CI has checked, and updates the host with one documented step. No image is published today, and no CI job builds one (`docs/design/architecture.md`, Image).

## Goals

- A merge to `main` that changes what goes into the image publishes it to `ghcr.io/pvliesdonk/rpg-tracker` as `edge`. *Settled on #242 (18 December 2026).*
- A pull request builds and checks the image only when the build recipe changes. *Settled.*
- The published image is the image that was checked, not a rebuild. *Settled.*
- Base images are pulled with the hosted runners' shared Docker Hub login, so the project needs no account and no secret of its own. *Settled.*
- README gives the one step that updates the host: `docker compose up -d --pull always`.

## Non-goals

- Versioned or stable tags, signing, attestations, and reproducible builds: First release (#11). An attestation has no value until someone verifies it (`docs/design/reference/container-image-ci.md`).
- Pruning old edge images: [#257](https://github.com/pvliesdonk/rpg-tracker/issues/257). The owner deferred it on 18 December 2026 until a release mechanism exists.

## Anti-goals

- A merge that changes only docs, tests or CI publishes nothing (`README.md` excepted: it goes into the image as the package's readme, so a change to it publishes; ruled at the final review), and a pull request that leaves the recipe alone builds nothing. The owner sees every unneeded run as waste.
- No secret of the project's own. The job uses only `GITHUB_TOKEN`.

## Approaches

1. **A separate `image.yml` workflow with path filters.** Rejected. Branch rules require only `CI Success`, so a failing image check would not block a merge. Making it a required check fails the other way: a check that never starts leaves pull requests waiting forever.
2. **An `image` job inside `ci.yml` that always runs and decides in its first step whether to build.** Chosen. A job that runs and finds nothing to build reports success, so `CI Success` needs no exception for a skipped gate. Such exceptions are where a skipped check can be read as a pass.
3. **Build on the host from a checkout.** Rejected by the owner on 18 December 2026.

## The design

**Deciding whether to build.** The image job checks out the full history and lists the files that changed.
- On a pull request, the comparison is against the pull request's base.
- On `main`, it is against `github.event.before`. When that is all zeros, there is no earlier commit to compare with, so it builds.

It builds when:
- **on a pull request, the recipe changed:**
  - `Dockerfile`, `.dockerignore`, `compose.yaml`;
  - `.python-version`, `client/.node-version` (they document the versions the `Dockerfile`'s `FROM` lines pin; settled on #242);
  - `Makefile` (the check's recipe), `.github/workflows/ci.yml` (the job itself), and the script below.

  *My call:* the last three, so that a change to the check runs the check.
- **on `main`, anything that goes into the image changed:** the `Dockerfile`, `.dockerignore`, or a path `.dockerignore` lets into the build context (today `pyproject.toml`, `uv.lock`, `README.md`, `LICENSE`, `src/`, `client/`).

  A small script, `scripts/image_inputs.py`, reads those paths from `.dockerignore`'s `!` lines, with a test, so the list cannot drift from what Docker actually copies. That answers the "known cost" recorded on #242. *My call.*
- **on a manual run** (`workflow_dispatch`, `main` only). This publishes the first image after #242 merges, because #242's own files are not image inputs. It also rebuilds when needed. *My call.*

**Checking the image that is published.**
- `make image-check` gains an `IMAGE` variable. Without it, the check builds `rpg-tracker:local` as it does today. With it, the check uses that image as it is: `--no-build --pull never`, so it can neither rebuild nor pull the published one.
- `compose.yaml` names its image through `RPG_TRACKER_IMAGE`, defaulting to `ghcr.io/pvliesdonk/rpg-tracker:edge`, and drops `build:`.
- CI builds with build-push-action using `load: true` and the `gha` cache, then runs `make image-check IMAGE=<that tag>`.

**Publishing.**
- A `publish` job runs only on `main` and only when the image job built something. It waits for `CI Success`.
- It receives the checked image as a `docker save` artifact, loads it, and pushes it as `edge` and `sha-<short commit>`, using the job's `GITHUB_TOKEN` with `packages: write`.
- The `sha-` tag lets the owner name an earlier build to go back to (*my addition, accepted with #257 noted*).
- A concurrency group keeps two quick merges from leaving `edge` on the older build.

**After the first publish**, the owner makes the package public. This is a one-time, irreversible setting only the account holder can make, and the host pulls without a login only after it.

**Docs.**
- `architecture.md`, Image: what CI builds, checks and publishes. Also correct the line that says Renovate's Dockerfile updates wait for a person to run `make image-check`; CI now checks them.
- The threat model: the publishing workflow is a new path from repository to host, holding `packages: write`.
- `container-image-ci.md`: its "departs from the subject" section, and claims on passing an image between jobs. Action inputs come from the actions' own docs, and actions are pinned by commit.
- README: running from the published image, and the update step.

## How it ships

The change is sized with `authoring-issues-prs` and opened and merged with `gh stack` (#256). Likely two PRs:

1. **Build and check in CI:** the image job, the script, and the Makefile's `IMAGE`.
2. **Publish:** the publish job, `workflow_dispatch`, `compose.yaml` and README, plus the threat model.

## Left to the builder

- How the changed-file list is computed.
- The artifact's name and retention.
- How the job passes `built` on to `publish`.
