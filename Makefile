# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT

# One documented way to run each gate, and all of them. `make check` is what
# a change must pass before it is pushed.

.DEFAULT_GOAL := help

.PHONY: help
help: ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/' | expand -t 12

.PHONY: install
install: ## Install the locked dependencies
	uv sync --locked

.PHONY: lint
lint: ## Lint and check formatting
	uv run ruff check .
	uv run ruff format --check .

.PHONY: format
format: ## Apply lint fixes and formatting
	uv run ruff check --fix .
	uv run ruff format .

.PHONY: types
types: ## Check types
	uv run mypy

.PHONY: test
test: ## Run the tests with coverage
	uv run pytest --cov --cov-report=term-missing --cov-report=xml

.PHONY: coverage
coverage: test ## Hold the coverage floors: statements, branches and changed lines
	@# One recipe line, so that a missed total floor does not stop the
	@# changed-line check from running and naming its own failure.
	@total=0; changed=0; \
	uv run python -m scripts.check_coverage coverage.xml --min-lines 90 --min-branches 80 || total=$$?; \
	uv run diff-cover coverage.xml --compare-branch=origin/main --fail-under=90 || changed=$$?; \
	[ $$total -eq 0 ] && [ $$changed -eq 0 ]

.PHONY: check
check: lint types coverage ## Run every gate
