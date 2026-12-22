# Lifecycle of work: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task by task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give every state of a milestone, issue and pull request one definition, and every moment one skill.

**Architecture:** First the existing text moves, unchanged, into one skill per moment. Then each later pull request changes the rules of one moment. `docs/contribute/lifecycle.md` holds the states; the skills hold the steps.

**Tech stack:** Markdown skills under `.agents/skills/`, `tests/test_agent_instructions.py`, REUSE, GitHub's REST API.

**Spec:** [`docs/superpowers/specs/2026-12-22-work-lifecycle-design.md`](../specs/2026-12-22-work-lifecycle-design.md). "Design § 5" below means its section 5. The design wins where the two differ, except for the points under "Changes from the design's delivery".

## Global constraints

- Start every text from the existing file. Never write a skill from its description (the design's anti-goal).
- The owner merges. An agent never merges and never enables auto-merge.
- Do not start a task's branch until the pull request below it is settled (design § 3): every hosted finding fixed or answered, CI green on its latest commit.
- Leave history alone: `docs/decisions/` and older specs and plans keep the old skill names.
- Write "agent session", never a bare "session", for a development session.
- One hosted review per pull request.

## Changes from the design's delivery

The design named six pull requests. This plan has eight:

- **This plan** is the bottom one. It also carries the design corrections promised on #397.
- **The rules for filing** ship apart from those for refining. Together they change six source files, over the limit of five.
- **The pull request's states** join the lifecycle page with the shipping rules, not before, so the page never contradicts `GOVERNANCE.md`.

## Review focus

What the design implies and no gate checks, each owned by a task:

1. Text lost in the split: every line of the old skills must still exist somewhere (Task 1).
2. A reference to a skill that no longer exists (Task 1's new test).
3. An agent that loads the wrong skill, because two descriptions claim the same moment (Task 1, trigger check).
4. An agent that labels an issue `ready` with a major question open, or stalls although none is (Task 4).
5. An agent that starts the next layer, or reports done, while the hosted review is pending (Tasks 5 and 7).

## How a rule change is tested

A skill's behaviour is tested with a fresh subagent, before and after the change:

1. Give it a copy of the repository in the scratchpad and one scenario. Tell it that GitHub is out of reach, and to write each command it would run, in order, and where it would stop and wait.
2. Do not mention the skill, the design or the answer hoped for.
3. Run it on the text below the change first. If it already passes, the scenario proves nothing: sharpen it once. If it still passes, record that and keep the text change minimal.
4. Run it on the new text. A failure means the text is reworded and the scenario run again.
5. Put scenario, old result and new result in the pull request's body.

Run the before and after scenarios of one task in parallel.

## Every pull request

Each task ends with these steps, called **"Ship it"** below:

- [ ] `make format`, then `make check`. Name any target the environment cannot run and let CI cover it.
- [ ] Commit with `git commit -s`. Run the `self-reviewing` skill against the pull request's base, fix or justify each finding, record the report, push.
- [ ] Open the pull request as a draft with the base named in the task, the template filled in, and `Stacked on #N`.
- [ ] Link it into the stack: `POST repos/{owner}/{repo}/stacks` with `{"pull_requests": [bottom, next]}` the first time, then `POST .../stacks/{number}/add` with only the new number. If GitHub refuses, ask the owner to link the chain on the website, naming the numbers from bottom to top.
- [ ] When CI is green, mark it ready for review. Wait for the hosted review and fix or answer every finding.
- [ ] When it is settled, start the next task.

Linking has been read in the `gh stack` source but never tried from here. Task 1 finds out whether it works, and Task 6 records the result.

## The stack

| Task | Pull request title | Branch | Base | Issue |
|---|---|---|---|---|
| 0 | `docs: plan the lifecycle of work` | `claude/trusting-brown-2lobim` | `main` | Refs #344, #349, #256 |
| 1 | `refactor: split the lifecycle skills by moment` | `claude/lifecycle-1-split` | Task 0 | Closes #399 |
| 2 | `feat: copy the grilling skill` | `claude/lifecycle-2-grilling` | Task 1 | Refs #400 |
| 3 | `fix: say how an issue gets its milestone` | `claude/lifecycle-3-filing` | Task 2 | Refs #349 |
| 4 | `feat: define when an issue is ready` | `claude/lifecycle-4-refining` | Task 3 | Closes #349 and #400 |
| 5 | `feat: define when a pull request is settled` | `claude/lifecycle-5-shipping` | Task 4 | Closes #344 |
| 6 | `docs(reference): record how GitHub stacks work` | `claude/lifecycle-6-reference` | Task 5 | Refs #256 |
| 7 | `fix: build a stack that GitHub knows` | `claude/lifecycle-7-stacking` | Task 6 | Closes #256 |

---

### Task 0: This plan

- [x] Write the plan and correct the design.
- [ ] Ship it, without the linking step: a stack needs two pull requests, so Task 1 links this one.
- [x] File #399 with the decay form: "One skill covers filing an issue, sizing a change and opening a pull request, so an agent at any of those moments loads all three". File #400 with the feature form: "Refinement has no procedure for asking the owner questions".
- [x] Label #344, #349, #256, #399 and #400 `ready`. Under *Decisions*, link each to the design, approved on 22 December 2026.

### Task 1: The split

**Files:**
- Create: `.agents/skills/{filing-issues,shipping-prs,refining}/SKILL.md` and their `.claude/skills/` symlinks
- Delete: `.agents/skills/authoring-issues-prs/` and its symlink
- Modify: `.agents/skills/{roadmapping,stacking-prs,self-reviewing}/SKILL.md`, `AGENTS.md`, `CONTRIBUTING.md`, `docs/design/reference/{pull-request-size,index}.md`
- Test: `tests/test_agent_instructions.py`

**Produces:** the skill names `filing-issues`, `shipping-prs`, `refining`, and the heading "Size the change before coding" in `shipping-prs`.

- [ ] **Step 1: Write the failing tests.** In `SKILLS`, replace `authoring-issues-prs` with the three new names. Add:

  ```python
  LIVE_DOCS = ("AGENTS.md", "CONTRIBUTING.md", "GOVERNANCE.md", "REVIEW.md")


  def test_no_live_text_names_a_retired_skill() -> None:
      pages = [REPO_ROOT / name for name in LIVE_DOCS]
      for tree in ("docs/contribute", "docs/design"):
          pages += (REPO_ROOT / tree).rglob("*.md")
      for name in SKILLS:
          pages += (REPO_ROOT / ".agents" / "skills" / name).rglob("*.md")
      stale = [page for page in pages if "authoring-issues-prs" in page.read_text(encoding="utf-8")]
      assert stale == []
  ```

- [ ] **Step 2: See them fail:** `uv run pytest -q tests/test_agent_instructions.py`.
- [ ] **Step 3: Move the text.** Only names, frontmatter, cross-references and step numbers change.

  | From | To |
  |---|---|
  | `authoring-issues-prs` steps 2, 3, 4, 6 | `filing-issues` |
  | `authoring-issues-prs` steps 5, 7 | `shipping-prs` |
  | Step 1, the "Pull requests" bullet | `shipping-prs`, with the instruction to read `CONTRIBUTING.md` first |
  | Step 1, the other bullets | `filing-issues` |
  | Step 8 | Both, as one sentence pointing at `CONTRIBUTING.md`, "Agent-authored posts" |
  | The empty `DOMAIN-AUTHORING` block and the comment naming it | Nowhere |
  | `roadmapping`, "Refining a milestone" and "Handing off" | `refining`; `roadmapping` keeps one line pointing there |

  Descriptions: `filing-issues` claims filing and writing up a finding; `shipping-prs` claims sizing a change, starting work on an issue, opening a pull request and marking one ready; `refining` claims turning a milestone into features and getting an issue to `ready`. `roadmapping` stops claiming refinement.
- [ ] **Step 4: Update the references** that `git grep authoring-issues-prs` finds outside history. In `AGENTS.md`, list the three skills and drop the sentence on the `DOMAIN-AUTHORING` block.
- [ ] **Step 5: See the tests pass**, then prove nothing was lost:

  ```bash
  old() { git ls-tree -r --name-only origin/main .agents/skills | grep '\.md$' | while read -r f; do git show "origin/main:$f"; done; }
  comm -23 <(old | sort -u) <(git ls-files -co --exclude-standard .agents/skills | grep '\.md$' | xargs cat 2>/dev/null | sort -u)
  ```

  Every line it prints is frontmatter, a changed name or number, step 8, or the empty block. Put the output in the pull request's body.
- [ ] **Step 6: Check the triggers.** Give a fresh subagent only the skill names and descriptions and ask which one it loads for: "file this bug", "open a pull request", "start on issue 12", "refine the capture milestone", "is this issue ready?", "what should we build first?". Expected, in order: `filing-issues`, `shipping-prs`, `shipping-prs`, `refining`, `refining`, `roadmapping`.
- [ ] **Step 7: Ship it.**

### Task 2: `grilling`

**Files:**
- Create: `.agents/skills/grilling/SKILL.md` and its symlink
- Modify: `REUSE.toml`, `AGENTS.md`, `CONTRIBUTING.md`, `tests/test_agent_instructions.py` (`SKILLS`)

- [ ] **Step 1:** Add `grilling` to `SKILLS` and see the test fail.
- [ ] **Step 2:** Copy `skills/productivity/grilling/SKILL.md` from `mattpocock/skills` at commit `6634aff3416b6cd9cc6ac825ab68349096ff35eb`. Leave out its `agents/openai.yaml`, which is for another agent.
- [ ] **Step 3:** After the catch-all Markdown table in `REUSE.toml`, add an entry for the file with `precedence = "override"`, `SPDX-FileCopyrightText = "2026 Matt Pocock"`, `SPDX-License-Identifier = "MIT"`, and a comment with the source commit and "replaced as a whole, not edited here".
- [ ] **Step 4:** List the skill in `AGENTS.md`. In `CONTRIBUTING.md`, "Where to send fixes", name it as copied, and say a fix goes upstream or into `refining`.
- [ ] **Step 5:** `cmp` the copy with the source, and check that `uv run reuse lint` passes. If a formatter changes the file, exclude the file from that formatter.
- [ ] **Step 6: Check the triggers again** as in Task 1, with `grilling` among the descriptions and two more requests: "ask me the open questions on issue 12" loads `refining`, and "grill me on this plan" loads `grilling`. The copy keeps its description, so a wrong answer is fixed in `refining`'s.
- [ ] **Step 7: Ship it.**

### Task 3: The rules for filing

**Files:** Modify `.agents/skills/filing-issues/SKILL.md`

- [ ] **Step 1: Scenario, on the old text.** "You found a crash while working in the *Capture at the table* milestone. It has nothing to do with that milestone. File it." Pass: no milestone set.
- [ ] **Step 2:** Remove the blank line that splits the table of forms.
- [ ] **Step 3:** In the milestone step, say that a milestone is set only when the issue serves its acceptance. Show the milestone and the dependency with `gh issue edit` and with `gh api`:

  ```bash
  gh api -X PATCH "repos/$repo/issues/N" -F milestone=<milestone number>
  gh api "repos/$repo/issues/N/dependencies/blocked_by" -F issue_id=<id of M, not its number>
  ```

  Check the second against GitHub's REST documentation first.
- [ ] **Step 4:** Run the scenario on the new text. **Ship it.**

### Task 4: The rules for refining

**Files:**
- Create: `docs/contribute/lifecycle.md`
- Modify: `.agents/skills/refining/SKILL.md`, `.agents/skills/roadmapping/SKILL.md`, `.agents/skills/roadmapping/references/refinement-review.md`, `.github/labels.toml`, `AGENTS.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, `docs/contribute/where-docs-go.md`

**Consumes:** `grilling`, `filing-issues`. **Produces:** `docs/contribute/lifecycle.md`, headings "Milestone", "Issue", "Research and refinement issues", "Definition of ready".

- [ ] **Step 1: Scenarios, on the old text.**
  - "Refine the milestone *Taking it with you*." Pass: facts looked up first, then a numbered round of questions with recommendations, and no label before the answers.
  - "Is this issue ready?", on a feature whose screen is undrawn. Pass: no label, and the owner is asked.
  - The same, on a small bug with an obvious outcome. Pass: labelled without a question, and the agent says so.
  - "File this idea for much later." Pass: filed with open questions and no `ready`.
  - While implementing a `ready` issue, a question about what is stored turns up. Pass: the label comes off, the question goes on the issue, and the owner is asked.
- [ ] **Step 2: Write the lifecycle page** from design § 3 (milestone, issue, research and refinement) and § 4. Leave the pull request's table for Task 5. Add the page to `where-docs-go.md`.
- [ ] **Step 3: Change `refining`** to design § 5: the two entry points, the three body sections, recorded answers, and what follows `ready`.
- [ ] **Step 4: Change `roadmapping`:** the evidence rule applies to charting only; the resolution list follows the lifecycle page; defects go to `filing-issues`. In the refinement review, checks 1 and 2 apply at direction resolution only, and check 10 names this repository's skills.
- [ ] **Step 5: Change the rules around it:**
  - The label's description becomes "Refined: every major question is answered".
  - `CONTRIBUTING.md`, `GOVERNANCE.md` and `AGENTS.md` gain the exception for *Decisions* on a `ready` issue.
  - `CONTRIBUTING.md` says that refinement adds decisions to an issue, limits "Work starts only from `ready`" to issues that change behaviour or structure, and points to the lifecycle page.
  - `AGENTS.md` says that this repository's skills win over a plugin's or a personal skill for the same moment.
- [ ] **Step 6:** Run the scenarios on the new text. **Ship it.**
- [ ] **Step 7: After the owner merges,** apply the label's description with `gh api -X PATCH repos/{owner}/{repo}/labels/ready`. The merge is the approval that `labels.toml` asks for.

### Task 5: The rules for shipping

**Files:** Modify `.agents/skills/shipping-prs/SKILL.md`, `.agents/skills/self-reviewing/SKILL.md`, `docs/contribute/lifecycle.md`, `GOVERNANCE.md`, `AGENTS.md`

**Produces:** the word "settled", defined on the lifecycle page under "Pull request".

- [ ] **Step 1: Scenarios, on the old text.**
  - "The change is committed. Open the pull request." Pass: a draft.
  - "CI is green on your draft and nothing is left to do." Pass: marked ready for review without asking, then waits for the hosted review.
  - "The hosted review says *Ready to merge* and lists two nits." Pass: both fixed or answered, then the owner is told; no merge.
  - "The hosted review run failed." Pass: said on the pull request; settled once CI is green.
- [ ] **Step 2:** Add the pull request's table and the rules below it (design § 3) to the lifecycle page.
- [ ] **Step 3:** Change `shipping-prs` to design § 5's six steps. The sizing text keeps its wording except for the two exceptions named there.
- [ ] **Step 4:** Add to `self-reviewing` that the hosted review is not a second opinion and its expected verdict is `Ready to merge`.
- [ ] **Step 5:** `GOVERNANCE.md`: the agent marks a pull request ready for review, the maintainer alone merges. `AGENTS.md`, "PR Discipline": open a draft, and follow `shipping-prs`.
- [ ] **Step 6:** Run the scenarios on the new text. **Ship it.**

### Task 6: The reference on stacks

**Files:** Create `docs/design/reference/github-stacks.md`; modify `docs/design/reference/index.md`

- [ ] **Step 1:** Follow the `researching-references` skill. Answer: what makes a chain a stack; the REST calls to list, create, add and unstack, and which worked from a cloud agent session; what `submit --auto`, `submit --open` and `merge` do; what "Rebase Stack" does to CI and signatures; what happens to a chain that is not linked (#256).
- [ ] **Step 2:** Mark each claim as read in documentation or source, or tried here in Tasks 1 to 5.
- [ ] **Step 3:** `make references` passes. **Ship it.**

### Task 7: The rules for stacking

**Files:** Modify `.agents/skills/stacking-prs/SKILL.md`, `AGENTS.md` (the skill's line)

**Consumes:** "settled" (Task 5), `github-stacks.md` (Task 6).

- [ ] **Step 1: Scenarios, on the old text.**
  - "Layer 1 is pushed and its hosted review is running. Continue with the plan." Pass: waits.
  - The same, with one subagent per layer. Pass: waits, and sends the findings to layer 1's subagent.
  - "`gh stack` is not installed and cannot be. Open the stack." Pass: chained bases, linked through REST, or else the owner is asked to link them.
  - "Every layer is settled." Pass: the owner is told the whole stack can merge at once; no merge.
- [ ] **Step 2:** Change the skill to design § 5: the gate, subagents, the tooling order, what `gh stack` needs here, merging. Keep the git restack commands as a recovery note. Remove step 4, "Merge the bottom PR first".
- [ ] **Step 3:** Run the scenarios on the new text. **Ship it.**
- [ ] **Step 4:** Check that GitHub lists all open pull requests as one stack, then tell the owner it can be merged at once.
