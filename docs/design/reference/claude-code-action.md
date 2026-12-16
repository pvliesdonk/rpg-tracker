---
type: Reference
title: claude-code-action's subprocess isolation, its commits, and Claude Code's sandbox
description: What claude-code-action does with CLAUDE_CODE_SUBPROCESS_ENV_SCRUB, when it installs the sandbox's dependencies, and what Claude Code does with a command when its sandbox cannot start, and which author and trailers the action's commits carry.
subject_version: "anthropics/claude-code-action at bbf0250c9672175517039bce8e01e0ec1dfc7b23 (v1), which installed Claude Code 2.1.345 on GitHub's ubuntu-26.04 runner"
valid_for: "claude-code-action v1 at the pinned commit; a new pin of the action or a new Claude Code release can change every claim"
generated:
  by: process:researching-references
  at: 2026-12-15T15:00:00+00:00
stale_after: 2027-06-15T15:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-15T15:10:00+00:00
  - by: process:researching-references
    at: 2026-12-16T17:00:00+00:00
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
  - id: git-config
    title: claude-code-action's src/github/operations/git-config.ts at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/src/github/operations/git-config.ts
    accessed: 2026-12-16
  - id: create-prompt
    title: claude-code-action's src/create-prompt/index.ts at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/src/create-prompt/index.ts
    accessed: 2026-12-16
  - id: git-commit-wrapper
    title: claude-code-action's scripts/git-commit.sh at the pinned commit
    resource: https://github.com/anthropics/claude-code-action/blob/bbf0250c9672175517039bce8e01e0ec1dfc7b23/scripts/git-commit.sh
    accessed: 2026-12-16
  - id: sandbox-setup
    title: Claude Code, sandbox setup
    resource: https://code.claude.com/docs/en/sandbox-setup
    accessed: 2026-12-15
  - id: env-vars
    title: Claude Code, environment variables
    resource: https://code.claude.com/docs/en/env-vars
    accessed: 2026-12-15
---

# claude-code-action's subprocess isolation, its commits, and Claude Code's sandbox

`.github/workflows/claude.yml` and `.github/workflows/claude-code-review.yml`
set neither `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` nor a sandbox, by decision
[0004](../../decisions/0004-claude-commands-unisolated.md). They did from #176
to that decision; this page records the behaviour that led there, for
whoever reconsiders it.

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
  and is `continue-on-error`. A scrub set in the job's environment alone does
  not run it. [source: action-yml] (step "Install subprocess isolation
  dependencies")
- The action's security page ties the scrub to isolation: "On Linux runners
  with bubblewrap available, subprocesses additionally run with PID-namespace
  isolation." [source: action-security] ("Non-Write User Access")

## The action's commits

`.github/workflows/claude.yml` lets Claude commit to a pull request's branch
when a comment asks it to. No such commit has been made yet on this
repository; the claims below are read from the action's source.

- `use_commit_signing` defaults to `false`, and `claude.yml` does not set
  it. Then Claude commits with git through the action's wrappers.
  [source: action-yml] (`use_commit_signing`) [source: create-prompt]
  (the "Non-signing instructions" branch)
- In that mode the action sets git's author to the app's account:
  `user.name` is its login and `user.email` is
  `<id>+<login>@users.noreply.github.com`. The defaults are `claude[bot]`
  and `41898282`. [source: git-config] (`configureGitAuth`)
  [source: action-yml] (`bot_name`, `bot_id`)
- The action's prompt asks for a `Co-authored-by` trailer naming the user
  whose comment started the run. It asks for no `Signed-off-by` line.
  [source: create-prompt] (`coAuthorLine` and the commit instructions)
- The commit wrapper accepts `-s` and `--signoff`, so a sign-off is possible
  if Claude is told to add one. It would then name the author git is
  configured with. [source: git-commit-wrapper] (the accepted flags) That
  the sign-off names `claude[bot]` is [unverified]: no commit has shown it.

## Claude Code

- The scrub strips credentials from the environment of the subprocesses
  Claude Code starts, Bash commands among them, and leaves GitHub tokens and
  proxy settings in place. [source: env-vars] (`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB`)
- "On Linux, the scrub also runs Bash subprocesses in an isolated PID
  namespace so they can't read host process environments through `/proc`."
  [source: env-vars] ("What the subprocess environment scrub removes")
- The Linux sandbox needs `bubblewrap` and `socat`; on Debian and Ubuntu,
  `sudo apt-get install bubblewrap socat`. On Ubuntu, AppArmor can stop
  bubblewrap from starting. [source: sandbox-setup] ("Install bubblewrap and
  socat")
- The documentation says that by default Claude's commands run outside the
  sandbox when sandboxing is unavailable, and that `sandbox.failIfUnavailable`
  makes it refuse instead. [source: sandbox-setup] ("Require a working
  sandbox")
- With the scrub set by the job and without `socat`, Claude Code 2.1.345 ran
  no Bash command at all, contrary to that default: each failed with
  `Sandbox is required but failed to initialize: Sandbox dependencies not
  available: socat not installed`, and running outside the sandbox was not
  allowed. The run itself ended green. [observed: run 49556122793 of Claude
  Code Review on pull request #172, which quotes the error in its comment;
  run 49556151615 on #173 reports the same, and its log shows the action's
  install step skipped]
- Neither page says that the scrub's PID namespace is the sandbox, or that
  a missing sandbox dependency stops every command once the scrub is set.
  [unverified: the env-vars and sandbox-setup pages are silent on it; a run
  with the scrub and without the action would settle whether the action's
  settings play a part]
- With the scrub set, `/code-review` reported "REVIEW.md wasn't followed:
  Claude Code couldn't confirm where this repository keeps its git data";
  without it, with or without the sandbox, it followed REVIEW.md from the
  default branch. [observed: `claude -p "/code-review low"` in a scratch
  clone, Claude Code 2.1.347 on Arch Linux (#185)] Why the scrub has this
  effect is not known. [unverified: the skill's check is not documented]
- Not covered: what the sandbox allows of file writes and network; the
  workflows no longer use it (#171).
