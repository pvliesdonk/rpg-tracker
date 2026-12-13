# Server slice with its gates: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A minimal Python server exists, and every server-side gate (lint, format, types, sized tests, coverage floors) has something real to check and has been seen failing.

**Architecture:** The repository root is the Python project. `src/rpg_tracker/domain/` holds pure rules and imports no framework; `src/rpg_tracker/api/` holds the FastAPI application, built by a factory. Tests are sized with the test-practice plugin's guard; API tests call the application in-process, without a thread or a socket, so they stay small.

**Tech stack:** Python 3.14, uv (with the `uv_build` backend), FastAPI, pytest 9, Ruff, mypy, coverage.py, diff-cover, GNU make.

**Spec:** `docs/superpowers/specs/2026-12-13-repo-foundation-design.md`, section 7 (Server, The thin slice, Tests). Issue: #16.

**Skills to load while executing:** `test-practice:setting-up-tests` (this plan is its "adopt" step; its piece list was approved with the design), `test-practice:writing-tests` before any test, `superpowers:test-driven-development`.

## Global constraints

- Branch `feat/server-slice`. It is cut from `docs/roadmap-and-design` because it edits `AGENTS.md`, which PR #14 adds. Open the pull request against `main` once #14 is merged; until then, against `docs/roadmap-and-design`.
- Every commit: conventional subject, `git commit -s`, and the `Co-Authored-By` trailer.
- Every file this plan creates starts with the two header lines below, in the file's comment syntax. The copied plugin asset is the exception: it is copied unchanged.

  ```
  # SPDX-FileCopyrightText: 2026 Peter van Liesdonk
  # SPDX-License-Identifier: MIT
  ```

- Coverage floors: 90% of statements and 80% of branches in total; 90% on changed lines. Never lowered.
- Every test carries exactly one of `small`, `medium`, `large`. Write a small test unless the behaviour under test is itself I/O.
- Complexity limits apply to all code: cyclomatic complexity 10, 5 arguments, 12 branches, 6 returns, 50 statements.
- Domain code (`src/rpg_tracker/domain/`) imports nothing from FastAPI, Starlette or Pydantic. The checker for this is issue #19; this plan only keeps to it.
- No product behaviour: no database, no authentication, no campaigns.
- Facts established by a throwaway spike on 13 December 2026, which the executor should rely on:
  - pytest 9.2 reads the native `[tool.pytest]` table with `strict = true`.
  - Starlette's `TestClient` starts a thread, so the small-test guard fails it. It also warns unless `httpx2` is installed.
  - `httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app))` with `@pytest.mark.anyio` passes the guard.
  - Ruff's `CPY001` enforces the header with `notice-rgx = "SPDX-FileCopyrightText: \\d{4} "`.
  - `coverage.xml` carries `line-rate` and `branch-rate` on its root element; with no branches, `branch-rate` is `1`.

## Review focus

Inputs the spec implies and a person would meet; each has a test in the task named.

1. A request to an unknown path under `/api` gets a JSON 404, never an HTML page. A later milestone detects an expired login by a non-API response (Task 3).
2. A wrong method on a known path gets a JSON 405 (Task 3).
3. `fold` on text with no case or no accents (Cyrillic, digits, the empty string) returns something sensible and is idempotent (Task 2).
4. The coverage check on a report with no branches at all passes the branch floor rather than dividing by zero (Task 4).
5. The coverage check on a file that is not a coverage report exits non-zero with a one-line message, not a traceback (Task 4).

---

## File structure

| Path | Responsibility |
|---|---|
| `pyproject.toml`, `uv.lock`, `.python-version` | Project metadata, dependencies, and every tool's configuration |
| `.gitignore` | Environments, caches, coverage output |
| `Makefile` | The one documented way to run each gate and all of them |
| `src/rpg_tracker/__init__.py` | `__version__`, read from the installed package metadata |
| `src/rpg_tracker/domain/text.py` | `fold`: the case- and accent-insensitive form of a text |
| `src/rpg_tracker/api/schemas.py` | `VersionInfo` |
| `src/rpg_tracker/api/app.py` | `create_app` and the version route |
| `scripts/check_coverage.py` | The two coverage floors, read from `coverage.xml` |
| `conftest.py` | Loads the test-practice plugins |
| `tests/support/size_guard.py` | Plugin asset, copied unchanged |
| `tests/fakes/` | Shared fakes; empty for now |
| `tests/domain/`, `tests/api/`, `tests/scripts/` | Tests, mirroring the source |
| `AGENTS.md`, `README.md` | Testing section; developer quick start |

