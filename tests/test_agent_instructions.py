# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Agent-instruction surface contract.

AGENTS.md is the single always-loaded instruction file every coding agent
reads; CLAUDE.md is a stub importing it; skills live under .agents/skills/
with .claude/skills/ symlinks for Claude Code.  Claude Code warns above
40 000 characters of always-loaded instructions; the DOMAIN blocks are
the lever when this fails.

Each skill in `SKILLS` below gets a `.claude/skills/<name>` symlink into
`.agents/skills/<name>`; every other entry under `.claude/skills/` is left
alone, except that a symlink there must still resolve to a skill inside
`.agents/skills/` (a stray symlink pointing outside the skills tree would
silently defeat the guard). The one exception is a library's own skill:
`make install-server` runs `library-skills`, which links both
`.agents/skills/<name>` and `.claude/skills/<name>` into the package under
`.venv/`. Those links are gitignored and name the local Python version, so
the test compares their text instead of resolving them.

`.claude/settings.json` enables the plugins the repository expects; each
must come from a marketplace a fresh clone can find, declared there or added
by Claude Code itself (docs/design/reference/claude-code-project-plugins.md).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

# Medium: every test reads the repository's own files, which are the behaviour.
pytestmark = pytest.mark.medium

REPO_ROOT = Path(__file__).resolve().parents[1]
AGENTS_LIMIT = 40_000
# Claude Code adds this marketplace itself on first start
# (docs/design/reference/claude-code-project-plugins.md).
BUILT_IN_MARKETPLACES = frozenset({"claude-plugins-official"})
STUB = (
    "@AGENTS.md\n\nProject instructions live in `AGENTS.md` (domain content between its "
    "`DOMAIN-START` / `DOMAIN-END` markers). This file is only the import; "
    "put content in `AGENTS.md`.\n"
)
SKILLS: tuple[str, ...] = (
    "changing-the-api",
    "filing-issues",
    "grilling",
    "refining",
    "repository-protection",
    "researching-references",
    "roadmapping",
    "self-reviewing",
    "shipping-prs",
    "stacking-prs",
    "writing-tests",
)
LIVE_DOCS = ("AGENTS.md", "CONTRIBUTING.md", "GOVERNANCE.md", "README.md", "REVIEW.md")


def test_agents_md_within_always_loaded_budget() -> None:
    size = len((REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8"))
    assert size <= AGENTS_LIMIT, (
        f"AGENTS.md is {size} chars; Claude Code degrades above {AGENTS_LIMIT}. "
        "Trim the DOMAIN blocks (move detail into docs/ or a project skill under "
        ".agents/skills/)."
    )


def test_claude_md_is_the_stub() -> None:
    assert (REPO_ROOT / "CLAUDE.md").read_text(encoding="utf-8") == STUB, (
        "CLAUDE.md must stay the @AGENTS.md stub; put content in AGENTS.md"
    )


def _claude_skills_dir() -> Path:
    claude_skills = REPO_ROOT / ".claude" / "skills"
    assert claude_skills.is_dir(), f"{claude_skills} does not exist"
    return claude_skills


@pytest.mark.parametrize("name", SKILLS)
def test_skill_link_resolves_into_agents_skills(name: str) -> None:
    entry = _claude_skills_dir() / name
    agents_skills = (REPO_ROOT / ".agents" / "skills").resolve()
    assert entry.exists(), f"{entry} does not exist"
    assert entry.is_symlink(), f"{entry} must be a symlink into .agents/skills/"
    assert entry.resolve().parent == agents_skills, entry
    assert (entry / "SKILL.md").is_file(), f"{entry} does not resolve to a SKILL.md"


def test_no_live_text_names_a_retired_skill() -> None:
    pages = [REPO_ROOT / name for name in LIVE_DOCS]
    for tree in ("docs/contribute", "docs/design"):
        pages += (REPO_ROOT / tree).rglob("*.md")
    pages += [page for page in (REPO_ROOT / ".github").rglob("*") if page.is_file()]
    for name in SKILLS:
        pages += (REPO_ROOT / ".agents" / "skills" / name).rglob("*.md")
    stale = [page for page in pages if "authoring-issues-prs" in page.read_text(encoding="utf-8")]
    assert stale == []


def _is_library_link(link: Path) -> bool:
    """Tell whether a skill link points into the installed packages under `.venv/`."""
    return link.is_symlink() and link.readlink().parts[:3] == ("..", "..", ".venv")


def test_other_claude_skills_only_constrained_when_symlinked() -> None:
    claude_skills = _claude_skills_dir()
    agents_skills = REPO_ROOT / ".agents" / "skills"
    for entry in claude_skills.iterdir():
        # Listed skills have their own test; real directories are left alone.
        if entry.name in SKILLS or not entry.is_symlink():
            continue
        library = agents_skills / entry.name
        if _is_library_link(library):
            assert entry.readlink() == library.readlink(), (
                f"{entry} does not link where {library} does"
            )
            continue
        assert entry.resolve().parent == agents_skills.resolve(), (
            f"{entry} is a symlink but does not resolve inside .agents/skills/"
        )
        assert (entry / "SKILL.md").is_file(), f"{entry} does not resolve to a SKILL.md"


def test_settings_name_each_plugin_marketplace() -> None:
    settings = json.loads((REPO_ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    declared = BUILT_IN_MARKETPLACES | set(settings.get("extraKnownMarketplaces", {}))
    plugins = settings.get("enabledPlugins", {})
    assert plugins, ".claude/settings.json enables no plugin"
    for plugin in plugins:
        assert re.fullmatch(r"[^@]+@[^@]+", plugin), f"{plugin} is not in name@marketplace form"
        _, _, marketplace = plugin.partition("@")
        assert marketplace in declared, (
            f"{plugin} comes from a marketplace .claude/settings.json does not declare; "
            "add it to extraKnownMarketplaces so a fresh clone can install the plugin"
        )
