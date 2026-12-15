---
okf_version: "0.3"
---

# External behaviour references

Each page here records how something outside this repository behaves, with
its sources and the date it is due for review. `make references` checks the
frontmatter of every page and of this bundle.

- [claude-code-action's subprocess isolation and Claude Code's sandbox](claude-code-action.md):
  what the action passes to Claude Code and restores before it starts, what
  the env scrub and the sandbox settings each isolate, and what runs inside
  the sandbox. Read it before changing the environment, the settings or the
  setup steps of `claude.yml` or `claude-code-review.yml`.
- [OpenSSF Best Practices badge criteria](openssf-best-practices-criteria.md):
  every criterion at passing, silver and gold, quoted from the criteria
  pages, and how a level is achieved. Read it before writing or changing
  the criteria map that #34 adds to `docs/contribute/`.
- [SonarQube Cloud analysis from CI](sonarqube-cloud-ci-analysis.md): the
  coverage formats for Python and TypeScript, pull-request analysis, and how
  a failed quality gate fails the job. Read it before changing the `sonar`
  job in `.github/workflows/ci.yml` or `sonar-project.properties`.
- [Renovate's auto-merge, release age, custom managers and commit author](renovate.md):
  how an update merges itself through GitHub, how long a release is held,
  how a regex manager finds a version, and who authors the hosted app's
  commits. Read it before changing `renovate.json5`.
