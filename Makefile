# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT

# One documented way to run each gate, and all of them. `make check` is what
# a change must pass before it is pushed.
#
# Each gate has one target per side (`lint-server`, `lint-client`), which is
# what CI runs, and one target for both (`lint`).

# Two client targets write the same generated files, so nothing here runs
# side by side.
.NOTPARALLEL:

.DEFAULT_GOAL := help

.PHONY: help
help: ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/' | expand -t 18

.PHONY: install install-server install-client install-hooks install-browser
install: install-server install-client install-hooks ## Install both sides' locked dependencies and the git hooks
install-server: ## Install the server's locked dependencies
	uv sync --locked
install-client: ## Install the client's locked dependencies
	cd client && npm ci
	@# For an editor: the gates below generate these files themselves.
	cd client && npm run generate
install-hooks: install-server ## Install the git hooks of lefthook.yml (not run in CI)
	@# Writes to the hooks directory every worktree of this clone shares.
	uv run lefthook install
install-browser: ## Install the Chromium the browser tests run in (CI installs it with its system libraries)
	cd client && npx --no-install playwright install --only-shell chromium

.PHONY: serve-api serve-client
serve-api: ## Run the server on port 8000, where the client's dev server sends /api
	uv run uvicorn --factory rpg_tracker.api.app:create_app --port 8000
serve-client: ## Run the client's dev server, which sends /api to API_PROXY_TARGET (default http://127.0.0.1:8000)
	cd client && npm run dev

.PHONY: lint lint-server lint-client
lint: lint-server lint-client ## Lint and check formatting on both sides
lint-server: ## Lint the server and check its formatting
	uv run ruff check .
	uv run ruff format --check .
lint-client: ## Lint the client and check its formatting
	cd client && npm run lint

.PHONY: format
format: ## Apply lint fixes and formatting on both sides
	uv run ruff check --fix .
	uv run ruff format .
	cd client && npm run format

.PHONY: types types-server types-client
types: types-server types-client ## Check types on both sides
types-server: ## Check the server's types
	uv run mypy
types-client: ## Check the client's types
	cd client && npm run check

.PHONY: boundary boundary-server boundary-client
boundary: boundary-server boundary-client ## Run both boundary checks (lint-client checks the client's imports)
boundary-server: ## Check that the server's domain imports only the standard library and itself
	uv run python -m scripts.check_boundary src/rpg_tracker/domain
boundary-client: ## Check that the client's domain uses no browser or Node API (lint-client checks its imports)
	cd client && npm run boundary

.PHONY: test test-server test-client
test: test-server test-client ## Run the tests of both sides
test-server: ## Run the server's tests with coverage
	uv run pytest --cov --cov-report=term-missing --cov-report=xml
test-client: ## Run the client's tests
	cd client && npm test

.PHONY: test-browser
test-browser: ## Run the browser tests: the built page and the server, in Chromium at phone width
	cd client && npm run test:browser

.PHONY: coverage coverage-server coverage-client
coverage: coverage-server coverage-client ## Hold the coverage floors on both sides
coverage-server: test-server ## Hold the server's floors: statements, branches and changed lines
	@# One recipe line, so that a missed total floor does not stop the
	@# changed-line check from running and naming its own failure.
	@total=0; changed=0; \
	uv run python -m scripts.check_coverage coverage.xml --min-lines 90 --min-branches 80 || total=$$?; \
	uv run diff-cover coverage.xml --compare-branch=origin/main --fail-under=90 || changed=$$?; \
	[ $$total -eq 0 ] && [ $$changed -eq 0 ]
coverage-client: ## Hold the client's floors: statements, branches and changed lines
	@# One recipe line, for the same reason. Vitest holds the two total
	@# floors itself (thresholds in vite.config.ts). The changed-line check
	@# passes when it finds none of its files in the report, so a report
	@# that names no client file is refused here; and Vitest writes no
	@# report at all when a test fails.
	@total=0; changed=0; report=client/coverage/cobertura-coverage.xml; \
	(cd client && npm run test:coverage) || total=$$?; \
	if [ ! -f $$report ]; then \
	  echo "coverage-client: no coverage report was written (a test failed), so the changed-line floor was not checked" >&2; changed=1; \
	elif ! grep -q 'filename="client/src/' $$report; then \
	  echo "coverage-client: the report names no file as client/src/..., so the changed-line check would see nothing" >&2; changed=1; \
	else \
	  uv run diff-cover $$report --compare-branch=origin/main --fail-under=90 || changed=$$?; \
	fi; \
	[ $$total -eq 0 ] && [ $$changed -eq 0 ]

