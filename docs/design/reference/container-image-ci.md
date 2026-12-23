---
type: Reference
title: Building, checking and publishing the server's container image
description: How Docker, GitHub, uv, uvicorn and FastAPI document building a Python and Node image, checking it in GitHub Actions without publishing it, pulling its base images from Docker Hub on hosted runners, publishing it to ghcr.io, and updating a compose deployment, as the Dockerfile, compose.yaml and the CI image job rely on them.
subject_version: "Docker Engine 29.4, Buildx 0.39, Compose 5.1 (ubuntu-26.04 runner image 20261129.15.1); build-push-action v7; login-action v4; uv 0.13.7, and 0.14.0 for the claims marked so; uvicorn and FastAPI docs as of 2026-12-16"
valid_for: "Docker Engine 29.x with Compose 5.x on GitHub-hosted runners; uv 0.13.x and 0.14.x"
generated:
  by: process:researching-references
  at: 2026-12-16T21:00:00+00:00
stale_after: 2027-06-16T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-16T21:30:00+00:00
status: stable
sources:
  - id: gh-limits
    title: GitHub Docs, "Actions limits", Docker Hub's rate limit for GitHub Actions
    resource: https://docs.github.com/en/actions/reference/limits
    accessed: 2026-12-16
  - id: gh-publish-docker
    title: GitHub Docs, "Publishing Docker images"
    resource: https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images
    accessed: 2026-12-16
  - id: gh-container-registry
    title: GitHub Docs, "Working with the Container registry"
    resource: https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry
    accessed: 2026-12-16
  - id: gh-package-visibility
    title: GitHub Docs, "Configuring a package's access control and visibility"
    resource: https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility
    accessed: 2026-12-16
  - id: gh-attestations
    title: GitHub Docs, "Artifact attestations"
    resource: https://docs.github.com/en/actions/concepts/security/artifact-attestations
    accessed: 2026-12-16
  - id: gh-attestations-use
    title: GitHub Docs, "Using artifact attestations to establish provenance for builds"
    resource: https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations
    accessed: 2026-12-16
  - id: gh-packages-billing
    title: GitHub Docs, "GitHub Packages billing"
    resource: https://docs.github.com/en/billing/concepts/product-billing/github-packages
    accessed: 2026-12-16
  - id: runner-images-15549
    title: actions/runner-images issue 15549, Docker Hub pulls fail with the runner's credentials (user report, open)
    resource: https://github.com/actions/runner-images/issues/15549
    accessed: 2026-12-16
  - id: runner-images-1445
    title: actions/runner-images issue 1445, comment on the shared Docker Hub account (contributor comment, not documentation)
    resource: https://github.com/actions/runner-images/issues/1445#issuecomment-2332090826
    accessed: 2026-12-16
  - id: runner-image-readme
    title: actions/runner-images, Ubuntu 26.04 image readme
    resource: https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2604-Readme.md
    accessed: 2026-12-16
  - id: hub-usage
    title: Docker Docs, "Usage and limits" and "Pull usage and limits"
    resource: https://docs.docker.com/docker-hub/usage/pulls/
    accessed: 2026-12-16
  - id: hub-usage-abuse
    title: Docker Docs, "Usage and limits" (abuse rate limit)
    resource: https://docs.docker.com/docker-hub/usage/
    accessed: 2026-12-16
  - id: runner-install-docker
    title: actions/runner-images, images/ubuntu/scripts/build/install-docker.sh
    resource: https://github.com/actions/runner-images/blob/main/images/ubuntu/scripts/build/install-docker.sh
    accessed: 2026-12-16
  - id: docker-test-before-push
    title: Docker Docs, "Test before push with GitHub Actions"
    resource: https://docs.docker.com/build/ci/github-actions/test-before-push/
    accessed: 2026-12-16
  - id: docker-share-image-jobs
    title: Docker Docs, "Share built image between jobs with GitHub Actions"
    resource: https://docs.docker.com/build/ci/github-actions/share-image-jobs/
    accessed: 2026-12-18
  - id: gh-cache-restrictions
    title: GitHub Docs, "Dependency caching reference", restrictions for accessing a cache
    resource: https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
    accessed: 2026-12-18
  - id: runner-2205
    title: actions/runner issue 2205, a job needing a job that ran after a skipped one is skipped
    resource: https://github.com/actions/runner/issues/2205
    accessed: 2026-12-18
  - id: gh-workflow-needs
    title: GitHub Docs, "Workflow syntax", jobs.<job_id>.needs
    resource: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
    accessed: 2026-12-18
  - id: docker-save
    title: Docker Docs, "docker image save"
    resource: https://docs.docker.com/reference/cli/docker/image/save/
    accessed: 2026-12-18
  - id: docker-load
    title: Docker Docs, "docker image load"
    resource: https://docs.docker.com/reference/cli/docker/image/load/
    accessed: 2026-12-18
  - id: build-push-action
    title: docker/build-push-action README (default branch, v7 line)
    resource: https://github.com/docker/build-push-action
    accessed: 2026-12-16
  - id: login-action
    title: docker/login-action README (default branch, v4 line)
    resource: https://github.com/docker/login-action
    accessed: 2026-12-16
  - id: docker-gha-cache
    title: Docker Docs, "GitHub Actions cache" backend
    resource: https://docs.docker.com/build/cache/backends/gha/
    accessed: 2026-12-16
  - id: docker-gha-cache-mgmt
    title: Docker Docs, "Cache management with GitHub Actions"
    resource: https://docs.docker.com/build/ci/github-actions/cache/
    accessed: 2026-12-16
  - id: buildx-build-ref
    title: Docker Docs, "docker buildx build" (--load)
    resource: https://docs.docker.com/reference/cli/docker/buildx/build/
    accessed: 2026-12-16
  - id: docker-build-checks
    title: Docker Docs, "Checking your build configuration" and "Validating build configuration with GitHub Actions"
    resource: https://docs.docker.com/build/checks/
    accessed: 2026-12-16
  - id: docker-best-practices
    title: Docker Docs, "Building best practices"
    resource: https://docs.docker.com/build/building/best-practices/
    accessed: 2026-12-16
  - id: dockerfile-ref
    title: Docker Docs, Dockerfile reference (exec form, ENTRYPOINT, HEALTHCHECK)
    resource: https://docs.docker.com/reference/dockerfile/
    accessed: 2026-12-16
  - id: docker-run-ref
    title: Docker Docs, "docker container run" (PID 1, --init)
    resource: https://docs.docker.com/reference/cli/docker/container/run/
    accessed: 2026-12-16
  - id: compose-up
    title: Docker Docs, "docker compose up"
    resource: https://docs.docker.com/reference/cli/docker/compose/up/
    accessed: 2026-12-16
  - id: compose-up-yaml
    title: docker/compose, docs/reference/docker_compose_up.yaml (flag defaults)
    resource: https://github.com/docker/compose/blob/main/docs/reference/docker_compose_up.yaml
    accessed: 2026-12-16
  - id: compose-pull
    title: Docker Docs, "docker compose pull"
    resource: https://docs.docker.com/reference/cli/docker/compose/pull/
    accessed: 2026-12-16
  - id: compose-build-spec
    title: Docker Docs, Compose Build Specification ("Using build and image")
    resource: https://docs.docker.com/reference/compose-file/build/
    accessed: 2026-12-16
  - id: compose-container-spec
    title: Docker Docs, Compose file, container spec (image, pull_policy)
    resource: https://docs.docker.com/reference/compose-file/container-spec/
    accessed: 2026-12-16
  - id: compose-production
    title: Docker Docs, "Use Compose in production"
    resource: https://docs.docker.com/compose/how-tos/production/
    accessed: 2026-12-16
  - id: compose-faq
    title: Docker Docs, Compose FAQ ("Why do my services take 10 seconds to recreate or stop?")
    resource: https://docs.docker.com/compose/support-and-feedback/faq/
    accessed: 2026-12-16
  - id: buildkit-authprovider
    title: moby/buildkit v0.29.0, session/auth/authprovider/authprovider.go
    resource: https://github.com/moby/buildkit/blob/v0.29.0/session/auth/authprovider/authprovider.go
    accessed: 2026-12-16
  - id: ecr-public-blog
    title: Docker blog, "News from AWS re:Invent – Docker Official Images on Amazon ECR Public" (2021-11-29)
    resource: https://www.docker.com/blog/news-from-aws-reinvent-docker-official-images-on-amazon-ecr-public/
    accessed: 2026-12-16
  - id: ecr-public-quotas
    title: AWS Docs, "Amazon ECR Public service quotas"
    resource: https://docs.aws.amazon.com/AmazonECR/latest/public/public-service-quotas.html
    accessed: 2026-12-16
  - id: gcr-mirror
    title: Google Cloud Docs, "Pull cached Docker Hub images"
    resource: https://docs.cloud.google.com/artifact-registry/docs/pull-cached-dockerhub-images
    accessed: 2026-12-16
  - id: renovate-docker
    title: Renovate Docs, "Docker"
    resource: https://docs.renovatebot.com/docker/
    accessed: 2026-12-16
  - id: renovate-docker-datasource
    title: Renovate Docs, docker datasource
    resource: https://docs.renovatebot.com/modules/datasource/docker/
    accessed: 2026-12-16
  - id: uv-docker
    title: uv Docs, "Using uv in Docker"
    resource: https://docs.astral.sh/uv/guides/integration/docker/
    accessed: 2026-12-16
  - id: uv-cli
    title: uv Docs, CLI reference, uv sync (checked against the 0.13.7 tag's uv-cli source)
    resource: https://docs.astral.sh/uv/reference/cli/#uv-sync
    accessed: 2026-12-16
  - id: uv-docker-example
    title: astral-sh/uv-docker-example, multistage.Dockerfile
    resource: https://github.com/astral-sh/uv-docker-example/blob/main/multistage.Dockerfile
    accessed: 2026-12-16
  - id: uv-docker-standalone
    title: astral-sh/uv-docker-example, standalone.Dockerfile
    resource: https://github.com/astral-sh/uv-docker-example/blob/main/standalone.Dockerfile
    accessed: 2026-12-23
  - id: uv-docker-0-14
    title: uv documentation at tag 0.14.0, "Using uv in Docker"
    resource: https://github.com/astral-sh/uv/blob/0.14.0/docs/guides/integration/docker.md
    accessed: 2026-12-23
  - id: docker-python-slim
    title: docker-library/python, 3.15/slim-trixie/Dockerfile
    resource: https://github.com/docker-library/python/blob/master/3.15/slim-trixie/Dockerfile
    accessed: 2026-12-23
  - id: httpcore2-ssl
    title: httpcore2 source, _ssl.py, default_ssl_context (the release uv.lock pins)
    resource: https://pypi.org/project/httpcore2/
    accessed: 2026-12-23
  - id: uvicorn-settings
    title: uvicorn Docs, "Settings" and "Deployment" (proxies and forwarded headers)
    resource: https://uvicorn.dev/settings/
    accessed: 2026-12-16
  - id: uvicorn-docker
    title: uvicorn Docs, "Docker"
    resource: https://uvicorn.dev/deployment/docker/
    accessed: 2026-12-16
  - id: uvicorn-server-source
    title: uvicorn 0.57.0 source, uvicorn/server.py (HANDLED_SIGNALS)
    resource: https://github.com/Kludex/uvicorn/blob/0.57.0/uvicorn/server.py
    accessed: 2026-12-16
  - id: fastapi-docker
    title: FastAPI Docs, "FastAPI in Containers - Docker"
    resource: https://fastapi.tiangolo.com/deployment/docker/
    accessed: 2026-12-16
  - id: metadata-action
    title: docker/metadata-action README (default branch)
    resource: https://github.com/docker/metadata-action
    accessed: 2026-12-16
---

# Building, checking and publishing the server's container image

How the tools the image depends on document its build, its check in CI, its
base images' registry, its publication and its update on the operator's
host. Read it before changing `Dockerfile`, `compose.yaml`, the `image` and
`image-check` targets of `Makefile`, or the `image` job of
`.github/workflows/ci.yml`.

## Scope

- Covers: base-image pulls from Docker Hub on GitHub-hosted runners;
  Docker's documented way to build and test an image in GitHub Actions;
  alternative registries for the official base images; uv's, uvicorn's and
  FastAPI's container guidance against each Dockerfile line; publishing to
  ghcr.io and updating a compose deployment.
- Does not cover: multi-platform builds, signing beyond GitHub's
  attestations, the reverse proxy's own configuration, or Kubernetes.
- Depended on by: `Dockerfile`, `compose.yaml`, `Makefile` (`image`,
  `image-check`), `.github/workflows/ci.yml` (`image` job),
  `docs/design/architecture.md` § Image.

## Claims

### Docker Hub on GitHub-hosted runners

- Docker Hub's pull limit is 100 pulls per 6 hours per IPv4 address or IPv6
  /64 unauthenticated, and 200 for a Personal account; paid tiers are
  unlimited. [source: hub-usage]
- A separate abuse limit applies per address even to authenticated pulls,
  and answers with a bare `429 Too Many Requests`; the pull limit's 429
  carries a longer message with a link to the docs. [source: hub-usage]
  [source: hub-usage-abuse]
- On 2026-12-16 an anonymous request's headers said `ratelimit-limit:
  100;w=3600`, a one-hour window, where the docs say six hours.
  [observed: anonymous token from `auth.docker.io`, then `curl -I` of
  `registry-1.docker.io/v2/library/python/manifests/3.15-slim`]
- GitHub-hosted runners pulling public images are not subject to Docker
  Hub's rate limit, by an agreement between GitHub and Docker; pulls of
  private images are. [source: gh-limits] [source: gh-publish-docker]
- GitHub-hosted runners carry a shared Docker Hub credential: Docker's
  login-action README speaks of "the Docker Hub authentication token
  embedded in GitHub-hosted runners", and a GitHub contributor's comment
  says the runners are logged in with a shared account that has much
  higher limits; no GitHub doc says so, and the runner image's Docker
  install script runs no login. [source: login-action]
  [source: runner-images-1445] [source: runner-install-docker]
- login-action's `scope` input (Buildx 0.31 or later) exists "to avoid
  overriding" that embedded token, which implies that an unscoped login to
  Docker Hub replaces it; scoped credentials reach Buildx only, not
  `docker pull` or other CLI commands. The README says nothing about a
  login to another registry touching it. [source: login-action]
- BuildKit 0.29 wraps a token failure in `failed to fetch oauth token` only
  when the credential has a non-empty secret, and in `failed to fetch
  anonymous token` otherwise; with a secret it POSTs first and falls back to
  GET only on a 401 or 404 (or a 405 with a username), and returns any other
  error, a 429 included, as it is. [source: buildkit-authprovider]
- So a hosted-runner job whose log shows `failed to fetch oauth token:
  unexpected status from GET request ...: 401 Unauthorized: incorrect
  username or password` was sending the runner's credential, which Docker
  Hub rejected, and did not fall back to anonymous; the workflow had no
  login step. [observed: CI run 49894692471, attempt 1, job 153765022862,
  20:16 UTC] The source of the bad credential is inferred, not stated by
  GitHub or Docker. [unverified]
- Docker Hub's `429 ... too many failed login attempts for username or IP
  address` on the token POST is not in Docker's docs; the runners share one
  username, so every job that sends it keeps the lockout alive.
  [observed: the same run, attempts 3 and 4, jobs 153784516839 and
  153795678939, 20:42 and 20:58 UTC] The lockout's mechanics are
  undocumented. [unverified]
- Between 19:32 and 20:25 UTC on 2026-12-16 users began reporting Docker Hub
  auth failures (`incorrect username or password`, and a 429 `too many
  failed login attempts`) on ubuntu-22.04, ubuntu-24.04-arm and
  ubuntu-26.04 hosted runners, logged in as `githubactions`; the issue had
  no maintainer reply that evening. [source: runner-images-15549]
- Neither githubstatus.com nor dockerstatus.com listed an incident at
  20:53 UTC. [observed: both pages' incident APIs, and the owner's look at
  both pages]
- This repository's image job passed at 17:55 UTC (run 49865234781, job
  153660627011, commit 2ed9844) and failed at the auth step from 20:16 UTC
  on the same runner image version, 20261129.15.1 (commit 4de2fd7), before
  any build step ran. [observed: the job logs]

### Building and testing an image in GitHub Actions

- Docker documents testing before pushing as three steps: build with
  `docker/build-push-action` and `load: true` into the local image store,
  run the image, then build and push. [source: docker-test-before-push]
- `push` and `load` both default to `false`; `load` is shorthand for
  `--output=type=docker`. [source: build-push-action] Loading a
  multi-platform image needs the containerd image store.
  [source: buildx-build-ref]
- Jobs run on separate runners, so a built image cannot be used by a later
  job; Docker passes it as an artifact: build with build-push-action's
  `outputs: type=docker,dest=<file>.tar`, upload it with
  `actions/upload-artifact`, download it in a job that `needs` the first,
  and `docker load --input` it. Single-platform images only.
  [source: docker-share-image-jobs] This project loads the image first,
  because the check runs on it in the same job, and writes the archive
  with `docker save -o`, which writes the image's layers and the tags
  named; `docker load` restores both images and tags.
  [source: docker-save] [source: docker-load] CI's `image` job is what
  exercises it; no test in the suite can.
- A workflow run restores caches from its own branch or the default
  branch; a pull request's cache is created for its merge ref and "cannot
  be restored by the base branch or other pull requests targeting that
  base branch", and forks' pull requests can read the base branch's
  caches. [source: gh-cache-restrictions] build-push-action's `gha`
  backend is GitHub's cache service [source: docker-gha-cache], so a
  pull request, a fork's included, cannot write what a build on `main`
  reads; jobs on `main` itself can.
- `docker compose up` accepts `--pull always|missing|never` and
  `--no-build` ("Don't build an image, even if it's policy"); the page does
  not say what `never` does. [source: compose-up] With `--no-build --pull
  never` and an image that is not local, `up` fails with `No such image`
  and neither builds nor pulls. [observed: `make image-check
  IMAGE=rpg-tracker:no-such-tag` on Docker Engine 29, 18 December 2026]
- build-push-action builds from the Git context of the triggering ref by
  default and ignores changes earlier steps made, `.dockerignore` handling
  included; `context: .` builds the checkout. [source: build-push-action]
- The `gha` cache backend is Docker's recommended cache inside GitHub
  Actions, within GitHub's limits; it works with the default `docker`
  driver only when the containerd image store is on. build-push-action
  supplies its URL and token itself; a manual `docker buildx` step must be
  given `ACTIONS_RESULTS_URL` and `ACTIONS_RUNTIME_TOKEN`. Its default
  scope is shared, so each image built into it overwrites the last.
  [source: docker-gha-cache]
- Regular `pull_request` runs keep read-write cache access; events such as
  `issue_comment` and `pull_request_target` in the default-branch context,
  and `pull_request: closed` on merge, are read-only by default.
  `ignore-error=true` hides every cache-export error.
  [source: docker-gha-cache-mgmt]
- Build checks run before every build, reported as warnings with exit
  code 0; `--check` or `call: check` runs them without building and fails
  on a violation, and `# check=error=true` makes a normal build fail; in
  GitHub Actions they appear in the pull request's diff view.
  [source: docker-build-checks]
- `docker compose up --wait` exits once the services are running or
  healthy and leaves them running. [source: compose-up] `--wait-timeout`
  has a default of 0, whose meaning is not documented.
  [source: compose-up-yaml]
- With both `build` and `image` on a service and no `pull_policy`, Compose
  tries to pull the image first and builds only if it is missing;
  `pull_policy: never` uses only a local image. [source: compose-build-spec]
  [source: compose-container-spec] Whether a pull that fails on
  authentication, not on "not found", falls through to the build is not
  documented.

### Where the official base images can be pulled from

- Docker Official Images are hosted on Docker Hub; Docker announced copies
  on Amazon ECR Public in a 2021 blog post that also advises using Docker
  Hub addresses when pulling from outside AWS. [source: ecr-public-blog]
- ECR Public allows one unauthenticated pull per second per region and
  500 GB a month without authentication. [source: ecr-public-quotas]
- Google caches frequently pulled Docker Hub images on `mirror.gcr.io`, says
  "Only obtain cached images on mirror.gcr.io by configuring the Docker
  daemon" (a `registry-mirrors` entry), falls back to Docker Hub when an
  image is not cached, and gives no guarantee an image stays cached.
  [source: gcr-mirror]
- On 2026-12-16 the index digests of `python:3.15-slim`, `python:3.13-slim`,
  `node:26-slim` and `node:22-slim` were identical on Docker Hub,
  `public.ecr.aws/docker/library` and `mirror.gcr.io`; the mirror's tag list
  held about 1,220 of Docker Hub's 4,175 python tags. [observed: registry API
  `HEAD .../manifests/<tag>` with the OCI index Accept header on all three,
  and `tags/list`]
