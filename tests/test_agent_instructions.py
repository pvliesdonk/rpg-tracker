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
"""

from __future__ import annotations

from pathlib import Path

import pytest

# Medium: every test reads the repository's own files, which are the behaviour.
pytestmark = pytest.mark.medium

REPO_ROOT = Path(__file__).resolve().parents[1]
AGENTS_LIMIT = 40_000
STUB = (
    "@AGENTS.md\n\nProject instructions live in `AGENTS.md` (domain content between its "
    "`DOMAIN-START` / `DOMAIN-END` markers). This file is only the import; "
    "put content in `AGENTS.md`.\n"
)
SKILLS: tuple[str, ...] = (
    "authoring-issues-prs",
    "changing-the-api",
    "repository-protection",
    "researching-references",
    "roadmapping",
    "self-reviewing",
    "stacking-prs",
)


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
