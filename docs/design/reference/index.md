---
okf_version: "0.3"
---

# External behaviour references

Each page here records how something outside this repository behaves, with
its sources and the date it is due for review. `make references` checks the
frontmatter of every page and of this bundle.

- [claude-code-action's subprocess isolation, its commits, and Claude Code's sandbox](claude-code-action.md):
  when the action installs bubblewrap and socat, what the env scrub does,
  and how a command fails when the sandbox cannot start. The workflows use
  neither, by decision 0004; read it before bringing either back. Also
  which author and trailers Claude's commits carry: a `Co-authored-by`
  line, and no sign-off unless Claude is told to add one.
- [Claude Code plugins a repository declares](claude-code-project-plugins.md):
  `enabledPlugins` and `extraKnownMarketplaces` in `.claude/settings.json`,
  what a fresh clone and a cloud session do with them, and the binary a
  code intelligence plugin needs. Read it before changing
  `.claude/settings.json`.
- [OpenSSF Best Practices badge criteria](openssf-best-practices-criteria.md):
  every criterion at passing, silver and gold, quoted from the criteria
  pages, and how a level is achieved. Read it before writing or changing
  the [criteria map](../../contribute/openssf-criteria-map.md).
- [Pull request size and review effectiveness](pull-request-size.md): what
  review studies, practice guides and coding-agent benchmarks say about
  the size of a change, and the evidence for the limits in `AGENTS.md`,
  "PR Discipline". Read it before changing those limits or the sizing step
  of the `authoring-issues-prs` skill.
- [SonarQube Cloud analysis from CI](sonarqube-cloud-ci-analysis.md): the
  coverage formats for Python and TypeScript, pull-request analysis, and how
  a failed quality gate fails the job. Read it before changing the `sonar`
  job in `.github/workflows/ci.yml` or `sonar-project.properties`.
- [Renovate's auto-merge, release age, custom managers and commit author](renovate.md):
  how an update merges itself through GitHub, how long a release is held,
  how a regex manager finds a version, and who authors the hosted app's
  commits. Read it before changing `renovate.json5`.