- Renovate's Docker docs describe digest updates in Docker Hub terms and
  name neither ECR Public nor `mirror.gcr.io`; its datasource gives release
  timestamps for Docker Hub only. [source: renovate-docker]
  [source: renovate-docker-datasource]
- ghcr.io serves public images anonymously and GitHub documents no pull
  rate limit for it; public package storage and bandwidth are free.
  [source: gh-container-registry] [source: gh-packages-billing]

### The Dockerfile against uv, uvicorn, FastAPI and Docker

- uv offers copying its binary from its distroless image (or a base with
  uv installed) and calls pinning the version, and the digest where builds
  must be reproducible, best practice. [source: uv-docker]
- uv's guide syncs with `--no-editable`, copies only the virtual
  environment into a final stage on the same Python image, and sets
  `UV_PYTHON_DOWNLOADS=0`. [source: uv-docker] uv's example repository
  says the final image must match the builder "as the path to the Python
  executable must be the same". [source: uv-docker-example]
- uv's example for a managed Python installs it under `/python`
  (`UV_PYTHON_INSTALL_DIR`) before the project, "for caching", and copies
  `/python` and the application into `debian:trixie-slim`.
  [source: uv-docker-standalone] uv compiles the standard library of a
  managed Python to bytecode during `uv python install` when
  `UV_COMPILE_BYTECODE` is set; the official `python` image has no compiled
  standard library. [source: uv-docker-0-14]