# The client's API types, generated from the server's API description. The
# description itself is not committed: it carries the package version, which
# the types do not, so a version bump changes nothing here. It and the
# generator's raw output go to a scratch directory that git ignores.
API_SCHEMA := client/src/lib/api/generated/schema.ts
API_SCRATCH := client/.svelte-kit/api-contract

# Write the API types generated from the server's description to file $(1),
# with the two header lines every source file carries.
define generate-api-schema
mkdir -p $(API_SCRATCH) && \
uv run python -m scripts.export_openapi > $(API_SCRATCH)/openapi.json && \
(cd client && npx --no-install --loglevel=warn openapi-typescript .svelte-kit/api-contract/openapi.json -o .svelte-kit/api-contract/raw.ts >/dev/null) && \
{ printf '%s\n' '// SPDX-FileCopyrightText: 2026 Peter van Liesdonk' '// SPDX-License-Identifier: MIT' ''; cat $(API_SCRATCH)/raw.ts; } > $(1)
endef

# The generator is a client dependency: without it, npx would fail with a
# message that does not say what to do.
.PHONY: api-generator
api-generator:
	@test -x client/node_modules/.bin/openapi-typescript || { \
	  echo "the API client's generator is not installed; run 'make install-client' first" >&2; exit 1; }

.PHONY: api-client contract
api-client: api-generator ## Regenerate the client's API types from the server's API description
	@$(call generate-api-schema,$(API_SCHEMA))
contract: api-generator ## Fail when the client's API types differ from what the server's API description gives
	@$(call generate-api-schema,$(API_SCRATCH)/schema.ts) && \
	if ! diff -u --label '$(API_SCHEMA) (as it is)' --label '$(API_SCHEMA) (as generated)' $(API_SCHEMA) $(API_SCRATCH)/schema.ts; then \
	  echo "contract: the client's API types do not match the server's API; run 'make api-client' and commit the result" >&2; \
	  exit 1; \
	fi

.PHONY: build-client
build-client: ## Build the client and check that it is a single-page build
	cd client && npm run build
	@# The page that answers every path the build does not know.
	test -f client/build/200.html

.PHONY: references
references: ## Check the reference pages and their bundle in docs/design/reference/
	@# A page whose stale_after has come is marked RE-RESEARCH; it fails only with --strict.
	uv run python -m scripts.check_references

.PHONY: skills
skills: ## Check that the skills library-skills installed still match the installed packages
	@# A broken link (after a Python or package update) is repaired by
	@# `uv run library-skills --claude --yes --no-tool-skill`.
	uv run library-skills --claude --check

.PHONY: pr-title
pr-title: ## Check that PR_TITLE is a Conventional Commit subject (CI runs it on pull requests)
	uv run python -m scripts.check_pr_title "$$PR_TITLE"

.PHONY: audit audit-server audit-client
audit: audit-server audit-client ## Look up the locked dependencies of both sides in vulnerability databases
audit-server: ## Audit uv.lock (uv's audit command, a preview feature in this uv)
	uv audit --locked --preview-features audit-command
audit-client: ## Audit client/package-lock.json
	cd client && npm audit

# The commits a secret scan reads: by default, those on this branch and not on
# main (origin/main when it has been fetched, the local main otherwise). CI
# passes the range of the pull request or push.
SECRETS_RANGE ?= $(shell git rev-parse --verify -q origin/main >/dev/null && echo origin/main || echo main)..HEAD
# gitleaks v8.30.1, pinned by digest.
GITLEAKS_IMAGE := ghcr.io/gitleaks/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f

.PHONY: secrets
secrets: ## Scan the commits in SECRETS_RANGE for secrets (needs Docker)
	@# The repository is mounted at its own path, read-only, and so is its
	@# common git directory, so that a git worktree resolves too. The
	@# container runs as another user, so git is told to trust the mount.
	@common="$$(realpath "$$(git rev-parse --git-common-dir)")"; \
	docker run --rm -v "$(CURDIR):$(CURDIR):ro" -v "$$common:$$common:ro" \
	  -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0='*' \
	  $(GITLEAKS_IMAGE) git "$(CURDIR)" --redact --no-banner --verbose --log-opts="$(SECRETS_RANGE)"

.PHONY: check-renovate
# The Renovate release whose validator checks the file. Mend's hosted app
# runs a release of Mend's choosing; a custom manager in renovate.json5 moves
# this line to each new minor or patch release on npm once it is three days
# old, and offers a major one to the owner.
RENOVATE_VERSION := 45.38.0
check-renovate: ## Validate Renovate's settings in renovate.json5
	npx --yes --package renovate@$(RENOVATE_VERSION) -- renovate-config-validator --strict

.PHONY: check
check: lint types boundary coverage contract build-client references skills check-renovate ## Run every gate
