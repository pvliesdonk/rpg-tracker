## Closes / Refs

Closes #N  (or `Refs #N` if not closing)

> **No orphan PRs.** Create the issue first if none exists. Pure typo fixes
> and Renovate dependency bumps excepted.

## What & why

One or two sentences, in observation terms: what changed, and why.

## What this PR deliberately does NOT do

List each deferral with its tracking issue number. A change that says what
it deliberately did not do is easier to trust than one that appears to have
found nothing.

- (deferral): #N

## Design

<!-- For a feature, include the spec agreed in session or offline here.
     Fold longer text in <details><summary>Approved design</summary> ...
     </details>, with blank lines around the Markdown body.
     Small bugs and enhancements may leave this section empty.
     If the complete PR body would exceed 65,536 characters, attach the
     spec .md in GitHub's UI and link it here, keeping a decision summary.
     Attachment is a human step; do not use undocumented upload APIs. -->

## Local review

- [ ] Ran the `self-reviewing` skill on the cumulative diff before opening
      this PR and before each later push, and fixed or justified every
      finding.

## Docs impact

- [ ] `README.md`
- [ ] `docs/design/` describes what this PR builds or changes, as built
- [ ] `docs/design/threat-model.md`, for a new trust boundary or stored data
- [ ] Inline docstrings
- [ ] Ported enduring decisions the spec explains but the code and
      `docs/design/` do not now show, or explained why none needed porting.

**Rule: code without matching docs is incomplete.**
