---
type: Reference
title: Claude Code plugins a repository declares
description: How a repository's .claude/settings.json names the plugins and marketplaces it expects, what a fresh clone does with them, and what a code intelligence plugin needs on the machine.
subject_version: "Claude Code documentation as published on code.claude.com on 2026-12-15"
valid_for: "Claude Code 2.x; the documentation carries no version, so the date is the expiry condition"
generated:
  by: process:researching-references
  at: 2026-12-15T20:10:00+01:00
stale_after: 2027-06-15T20:10:00+01:00
verified:
  - by: process:researching-references
    at: 2026-12-15T20:40:00+01:00
status: stable
sources:
  - id: settings
    title: Claude Code settings
    resource: https://code.claude.com/docs/en/settings
    accessed: 2026-12-15
  - id: settings-reference
    title: Settings reference (enabledPlugins, extraKnownMarketplaces)
    resource: https://code.claude.com/docs/en/settings-reference
    accessed: 2026-12-15
  - id: loading
    title: How plugins load
    resource: https://code.claude.com/docs/en/plugins/loading
    accessed: 2026-12-15
  - id: org
    title: Plugins for an organization (Require plugins per repository)
    resource: https://code.claude.com/docs/en/plugins/org
    accessed: 2026-12-15
  - id: discover
    title: Discover and install plugins
    resource: https://code.claude.com/docs/en/discover-plugins
    accessed: 2026-12-15
  - id: anthropic-marketplaces
    title: Anthropic's marketplaces
    resource: https://code.claude.com/docs/en/plugins/anthropic-marketplaces
    accessed: 2026-12-15
  - id: code-intelligence
    title: Code intelligence plugins
    resource: https://code.claude.com/docs/en/plugins/code-intelligence
    accessed: 2026-12-15
  - id: components
    title: Plugin components (LSP servers)
    resource: https://code.claude.com/docs/en/plugins/components
    accessed: 2026-12-15
  - id: cloud
    title: Cloud environments (what carries over from your setup)
    resource: https://code.claude.com/docs/en/cloud-environments
    accessed: 2026-12-15
  - id: svelte-marketplace
    title: sveltejs/ai-tools marketplace.json (at 32e081d9b0e5f444bbdfda1cdad6a67a57275692)
    resource: https://github.com/sveltejs/ai-tools/blob/32e081d9b0e5f444bbdfda1cdad6a67a57275692/.claude-plugin/marketplace.json
    accessed: 2026-12-15
  - id: pvliesdonk-marketplace
    title: pvliesdonk/claude-plugins marketplace.json (at 52f3ce548c0327eaf2c93bfa2648fd24e9bdfbc2)
    resource: https://github.com/pvliesdonk/claude-plugins/blob/52f3ce548c0327eaf2c93bfa2648fd24e9bdfbc2/.claude-plugin/marketplace.json
    accessed: 2026-12-15
  - id: pyright-readme
    title: pyright-lsp plugin README
    resource: https://github.com/anthropics/claude-plugins-official/tree/main/plugins/pyright-lsp
    accessed: 2026-12-15
---

# Claude Code plugins a repository declares

How a repository tells Claude Code which plugins it expects: the two keys of
`.claude/settings.json`, what happens to them in a fresh clone, in a cloud
session and before the folder is trusted, and what a code intelligence (LSP)
plugin needs on the machine besides the plugin. It leaves out writing a
plugin or a marketplace, managed (organization) settings, and the plugin
loading order beyond what a repository's file triggers. Depended on by
`.claude/settings.json` and the README's Development section.

## Scope

- Covers: `enabledPlugins` and `extraKnownMarketplaces` in a repository's
  `.claude/settings.json`; the trust step; whether enabling installs; the
  official marketplace; cloud sessions; an LSP plugin's binary.
- Does not cover: authoring plugins or marketplaces, managed settings,
  `strictKnownMarketplaces`, plugin dependencies.
- Depended on by: `.claude/settings.json`; `README.md` § Development;
  `docs/superpowers/specs/2026-12-13-repo-foundation-design.md` § 9
  (Instructions).

## Claims

### The two keys

- `.claude/settings.json` is the shared project settings file: committed, it
  applies to everyone working in the repository, and it is where a team puts
  plugins. [source: settings]
- `enabledPlugins` maps `plugin-name@marketplace-name` to a Boolean and may
  be set in any settings file. [source: settings-reference]
  [pins: tests/test_agent_instructions.py::test_settings_name_each_plugin_marketplace]
