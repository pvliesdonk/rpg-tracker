# 0004. Claude's commands in CI run without the env scrub or the sandbox

- Status: Accepted
- Date: 15 December 2026
- Decided by: the owner, on pull request #188 (https://github.com/pvliesdonk/rpg-tracker/pull/188#issuecomment-7740922140): "Risks are accepted (with human compensation controls) until the scrub/sandbox can actually be shown to work. Which currently it cannot." Earlier, to the agent in the session that closed #187: "We are getting rid of the scrub/sandbox altogether and going to accept the risk of the credentials leak via that action. The solution is worse than the risk. Already the action will run only for contributors."

## Context

Both Claude workflows, `claude.yml` and `claude-code-review.yml`, let Claude run the pull request's tests, so code from a pull request runs in the same job as the Claude login token. To keep that code from reading the token, the workflows set `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` ("It was to satisfy a security problem with the anthropic API key", the owner told the agent when #176 was reported), and from #177 they installed bubblewrap and socat for the sandbox the scrub then required.

Each step brought its own failure:

- Without socat, every command Claude started failed, and the review said nothing (#176).
- With the scrub set, the code-review skill no longer follows REVIEW.md (#185).
- Replacing the scrub with sandbox settings (#187) needed a list of credentials by name, an allowlist of hosts, a temporary uv cache and a writable `.git` for fixes, and still left two gates failing in `claude.yml` (#186).

How the action and Claude Code behave in each case: `docs/design/reference/claude-code-action.md`.

## Options considered

The reasoning below is the record writer's, except where it quotes the owner.

- **Keep the scrub.** Credentials matched by name and value are stripped from Bash, hooks and MCP servers. Reviews keep failing to follow REVIEW.md (#185) until Claude Code changes.
- **The sandbox, configured by settings (#187).** Reviews follow REVIEW.md. Credentials are hidden only by name, the configuration must track the action's environment at every pin, and the sandbox breaks gates a fix runs (#186).
- **No tests, or no write access, for Claude.** The token never meets the pull request's code. The owner rejects both, on #188: "A review without access to execution or tests is a reviewer with clipped wings. A coding assistent [the one `claude.yml` runs] without write access is a useless assistent."
- **Neither.** Claude's commands, the tests included, run with the job's environment. The workflows start only for the owner, members and collaborators (`claude.yml`) or for pull requests from a branch of this repository (`claude-code-review.yml`), so the code that runs was pushed by someone with write access.

## Decision

Neither. The workflows set no `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB`, configure no sandbox, and do not install its dependencies. That a pull request's code can read the Claude login token and the action's other credentials while Claude runs its tests is accepted, with human compensating controls, until the scrub or the sandbox can be shown to work.

## Consequences

- Code in a pull request that Claude tests, a dependency it installs included, can read the login token and send it anywhere. Who may start the workflows and the branch rules on `main` (#29) are what bound it (threat model, T9).
- The same holds when text in a thread steers Claude into writing and running such code: a stranger's comment in a thread the owner calls Claude into is still read (#65). That is part of the accepted risk.
- A token that may have leaked has to be revoked and replaced: a new one from `claude setup-token`, stored as the `CLAUDE_CODE_OAUTH_TOKEN` secret.
- Commands Claude runs reach the network, the checkout and the runner as the job does, so every gate in `claude.yml` runs as in CI.
- Revisit when the scrub or the sandbox can be shown to work in these workflows: the review follows REVIEW.md (#185) and the gates a fix runs pass (#186). Revisit also if the workflows are opened to people without write access (`allowed_non_write_users` sets the scrub itself).
