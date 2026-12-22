---
name: refining
description: 'Turn a milestone into feature issues, or get a filed issue ready to build. Use this when asked to refine a milestone, epic or issue, to judge whether an issue is ready, or to settle what a feature must do before work on it starts.'
---

# Refining

The `roadmapping` skill holds the evidence rule, the model and the stop
rules this skill relies on. Read them there first.

## Refining a milestone

Refinement turns a milestone description into a set of feature issues that
start as not ready. This is ordinary agile refinement, not a novel ceremony,
and calling it what it is helps reviewers know what they are looking at.

This is where the evidence rule is under most pressure, because you now have
to say something concrete per feature. Hold the line: features may be
incomplete and marked not ready. They may not be invented.

- Use the repository's issue template if one exists. Read it first. Note that
  issue forms are enforced in the web UI only and are bypassed by
  `gh issue create`, so treat the template as a convention you follow
  deliberately, and never assume the fields are present when reading back.
- Set dependencies as you go, with `--blocked-by`.
- **Check for blockers outside this milestone.** This is the single most
  commonly missed step, because you are looking at one milestone while the
  blocker sits in another. Weaving across milestones is normal and expected.
- **Check coverage against the acceptance criterion.** Would every feature
  here closing actually satisfy it? Decomposition loses things quietly, and
  this is the only moment the loss is cheap to spot. If there is a gap, add a
  feature or record the shortfall; do not edit the criterion to fit.
- Close the refinement issue only once that coverage check holds.
- Refinement may contradict the direction: you discover a feature here that
  blocks a feature in an already-refined milestone. This is not a failure, it
  is evidence overturning direction, and it is the event the roadmap exists to
  surface. The graph wins. Rewrite the argument in the index; never bend the
  graph to match the prose.

Then run the review in `../roadmapping/references/refinement-review.md` before finishing.

## Handing off

When exactly one feature becomes next and is marked ready, this skill is
finished. Stop, and invoke `superpowers:brainstorming`, then
`superpowers:writing-plans`. Those skills are correct for a single unit of
work and this one is not. Do not try to be the whole methodology.