- `debian:trixie-slim` has no `/etc/ssl` and so no certificate authorities;
  `python:3.15-slim` installs `ca-certificates`, `netbase` and `tzdata` on top
  of it. [observed: `ls /etc/ssl` in `debian:trixie-slim@sha256:faa19aad...`]
  [source: docker-python-slim]
- httpx2, which makes the login's requests, takes the authorities on Linux
  from OpenSSL's compiled-in paths, not from a bundle of its own.
  [source: httpcore2-ssl] uv's managed Python 3.15.3 looks in
  `/etc/ssl/cert.pem` and `/etc/ssl/certs`; with Debian's `ca-certificates`
  installed, an HTTPS request from the image as uid 10001 succeeded.
  [observed: `ssl.get_default_verify_paths()` and `httpx2.get` of
  `https://pypi.org/simple/` in the image of #440, 23 December 2026]
- `uv sync --no-install-project` installs dependencies without the project,
  for layer caching; `--locked` fails when the lockfile is out of date.
  [source: uv-cli]
- `--no-build` makes any operation that needs a source distribution built
  exit with an error, but first-party packages, the project included, are
  still built, and so are editable requirements, "and their build backends
  may run arbitrary Python code"; uv 0.13.7 and 0.14.0 carry the same text.
  [source: uv-cli]
- uv documents `UV_LINK_MODE=copy` only to silence link warnings when a
  cache mount sits on another file system; the Dockerfile has no cache
  mount, so the setting has no stated effect there. [source: uv-docker]
- uv's example sets `PYTHONUNBUFFERED=1` so a crash is not lost in a buffer;
  uvicorn's Docker page and Docker's best practices ask for a non-root user.
  [source: uv-docker-example] [source: uvicorn-docker]
  [source: docker-best-practices]
- The exec form runs the process without a shell; the Dockerfile reference
  says the shell form of `ENTRYPOINT` does not pass `SIGTERM` on, and the
  Compose FAQ says the same of `CMD`, after which Compose waits out its
  10-second grace period. FastAPI asks for the exec form so lifespan
  cleanup runs.
  [source: dockerfile-ref] [source: compose-faq] [source: fastapi-docker]
- A process running as PID 1 ignores signals whose default action would end
  it unless it handles them; `--init` adds a tini-backed init. uvicorn
  installs its own `SIGTERM` handler, which its 0.57.0 source shows and its
  docs do not state. [source: docker-run-ref] [source: uvicorn-server-source]
- When uvicorn has stopped, the lifespan's shutdown included, it puts the
  earlier signal handlers back and raises the signal it got again
  (`capture_signals`). [source: uvicorn-server-source] After a SIGTERM the
  process ended there with status 143: the lifespan had closed, and neither the
  line after `uvicorn.run` nor a `finally` around it ran. [observed: the script
  in the body of #443's fifth pull request, uvicorn 0.57.0, outside a container]
  [pins: tests/api/test_serve_process.py::test_a_stopped_server_has_closed_its_database]
  As process 1 in the notebook's image, after `docker stop`, both ran as well
  and the status was 0. [observed: the same script, Docker 29.9.3] Linux does
  not end process 1 by a signal it does not handle, which would explain it.
- FastAPI recommends one uvicorn process per container when a cluster
  replicates containers, and names a single server run with Docker Compose
  as a case for several workers in one container; uvicorn's Docker page
  prefers letting the orchestrator scale containers. [source: fastapi-docker]
  [source: uvicorn-docker]
- uvicorn's `--proxy-headers` is on by default but trusts forwarded headers
  only from `--forwarded-allow-ips`, which defaults to `$FORWARDED_ALLOW_IPS`
  or else `127.0.0.1` and `::1`; it reads `X-Forwarded-For` and
  `X-Forwarded-Proto` only. [source: uvicorn-settings] So a proxy in
  another container is not trusted unless `FORWARDED_ALLOW_IPS` names it
  (inference).
- A HEALTHCHECK command exits 0 for healthy and 1 for unhealthy; a run past
  `--timeout` counts as a failure, and failures in `--start-period` do not
  count towards `--retries`, while a success in it marks the container
  started. [source: dockerfile-ref]
- This image, with a command that never answers its health check, turned
  `unhealthy` 70 s after its start; Compose's `restart: unless-stopped`
  left it running, for the 100 s it was watched after that. [observed:
  `docker inspect` every second, Docker 29, 23 December 2026]

### Publishing to ghcr.io and updating a compose deployment

- GitHub's tutorial publishes with docker/login-action (`registry: ghcr.io`,
  the job's `GITHUB_TOKEN`), metadata-action and build-push-action, under
  `packages: write`, and attests the image with `actions/attest`
  (`attestations: write`, `id-token: write`). [source: gh-publish-docker]
- A package published from a workflow with `GITHUB_TOKEN` is linked to its
  repository; the documentation says a first package is private, that
  making it public is a manual, irreversible setting, and that a linked
  package inherits the repository's access permissions but not its
  visibility; public ghcr.io packages pull without a login. `GITHUB_TOKEN`
  cannot push into a namespace that already holds an unlinked package.
  [source: gh-container-registry] [source: gh-package-visibility]
- This project's package, linked to a public repository, was public right
  after its first publish: minutes after CI run 50314893773 pushed it, an
  anonymous ghcr.io token fetched the `edge` manifest (HTTP 200) and
  `docker pull` worked after `docker logout`. Observed for this one package
  only; the visibility page's "first package is private" did not hold here. [observed: anonymous token request and
  `docker pull` of `ghcr.io/pvliesdonk/rpg-tracker:edge`, 18 December 2026]
- "If a job fails or is skipped, all jobs that need it are skipped unless
  the jobs use a conditional expression that causes the job to continue."
  [source: gh-workflow-needs] A skip carries past a job that itself ran
  under `always()`: a job needing it, with no status function in its `if`,
  is skipped too (open, labelled a bug). [source: runner-2205] So the
  `publish` job checks `!cancelled()` and the results of `ci-success` and
  `image` explicitly, because `pr-title` and `sign-off` are skipped
  upstream of `CI Success` on every run on `main`.
- A pull of a package that does not exist yet may be refused as `denied`
  rather than `manifest unknown` when the token may write packages.
  [unverified] The first publish settles it; the `publish` job treats
  both as "no edge yet", since a push such a pull refuses would fail the
  same way.
- An attestation gives SLSA v1.0 Build Level 2 and has no value unless
  someone verifies it. [source: gh-attestations] It is verified with `gh
  attestation verify oci://ghcr.io/OWNER/IMAGE:TAG -R OWNER/REPO`, and
  GitHub advises not signing frequent builds that exist only for automated
  testing. [source: gh-attestations-use]
- metadata-action computes tags, labels and annotations and pushes
  nothing; `latest` comes by default from the tag-ref, semver, pep440 and
  match types, not from branch pushes, and its labels include
  `org.opencontainers.image.source`. [source: metadata-action]
- `docker compose pull` fetches images without starting them; `docker
  compose up` recreates a container whose image changed, and `up --pull
  always` pulls first. [source: compose-pull] [source: compose-up]
- `image:` takes a tag or a digest; under `pull_policy: missing`, the
  default without a build section, `latest` is still always pulled.
  [source: compose-container-spec]
- Docker's production page describes an update as rebuilding the image and
  recreating the service (`docker compose build`, then `up --no-deps -d`).
  [source: compose-production] No Docker page found compares that with
  pulling a published image. [unverified] A wider search would settle it.
- Docker's best practices weigh tags (mutable, automatic security fixes)
  against digests (reproducible), and prefer digests moved by a bot's pull
  request. [source: docker-best-practices]

## Where this project departs from the subject

- One uvicorn process, even under a single-server Compose setup where
  FastAPI names several workers as an option: live updates will be held in
  the server's memory ([decision 0003](../../decisions/0003-single-server-process.md)).
- CI builds the image only when its recipe changes on a pull request, or
  what goes into it changes on `main` (`scripts/image_inputs.py`), not on
  every run: the owner counts an unneeded build as waste, and accepted on
  #242 that a Docker Hub outage on the shared runner credential (16
  December 2026) delays such a build. The job loads the image, runs `make
  image-check` on it as it is, and on `main` saves that same image for the
  publishing job ([architecture](../architecture.md), Image).

## Not covered

- Whether `docker compose up --wait` waits for healthy rather than
  running when the image has a HEALTHCHECK, and whether it exits non-zero
  when a container turns unhealthy: the reference documents only exit 1 on
  error. Settle by running it against an image whose health check fails.
- Whether `docker compose up --build` uses the builder set up by
  `setup-buildx-action`, and so the `gha` cache: not documented.
- Whether BuildKit contacts the registry for a `FROM` pinned by digest when
  the image is already local, and so whether a cache avoids Docker Hub:
  not documented; settle by building with the registry blocked.
- Where the hosted runners' Docker Hub credential is configured, and
  whether an unscoped `docker/login-action` step with the project's own
  token replaces it for `docker compose` and `docker build` as login-action's
  README implies: not stated. Settle by a job that logs in and prints the
  docker.io entry of its Docker config.
- Whether `mirror.gcr.io`, set as a daemon `registry-mirrors` entry on a
  runner, serves a BuildKit build of a digest-pinned `FROM`: not
  documented.
