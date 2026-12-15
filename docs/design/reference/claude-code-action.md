---
type: Reference
title: claude-code-action's subprocess isolation and Claude Code's sandbox
description: What claude-code-action passes to Claude Code and restores before it starts, what CLAUDE_CODE_SUBPROCESS_ENV_SCRUB and the sandbox settings each isolate, and what the two Claude workflows can run inside the sandbox.
subject_version: "anthropics/claude-code-action at bbf0250c9672175517039bce8e01e0ec1dfc7b23 (v1), which installed Claude Code 2.1.345 on GitHub's ubuntu-26.04 runner; the local observations used Claude Code 2.1.347 on Arch Linux"
valid_for: "claude-code-action v1 at the pinned commit; a new pin of the action or a new Claude Code release can change every claim"
generated:
  by: process:researching-references
  at: 2026-12-15T15:00:00+00:00
stale_after: 2027-06-15T15:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-15T17:30:00+00:00
status: stable
sources:
  - id: action-yml
    title: claude-code-action's action.yml at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/action.yml
    accessed: 2026-12-15
  - id: action-security
    title: claude-code-action's docs/security.md at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/docs/security.md
    accessed: 2026-12-15
  - id: action-settings
    title: claude-code-action's base-action/src/setup-claude-code-settings.ts at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/base-action/src/setup-claude-code-settings.ts
    accessed: 2026-12-15
  - id: action-sdk-options
    title: claude-code-action's base-action/src/parse-sdk-options.ts at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/base-action/src/parse-sdk-options.ts
    accessed: 2026-12-15
  - id: action-run
    title: claude-code-action's src/entrypoints/run.ts at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/src/entrypoints/run.ts
    accessed: 2026-12-15
  - id: action-restore
    title: claude-code-action's src/github/operations/restore-config.ts at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/src/github/operations/restore-config.ts
    accessed: 2026-12-15
  - id: action-tag-mode
    title: claude-code-action's src/modes/tag/index.ts at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/src/modes/tag/index.ts
    accessed: 2026-12-15
  - id: sandbox-setup
    title: Claude Code, sandbox setup
    resource: https://code.claude.com/docs/en/sandbox-setup
    accessed: 2026-12-15
  - id: sandbox-reference
    title: Claude Code, Bash sandboxing reference
    resource: https://code.claude.com/docs/en/sandbox-reference
    accessed: 2026-12-15
  - id: settings-reference
    title: Claude Code, settings reference (the sandbox keys)
    resource: https://code.claude.com/docs/en/settings-reference
    accessed: 2026-12-15
  - id: env-vars
    title: Claude Code, environment variables
    resource: https://code.claude.com/docs/en/env-vars
    accessed: 2026-12-15
  - id: setup-uv-caching
    title: astral-sh/setup-uv's docs/caching.md at 36300bab3f61b84e19f32b6bd26b7897f3c7e951 (v10.4.2)
    resource: https://github.com/astral-sh/setup-uv/blob/36300bab3f61b84e19f32b6bd26b7897f3c7e951/docs/caching.md
    accessed: 2026-12-15
---

# claude-code-action's subprocess isolation and Claude Code's sandbox

