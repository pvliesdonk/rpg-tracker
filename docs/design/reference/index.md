---
okf_version: "0.3"
---

# External behaviour references

Each page here records how something outside this repository behaves, with
its sources and the date it is due for review. `make references` checks the
frontmatter of every page and of this bundle.

- [OpenSSF Best Practices badge criteria](openssf-best-practices-criteria.md):
  every criterion at passing, silver and gold, quoted from the criteria
  pages, and how a level is achieved. Read it before writing or changing
  the criteria map that #34 adds to `docs/contribute/`.
- [SonarQube Cloud analysis from CI](sonarqube-cloud-ci-analysis.md): the
  coverage formats for Python and TypeScript, pull-request analysis, and how
  a failed quality gate fails the job. Read it before changing the `sonar`
  job in `.github/workflows/ci.yml` or `sonar-project.properties`.