- `extraKnownMarketplaces` maps a marketplace name to an object with a
  `source` object (for GitHub, `{"source": "github", "repo": "<owner>/<repo>"}`)
  and an optional `autoUpdate` Boolean; Claude Code registers each
  marketplace it does not already know. [source: settings-reference]
- Settings files are strict JSON: a comment or a trailing comma is a syntax
  error that Claude Code reports at the next start. [source: settings]

### What a fresh clone does with them

- Enabling a plugin in the project file turns it on but does not install
  it: each contributor runs `claude plugin install <name>@<marketplace>
  --scope project` once per clone, or `--scope user` for all projects.
  [source: discover] [source: loading] [source: org]
- Until then the plugin does not load, and the `/plugin` Errors tab shows a
  line ending in `isn't installed here`. [source: loading]
- Claude Code fetches a plugin with an external source only when user
  settings, an untracked `.claude/settings.local.json`, `--settings` or
  managed settings set it to `true`; the committed project file alone does
  not fetch it. [source: loading]
- `extraKnownMarketplaces` entries in a repository's file apply only after
  the contributor accepts the workspace trust dialog for the folder; in an
  untrusted folder, including a `-p` run there, they are ignored without a
  message. [source: settings-reference] [source: org] [source: settings]
- In a `-p` run, the entries apply only in a folder whose trust was
  accepted interactively, or whose `hasTrustDialogAccepted` flag is set in
  `~/.claude.json`. [source: org]

### The marketplaces this repository declares

- `sveltejs/ai-tools` publishes a marketplace named `svelte` that lists a
  plugin named `svelte`, so the plugin's key is `svelte@svelte`.
  [source: svelte-marketplace]
- `pvliesdonk/claude-plugins` publishes a marketplace named `pvliesdonk`
  that lists a plugin named `test-practice` (and `roadmapping`), so its key
  would be `test-practice@pvliesdonk`. [source: pvliesdonk-marketplace] This
  repository declared that marketplace for `test-practice` until #407 gave it
  a `writing-tests` skill of its own, and vendors `roadmapping`; it declares
  the marketplace no longer.
- The name under `extraKnownMarketplaces` is the marketplace's own name, and
  the part of an `enabledPlugins` key after `@`. [source: settings-reference]
  [pins: tests/test_agent_instructions.py::test_settings_name_each_plugin_marketplace]

### Anthropic's official marketplace

- Claude Code adds the `claude-plugins-official` marketplace the first time
  an interactive terminal session starts, unless a managed policy or
  `CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL` blocks it, so a
  repository need not declare it. [source: anthropic-marketplaces]

### Cloud sessions

- An Anthropic-hosted cloud session does not add the marketplaces a
  repository lists under `extraKnownMarketplaces`. [source: cloud]
  [source: settings]
- Plugins enabled only in a user's own settings do not reach a cloud
  session; a cloud session gets plugins through the claude.ai account.
  [source: cloud] [source: discover]

### Code intelligence (LSP) plugins

- A code intelligence plugin tells Claude Code which command starts a
  language server; the language server binary is installed on the machine
  separately, before the plugin. [source: code-intelligence]
- For Python the plugin is `pyright-lsp@claude-plugins-official` and the
  binary `pyright-langserver`, from the `pyright` package (npm, pip or
  pipx). [source: code-intelligence] [source: pyright-readme]
- Claude Code starts the server's command by name from the `PATH` of the
  shell `claude` was started from; when the binary is missing the server
  fails to start and the Errors tab shows `Executable not found in $PATH`.
  [source: components] [source: code-intelligence]
- With `pyright-lsp` enabled and `pyright-langserver` on the `PATH`, the
  LSP tool answers a definition lookup in this repository:
  `VersionInfo` in `src/rpg_tracker/api/app.py` resolves to
  `src/rpg_tracker/api/schemas.py:8:7`. [observed: LSP tool
  `goToDefinition` on 2026-12-15, with the plugin enabled at user level and
  `/usr/bin/pyright-langserver`]

### The Claude workflows

- With this `.claude/settings.json` in the checkout, the Claude Code Review
  workflow ran to success and posted its review, and its log holds no
  plugin or marketplace error. [observed: run 49623035448, `pull_request`
  on commit aeba683 of #195, 2026-12-15]

## Where this project departs from the subject

- The foundation design (§ 9) lists roadmapping among the expected plugins;
  the repository vendors it as `.agents/skills/roadmapping` instead (#155),
  so `.claude/settings.json` does not enable the plugin.

## Not covered

- Whether a session that knows only the repository's declaration (no user
  settings) installs and starts `pyright-lsp` after the documented install
  command: the observation above used user-level settings. A fresh-clone
  audit (#36) settles it.