`.github/workflows/claude.yml` and `.github/workflows/claude-code-review.yml`
install the sandbox's dependencies (#176) and turn Claude Code's sandbox on
through the action's `settings` input, in place of
`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` (#185). This page records the behaviour
those choices rest on; what they leave open is T9 of
`docs/design/threat-model.md`.

## The action

- The action passes `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` to Claude Code from
  the job's environment when it is set there, and sets it to `1` itself when
  `allowed_non_write_users` is set. [source: action-yml] (the `env` of the
  step that runs Claude, `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB: ${{
  env.CLAUDE_CODE_SUBPROCESS_ENV_SCRUB || (inputs.allowed_non_write_users !=
  '' && '1') || '' }}`)
- The action's step "Install subprocess isolation dependencies" runs only
  when `allowed_non_write_users` is set and the runner is Linux. It installs
  `bubblewrap` and `socat` with `apt-get`, sets
  `kernel.apparmor_restrict_unprivileged_userns=0` where that sysctl exists,
  and is `continue-on-error`. [source: action-yml] (step "Install subprocess
  isolation dependencies")
- The action's security page ties the scrub to isolation: "On Linux runners
  with bubblewrap available, subprocesses additionally run with PID-namespace
  isolation." [source: action-security] ("Non-Write User Access")
- The step that runs Claude carries these credentials in its environment,
  besides the ones for Bedrock, Vertex and Foundry: `OVERRIDE_GITHUB_TOKEN`
  (the `github_token` input), `DEFAULT_WORKFLOW_TOKEN` (`github.token`),
  `SSH_SIGNING_KEY`, `ANTHROPIC_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`,
  `ANTHROPIC_CUSTOM_HEADERS`, and `ALL_INPUTS`, which is `toJson(inputs)` and
  so holds the token inputs. [source: action-yml] (the `env` of the step that
  runs Claude)
- Claude Code starts with that environment less
  `ACTIONS_ID_TOKEN_REQUEST_URL`, `ACTIONS_ID_TOKEN_REQUEST_TOKEN` and
  `ALL_INPUTS`. [source: action-sdk-options] (the deletes before the system
  prompt is built)
- The action sets `GITHUB_TOKEN` and `GH_TOKEN` to the token it runs with,
  which `gh` reads. [source: action-run] (`process.env.GITHUB_TOKEN =
  githubToken`)
- The `settings` input, a JSON string or a file path, is merged key by key
  over `~/.claude/settings.json` and written back there, so it is Claude
  Code's user settings. [source: action-settings]
- On a pull request, before Claude Code starts, the action replaces
  `.claude/`, `.mcp.json`, `.claude.json`, `CLAUDE.md`, `AGENTS.md` and a few
  more paths with their versions on the base branch, because the CLI acts on
  a checkout's project settings, hooks and MCP servers before any permission
  check. [source: action-restore] (`SENSITIVE_PATHS` and
  `restoreConfigFromBase`) [source: action-run] (called when the context is
  a pull request)
- In tag mode, which `claude.yml` runs in, the action lets Claude commit and
  push through `Bash` wrappers of `git add`, `git commit`, `git push` and
  `git rm`, unless commit signing through the API is on. [source:
  action-tag-mode]

## Claude Code: the scrub

- The scrub strips credentials, recognised by variable name or by the shape
  of the value, from the environment of the subprocesses Claude Code starts:
  Bash commands, hooks and stdio MCP servers. It leaves GitHub tokens and
  proxy settings in place. [source: env-vars] ("What the subprocess
  environment scrub removes")
- "On Linux, the scrub also runs Bash subprocesses in an isolated PID
  namespace so they can't read host process environments through `/proc`."
  [source: env-vars]
- On Linux, while the scrub is set, the sandbox no longer hides the
  credential locations it hides by default, Claude Code's sign-in token files
  among them, and Claude Code ignores `sandbox.excludedCommands`. [source:
  sandbox-reference] ("Credentials hidden by default") [source:
  settings-reference] (`sandbox.excludedCommands`)
- With the scrub set by the job and without `socat`, Claude Code 2.1.345 ran
  no Bash command at all: each failed with `Sandbox is required but failed to
  initialize: Sandbox dependencies not available: socat not installed`. The
  run itself ended green. [observed: run 49556122793 of Claude Code Review on
  pull request #172, which quotes the error in its comment; run 49556151615
  on #173 reports the same]
- With the scrub set, `/code-review` reported "REVIEW.md wasn't followed:
  Claude Code couldn't confirm where this repository keeps its git data",
  with and without `includeIf` in the git configuration; without the scrub,
  with or without the sandbox, it followed REVIEW.md from the default
  branch. Inside the scrub's sandbox, `git config --list` and `git rev-parse
  --git-common-dir` worked, and Bash saw `GIT_CONFIG_COUNT=2` adding
  `safe.directory` entries that it did not see without the scrub.
  [observed: `claude -p "/code-review low"` in a scratch clone, Claude Code
  2.1.347 on Arch Linux] Which of these makes the skill give up is not
  known. [unverified: the skill's check is not documented]
- Under the scrub, a Bash command reached `api.github.com` (HTTP 200) with no
  allowed domains set, and could not write in the checkout: `npm test` failed
  with `EROFS` on `client/node_modules/.vite-temp`. [observed: Claude Code
  2.1.347 on Arch Linux; not seen on the runner]

## Claude Code: the sandbox settings

- The Linux sandbox needs `bubblewrap` and `socat`; on Ubuntu, AppArmor can
  stop bubblewrap from starting. [source: sandbox-setup] ("Install
  bubblewrap and socat")
- `sandbox.failIfUnavailable: true` makes Claude Code exit at startup when
  `sandbox.enabled` is `true` but the platform or the dependency check fails;
  if the sandbox passes that check and then fails to initialise, the session
  goes on and refuses each sandboxed command. Without it, Claude Code runs
  commands unsandboxed. [source: settings-reference]
  (`sandbox.failIfUnavailable`)
- `sandbox.allowUnsandboxedCommands: false` makes Claude Code ignore the
  parameter by which Claude retries a command outside the sandbox. [source:
  settings-reference] (`sandbox.allowUnsandboxedCommands`)
- A `deny` entry in `sandbox.credentials.envVars` removes the variable from
  the environment of sandboxed commands only; hooks, MCP servers and Claude's
  own tools run outside the sandbox. [source: settings-reference]
  (`sandbox.credentials.envVars`) [source: sandbox-reference] ("What runs
  outside the sandbox")
- By default sandboxed commands reach no host; `network.allowedDomains`
  lists the ones they may reach, and `network.strictAllowlist: true`, which
  only user or managed settings and `--settings` can set, refuses every
  other host instead of leaving it to the permission mode. [source:
  settings-reference] (`sandbox.network.allowedDomains`,
  `sandbox.network.strictAllowlist`)
- On Linux the sandbox's seccomp filter blocks Unix sockets; the only switch,
  `network.allowAllUnixSockets`, opens every socket, the Docker socket
  included, "which can give control of the host". [source:
  settings-reference] (`sandbox.network.allowAllUnixSockets`)
- Sandboxed commands may write the working directory, the temporary
  directory and a few more paths. In user settings a path without `/` or
  `~/` resolves under `~/.claude`. [source: settings-reference]
  (`sandbox.filesystem`, "Sandbox path prefixes")
- A sandboxed command that writes `.git` can plant files that make git run
  programs outside the sandbox the next time git runs; denying writes to
  `.git` makes git's writing commands fail inside the sandbox. [source:
  sandbox-reference] ("Git data written inside the sandbox")
- setup-uv points `UV_CACHE_DIR` at its own cache, `/tmp/setup-uv-cache` on
  Linux, when caching is on, and saves that cache after the job. [source:
  setup-uv-caching]
- With the review workflow's settings, or parts of them, passed through
  `--settings` and without the scrub: a denied
  variable read as empty; `/proc` of the Claude process was not visible; a
  host outside the list was refused; `gh pr view`, `gh pr diff` and `gh run
  list` worked; `touch .git/x` failed as read-only; `/code-review` followed
  REVIEW.md; `uv run pytest` failed to write uv's cache unless
  `UV_NO_CACHE=1`, which won over a `UV_CACHE_DIR` set to an unwritable path;
  then all 385 server tests passed, and 120 of 121 client tests, the one
  failing being the test that listens on a Unix socket. [observed: Claude
  Code 2.1.347 on Arch Linux; not yet on the runner]
- With `claude.yml`'s settings: `make install-server`, `make install-client`,
  `make lint-client`, `make types`, `make contract`, `make build-client`,
  `make references`, `make check-renovate`, `git commit` and `git push
  --dry-run` worked; `make lint-server` failed on placeholders the sandbox
  puts under `.claude/`, and `make coverage-client` on the Unix-socket test
  (#186). [observed: Claude Code 2.1.347 on Arch Linux; not yet on the
  runner]
- After sandboxed `npm test` and `uv run pytest` in a linked git worktree,
  17 empty files stayed in its root, named as the sandbox's protected files
  (`.env` and its variants, `.npmrc`, `package.json`, `bunfig.toml`,
  `.gitmodules` and more); the empty `package.json` then broke `make
  coverage-client` outside the sandbox. The same commands in a plain clone
  left none. [observed: Claude Code 2.1.347 on Arch Linux; why only the
  worktree is not known (#186)]

Not covered: whether the runner behaves as the local observations above;
what the scrub isolates beyond the PID namespace, its credential stripping
and the read-only checkout seen locally.