Each of `src/rpg_tracker/domain`, `src/rpg_tracker/api`, `scripts`, `tests` and the `tests` subdirectories gets an `__init__.py` holding the header and a one-line docstring.

---

### Task 1: Project, lint and type gates

**Files:**
- Create: `pyproject.toml`, `.python-version`, `.gitignore`, `Makefile`, `src/rpg_tracker/__init__.py`, `uv.lock` (generated)

**Interfaces:**
- Produces: `rpg_tracker.__version__: str`; make targets `install`, `lint`, `format`, `types`, `check`.

- [ ] **Step 1: Write `pyproject.toml`**

  - `[project]`: `name = "rpg-tracker"`, `version = "0.0.0"`, `description = "A self-hosted, shared notebook for a tabletop roleplaying group"`, `license = "MIT"`, `license-files = ["LICENSE"]`, `authors = [{ name = "Peter van Liesdonk" }]`, `requires-python = ">=3.14"`, `readme = "README.md"`.
  - `[build-system]`: `uv_build`, with the version range `uv init --package` writes for the installed uv.
  - Runtime dependencies, added with `uv add`: `fastapi`, `uvicorn`.
  - Dev group, added with `uv add --dev`: `pytest`, `pytest-randomly`, `pytest-timeout`, `pytest-cov`, `diff-cover`, `ruff`, `mypy`, `httpx2`.
  - `[tool.ruff]`: `line-length = 100`, `extend-exclude = ["tests/support"]` (the asset is copied unchanged and keeps its own style).
  - `[tool.ruff.lint]`: `select = ["ALL"]`; `ignore = ["COM812", "D203", "D213"]`, each with a comment giving its reason (formatter conflict; the two docstring rules that contradict the Google convention).
  - `[tool.ruff.lint.pydocstyle] convention = "google"`.
  - `[tool.ruff.lint.flake8-copyright] notice-rgx = "SPDX-FileCopyrightText: \\d{4} "`.
  - `[tool.ruff.lint.mccabe] max-complexity = 10`; `[tool.ruff.lint.pylint] max-args = 5, max-branches = 12, max-returns = 6, max-statements = 50`.
  - `[tool.ruff.lint.per-file-ignores]` for `"tests/**/*.py"`: `S101` (assert is how pytest asserts), `PLR2004` (literal expected values), `D103` (a test's name is its documentation). Nothing else; add a rule here only with a reason beside it.
  - `[tool.mypy]`: `strict = true`, `files = ["src", "tests", "scripts", "conftest.py"]`.

- [ ] **Step 2: Write `src/rpg_tracker/__init__.py`**

  `__version__: str`, from `importlib.metadata.version("rpg-tracker")`. No fallback: an uninstalled package is an error worth seeing.

- [ ] **Step 3: Write `.python-version` (`3.14`), `.gitignore` and the `Makefile`**

  `.gitignore`: `.venv/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`, `.coverage`, `coverage.xml`, `htmlcov/`, `dist/`.

  `Makefile` targets, each a phony target with a `##` description, plus a default `help` target that lists them:

  | Target | Runs |
  |---|---|
  | `install` | `uv sync --locked` |
  | `lint` | `uv run ruff check .` then `uv run ruff format --check .` |
  | `format` | `uv run ruff check --fix .` then `uv run ruff format .` |
  | `types` | `uv run mypy` |
  | `check` | `lint`, `types` (Tasks 2 and 4 add `test` and `coverage`) |

- [ ] **Step 4: Verify the gates pass**

  Run: `make install && make check`
  Expected: Ruff reports "All checks passed!", the format check reports nothing to reformat, mypy reports "Success".

- [ ] **Step 5: See each gate fail, then undo**

  Record the failing output for the pull request, then delete the change:
  - lint: a file `src/rpg_tracker/scratch.py` containing `import os` → `F401`.
  - header: the same file without the header lines → `CPY001`.
  - format: a line with two spaces around `=` → "would reformat".
  - types: `def f(x): return x` in that file → mypy "missing a type annotation".

- [ ] **Step 6: Commit**

  `build: add Python project with lint and type gates`. Include this plan file in the commit.

---

### Task 2: Sized tests and the first domain rule

**Files:**
- Create: `conftest.py`, `tests/__init__.py`, `tests/support/__init__.py`, `tests/support/size_guard.py` (copied), `tests/fakes/__init__.py`, `tests/domain/__init__.py`, `tests/domain/test_text.py`, `src/rpg_tracker/domain/__init__.py`, `src/rpg_tracker/domain/text.py`
- Modify: `pyproject.toml` (pytest and coverage tables), `Makefile` (`test`)

**Interfaces:**
- Produces: `rpg_tracker.domain.text.fold(text: str) -> str`; make target `test`, which writes `coverage.xml`.

- [ ] **Step 1: Adopt the test-practice pieces**

  - Copy `size_guard.py` from the plugin's `skills/setting-up-tests/assets/pytest/` to `tests/support/`, unchanged.
  - Root `conftest.py`: `pytest_plugins = ["tests.support.size_guard"]` and nothing else.
  - `[tool.pytest]` from the plugin's `pyproject-snippet.toml`, with these differences: `addopts = ["-ra"]` and no `quarantine` marker (no scheduled run exists yet); no `large_fixtures` or `large_markers` (nothing large exists yet); `pythonpath = ["."]`; `require_size = true`.
  - `[tool.coverage.run]`: `branch = true`, `source = ["src/rpg_tracker"]`, `relative_files = true`. Task 4 adds `"scripts"` when that directory exists.
  - `[tool.coverage.report]`: `fail_under = 90`, `show_missing = true`, and `exclude_also = ["if TYPE_CHECKING:"]`.
  - `Makefile`: `test` runs `uv run pytest --cov --cov-report=term-missing --cov-report=xml`; add it to `check`.

- [ ] **Step 2: Write the failing tests for `fold`**

  In `tests/domain/test_text.py`, all marked `small`:

  ```python
  @pytest.mark.parametrize(
      ("text", "expected"),
      [
          ("Mira", "mira"),  # case
          ("Éowyn", "eowyn"),  # precomposed accent
          ("E\u0301owyn", "eowyn"),  # combining accent
          ("Straße", "strasse"),  # full case folding, not lower()
          ("ﬁre", "fire"),  # compatibility ligature
          ("Жар-птица", "жар-птица"),  # a script with case and no accents
          ("12 arrows", "12 arrows"),  # nothing to fold
          ("", ""),
      ],
  )
  def test_fold_ignores_case_and_accents(text: str, expected: str) -> None:
      assert fold(text) == expected


  @pytest.mark.parametrize("text", ["Éowyn", "Straße", "ﬁre", "İstanbul", "\u0301"])
  def test_fold_is_idempotent(text: str) -> None:
      assert fold(fold(text)) == fold(text)
  ```

- [ ] **Step 3: Run them and see them fail**

  Run: `uv run pytest tests/domain -q`
  Expected: collection error, `rpg_tracker.domain.text` not found.

- [ ] **Step 4: Implement `fold(text: str) -> str` in `src/rpg_tracker/domain/text.py`**

  Case-fold, decompose with NFKD, drop combining marks, and repeat until the result stops changing (one pass is not idempotent for every input; the idempotence test decides). Standard library only. The docstring says what it is for: matching and sorting names without regard to case or accents.

- [ ] **Step 5: Run the tests and see them pass**

  Run: `make test`
  Expected: all pass; the run prints its random seed; coverage of `domain/text.py` is 100%.

- [ ] **Step 6: Prove each guard, then delete the throwaway test**

  Add one throwaway test at a time to `tests/domain/test_text.py`, run `uv run pytest tests/domain -q`, record the failure message, delete it:
  - a `small` test that calls `time.sleep(0)` → "small test slept";
  - a test with no size mark → the `require_size` collection error;
  - a `small` test that calls `warnings.warn("x", DeprecationWarning)` → fails with the warning as an error;
  - a test marked `@pytest.mark.smal` → the strict-markers error.

- [ ] **Step 7: Commit**

  `test: add sized tests with the small-test guard and the first domain rule`

---

### Task 3: The version endpoint

**Files:**
- Create: `src/rpg_tracker/api/__init__.py`, `src/rpg_tracker/api/schemas.py`, `src/rpg_tracker/api/app.py`, `tests/api/__init__.py`, `tests/api/conftest.py`, `tests/api/test_version.py`

**Interfaces:**
- Consumes: `rpg_tracker.__version__`.
- Produces: `rpg_tracker.api.app.create_app() -> fastapi.FastAPI`; `rpg_tracker.api.schemas.VersionInfo` with fields `name: str` and `version: str`; route `GET /api/version`. The API description is served at `/api/openapi.json` and the interactive pages at `/api/docs`, so that everything the server answers itself sits under `/api` and the client owns every other path.

- [ ] **Step 1: Write the fixtures**

  `tests/api/conftest.py`:
  - `anyio_backend() -> str` returning `"asyncio"`.
  - `client() -> AsyncIterator[httpx2.AsyncClient]`: an `httpx2.AsyncClient` over `httpx2.ASGITransport(app=create_app())` with `base_url="http://testserver"`.

- [ ] **Step 2: Write the failing tests**

  In `tests/api/test_version.py`, each marked `small` and `anyio`:

  ```python
  async def test_version_reports_name_and_installed_version(client: httpx2.AsyncClient) -> None:
      response = await client.get("/api/version")
      assert response.status_code == 200
      assert response.json() == {"name": "rpg-tracker", "version": version("rpg-tracker")}


  async def test_unknown_api_path_is_a_json_404(client: httpx2.AsyncClient) -> None:
      response = await client.get("/api/nope")
      assert response.status_code == 404
      assert response.headers["content-type"] == "application/json"


  async def test_wrong_method_is_a_json_405(client: httpx2.AsyncClient) -> None:
      response = await client.post("/api/version")
      assert response.status_code == 405
      assert response.headers["content-type"] == "application/json"


  async def test_api_description_names_the_version_route(client: httpx2.AsyncClient) -> None:
      response = await client.get("/api/openapi.json")
      assert response.status_code == 200
      assert "/api/version" in response.json()["paths"]
  ```

  `version` here is `importlib.metadata.version`.

- [ ] **Step 3: Run them and see them fail**

  Run: `uv run pytest tests/api -q`
  Expected: import error, `rpg_tracker.api.app` not found.

- [ ] **Step 4: Implement `VersionInfo` and `create_app()`**

  `create_app` builds a `FastAPI` with `title="rpg-tracker"`, `version=__version__`, `openapi_url="/api/openapi.json"`, `docs_url="/api/docs"`, `redoc_url=None`, and one `GET /api/version` route with `VersionInfo` as its return type. The route handler is `async` and has no dependencies.

- [ ] **Step 5: Run the tests and see them pass**

  Run: `make check`
  Expected: all pass under the small-test guard; coverage of `src/rpg_tracker/api/` is 100%.

- [ ] **Step 6: See the server answer for real**

  Run: `uv run uvicorn rpg_tracker.api.app:create_app --factory --port 8765` in the background, then `curl -s http://127.0.0.1:8765/api/version`; stop the server.
  Expected: `{"name":"rpg-tracker","version":"0.0.0"}`.

- [ ] **Step 7: Commit**

  `feat: add the version endpoint`

---

### Task 4: Coverage floors

**Files:**
- Create: `scripts/__init__.py`, `scripts/check_coverage.py`, `tests/scripts/__init__.py`, `tests/scripts/test_check_coverage.py`
- Modify: `Makefile` (`coverage`, `check`), `pyproject.toml` (add `"scripts"` to the coverage `source`)

**Interfaces:**
- Produces: `scripts.check_coverage.evaluate(report_xml: str, *, min_lines: float, min_branches: float) -> list[str]`, returning one message per floor missed and an empty list when both hold; `scripts.check_coverage.main(argv: Sequence[str] | None = None) -> int`, with arguments `path`, `--min-lines` and `--min-branches` (percentages); make target `coverage`.

  Why a script: coverage.py's `fail_under` is one figure for lines and branches combined, and the design sets the two floors separately.

- [ ] **Step 1: Write the failing tests**

  In `tests/scripts/test_check_coverage.py`. A helper `report(line_rate: str, branch_rate: str, branches_valid: str = "10") -> str` builds a minimal `<coverage …/>` element.

  ```python
  @pytest.mark.small
  def test_both_floors_met_reports_nothing() -> None:
      assert evaluate(report("0.90", "0.80"), min_lines=90, min_branches=80) == []


  @pytest.mark.small
  def test_statement_floor_missed_is_named() -> None:
      assert evaluate(report("0.899", "1"), min_lines=90, min_branches=80) == [
          "statements: 89.9% is below the floor of 90%"
      ]


  @pytest.mark.small
  def test_branch_floor_missed_is_named() -> None:
      assert evaluate(report("1", "0.75"), min_lines=90, min_branches=80) == [
          "branches: 75.0% is below the floor of 80%"
      ]


  @pytest.mark.small
  def test_a_report_without_branches_meets_the_branch_floor() -> None:
      assert evaluate(report("1", "0", branches_valid="0"), min_lines=90, min_branches=80) == []


  @pytest.mark.small
  def test_text_that_is_not_a_coverage_report_is_refused() -> None:
      with pytest.raises(ValueError, match="not a coverage report"):
          evaluate("<html/>", min_lines=90, min_branches=80)


  @pytest.mark.medium  # the file on disk is the behaviour: main() reads a path
  def test_main_exits_nonzero_and_prints_each_missed_floor(
      tmp_path: Path, capsys: pytest.CaptureFixture[str]
  ) -> None:
      path = tmp_path / "coverage.xml"
      path.write_text(report("0.5", "0.5"))
      assert main([str(path), "--min-lines", "90", "--min-branches", "80"]) == 1
      assert capsys.readouterr().err.splitlines() == [
          "statements: 50.0% is below the floor of 90%",
          "branches: 50.0% is below the floor of 80%",
      ]


  @pytest.mark.medium
  def test_main_reports_an_unreadable_report_in_one_line(
      tmp_path: Path, capsys: pytest.CaptureFixture[str]
  ) -> None:
      path = tmp_path / "coverage.xml"
      path.write_text("not xml")
      assert main([str(path), "--min-lines", "90", "--min-branches", "80"]) == 2
      assert capsys.readouterr().err.count("\n") == 1
  ```

  Add one more medium test: `main` returns `0` and prints nothing to stderr when both floors hold.

- [ ] **Step 2: Run them and see them fail**

  Run: `uv run pytest tests/scripts -q`
  Expected: import error.

- [ ] **Step 3: Implement `evaluate` and `main`**

  Standard library only. Parse with `xml.etree.ElementTree`; the report is produced locally by coverage.py, so it is trusted input, and the Ruff `S314` finding is silenced on that line with that reason. Malformed XML and a root element other than `coverage` both raise `ValueError("not a coverage report: …")` from `evaluate`; `main` turns that into exit code 2 and one line on stderr.

- [ ] **Step 4: Wire the floors into `make`**

  `coverage` depends on `test` and runs:
  - `uv run python -m scripts.check_coverage coverage.xml --min-lines 90 --min-branches 80`
  - `uv run diff-cover coverage.xml --compare-branch=origin/main --fail-under=90`

  `check` becomes `lint types coverage`.

- [ ] **Step 5: Run everything**

  Run: `make check`
  Expected: every gate passes; diff-cover reports at least 90% on changed lines.

- [ ] **Step 6: See each floor fail, then undo**

  Record the output for the pull request:
  - total floor: move `tests/domain/test_text.py` out of the tree temporarily → `make coverage` fails on `fail_under` and on the statement floor;
  - branch floor: run the script by hand on the real report with `--min-branches 101` → exit 1 naming branches;
  - changed lines: add an untested function to `src/rpg_tracker/domain/text.py` → diff-cover fails.

- [ ] **Step 7: Commit**

  `test: enforce the statement, branch and changed-line coverage floors`

---

### Task 5: Record it and open the pull request

**Files:**
- Modify: `AGENTS.md` (Testing section, Conventions), `README.md` (development quick start; only if PR #37 has merged, otherwise leave the README to a follow-up noted in the pull request)

- [ ] **Step 1: Write the Testing section in `AGENTS.md`**

  Use the shape in the `setting-up-tests` skill, section 6, with facts only:
  - fast run `make test`, full run `make check`;
  - sizes and the guard; every test must carry a size: yes;
  - large tests: none yet, auto-marking not adopted;
  - fakes: `tests/fakes/`, empty;
  - random order on; warnings are errors; timeout 300 s;
  - quarantine: not adopted, no scheduled run yet; property tests: not adopted yet;
  - coverage floors and where each is enforced;
  - API tests call the application in-process with `httpx2` and `anyio`, never `TestClient`, which starts a thread;
  - CI: expected, not yet wired (#23);
  - plugin asset version 1.0.0 in `tests/support/`.

  End with: "Load the `writing-tests` skill before writing or changing a test."

- [ ] **Step 2: Add a short Conventions section to `AGENTS.md`**

  Only what this change makes true: `make check` before every push; the file header; conventional commit subjects with sign-off; domain code imports no framework. Replace the sentence "Nothing is built yet".

- [ ] **Step 3: Verify from a clean state**

  Commit first, then clone the branch into a new temporary directory and run `make install && make check` there. Do not clean the working tree in place.
  Expected: everything passes from a fresh clone.

- [ ] **Step 4: Commit, push, open a draft pull request**

  `docs: record the testing conventions for agents`. The pull request closes #16 and its body lists, per gate, the throwaway change and the failure message recorded in Tasks 1, 2 and 4, and for each new test one line: the condition, its size, its double.

  Also note in the body, as findings for later issues: the `httpx2` requirement (a candidate reference page), and that Ruff's `CPY001` already enforces the header for Python (input for #26).
