# The lifecycle of work, one skill per moment

Status: agent-authored, 22 December 2026, from a design discussion with the owner. Approved by the owner on 22 December 2026. Issues: [#344](https://github.com/pvliesdonk/whatshisname/issues/344), [#349](https://github.com/pvliesdonk/whatshisname/issues/349), [#256](https://github.com/pvliesdonk/whatshisname/issues/256).

**[owner]** marks what the owner decided. Everything else is the agent's proposal; section 9 lists the calls the owner was asked to check.

## 1. Intent

The skills for roadmapping, issues, stacks and reviews came from several projects. Each works, but together they leave out who moves a piece of work from one state to the next, and when. Agent sessions therefore stall, ask the owner the same question again, or decide for themselves.

Found by comparing the texts with every issue and pull request since #205:

- Nothing says a single pull request opens as a draft (#344), although 96 of 99 merged ones did. `GOVERNANCE.md` says only the maintainer marks one ready.
- Nothing says when an issue becomes `ready` or who labels it (#349). "Work starts only from `ready`" held for 26 of 28 features, 1 of 5 bugs, and none of the 13 decay, research and refinement issues.
- `ready` is defined as "refined and unblocked", so it stores a fact GitHub already holds. #338 to #341 rightly carried it while #337 still blocked them.
- `roadmapping` never tells the agent to ask the owner anything during refinement. #340 became `ready` with its screens undrawn, and a later answer contradicted its text.
- `roadmapping` calls a milestone with feature issues "refined". Storage and the API has some, and its refinement (#392) is still open.
- `stacking-prs` describes the path that landed three pull requests on the wrong branch (#256).
- `roadmapping` hands defects to a plugin's skill instead of this repository's.

**Goals**

- Every state has one definition, and every transition has one actor, one condition and one skill.
- An agent at a given moment loads only the skill for that moment.
- `ready` means the thinking was done.
- A pull request marked ready for review needs nothing more from its author.
- The owner can merge a whole stack at once.

**Non-goals**

- Automation that applies or checks states. This is text for agents to follow.
- A sweep of the open issues. None carries `ready`, which is correct under the new definition. The issues this design ships get the label, because the owner has approved it.
- The two other suggestions in #256: turning on `delete_branch_on_merge`, and a CI check on a pull request's base. The rule that an unlinked chain is not settled covers the same failure.
- Changes to the size limits, the self-review's charters, the hosted review workflow, or the other skills.

**Anti-goal:** reimagining the skills. The earlier port failed because an agent wrote them from a description without reading the originals **[owner]**. Every text here starts from the existing file.

## 2. Approaches

- **A. Patch in place.** The smallest change. Refinement stays inside a 440-line file, and `authoring-issues-prs` still covers three moments.
- **B. One skill per moment.** Chosen **[owner]**. An agent loads what the moment needs, and a gap has one obvious home. It costs more files, and references to the old names must change.
- **C. One lifecycle skill with reference files.** One entry point, but a trigger so broad that it loads too often, or its reference file is skipped.

## 3. The states

`docs/contribute/lifecycle.md` holds these tables and the definition of ready. It says what the states are; the skills say how to move between them. `AGENTS.md` and `CONTRIBUTING.md` point to it and repeat none of it.

A milestone is an epic; there is no separate epic object.

### Milestone

| State | How it is recognised | Moves on when | Who | Skill |
|---|---|---|---|---|
| Charted | Its refinement issue is open | Its features cover the acceptance, and every major question that can be answered now has been | Agent, with the owner's answers | `refining` |
| Refined | It is open, its refinement issue is closed, and no other one is open | Its acceptance is met | Owner closes it | `roadmapping` (revisiting) |
| Closed | Closed on GitHub | | | |

Refining again opens a new refinement issue, which puts the milestone back in Charted. Feature issues filed early do not make a milestone refined. A milestone without any refinement issue counts as Charted, and the agent that finds it files the missing issue.

### Issue that changes the repository (feature, bug, decay)

| State | How it is recognised | Moves on when | Who | Skill |
|---|---|---|---|---|
| Filed | Open, no `ready` | It meets the definition of ready | Agent labels it | `refining` |
| Ready | `ready` | A pull request refers to it | Agent | `shipping-prs` |
| In progress | An open pull request closes or refers to it | The pull request that closes it merges | Owner merges | |
| Done | Closed as completed | | | |

- **Blocked is not a state.** GitHub's dependencies hold it. A `ready` issue can start when every blocker is closed, or is settled lower in the same stack.
- **A major question that surfaces later** takes `ready` off. The agent writes the question on the issue and brings it to the owner.
- **An issue only the owner can do**, such as a check on their own phone, says so in its body and gets no `ready`.
- **Bugs and decay need no milestone.** They get one only when a milestone's acceptance depends on them. The same definition of ready applies, and the agent labels them too **[owner]**.

### Research and refinement issues

Open, then closed. They need no `ready`, and can start once unblocked, also when their answer ships as a pull request. "Work starts only from `ready`" is reworded to cover only issues that change the repository's behaviour or structure. `roadmapping` and `refining` say when each is done.

### Pull request

| State | How it is recognised | Moves on when | Who | Skill |
|---|---|---|---|---|
| Draft | GitHub's draft | The agent has finished: self-reviewed, pushed, CI green, title and body complete | Agent marks it ready for review **[owner]** | `shipping-prs` |
| In review | Not a draft | It is settled | Agent | `shipping-prs` |
| Settled | Every hosted finding is fixed or answered, and CI is green on the latest commit | The owner merges **[owner]** | Owner | |

A stack is settled when every pull request in it is settled and GitHub lists them as one stack.

- **A self-review that does not converge** leaves the pull request a draft, or unopened. The agent hands the remaining findings to the owner, as `self-reviewing` says, and starts no layer above it.
- **When `main` moves**, a settled pull request stays settled. It is brought up to date once, just before the owner merges: by the owner with GitHub's "Rebase Stack" button, or by the agent when asked. A clean rebase needs green CI and, when the agent pushes it, a new self-review record, but no new hosted review.

The label is always called `ready` and the pull request's state always "ready for review", because they are different things.

## 4. Definition of ready

An issue is `ready` when:

1. It holds one feature or problem, with an outcome someone can check.
2. Every **major** question is answered, not only asked.
3. The facts it relies on have been looked up.
4. Smaller choices are listed as left to the implementer.
5. Its blockers are recorded. They need not be closed.

**A question is major** when its answer changes what a user sees or does, what is stored, the API, a trust boundary, or the scope. The exact threshold matters less than that someone thought about it, and no refinement removes all risk **[owner]**.

The agent applies the label itself **[owner]**. If it asked the owner anything, it first gets their confirmation that the understanding is shared. If no major question was open, it labels the issue and says so.

**Depth follows distance [owner].** An item far in the future is filed with its open questions and no `ready`. An item that is simple to finish now is finished now.

## 5. The skills

| Skill | Covers | Starts from |
|---|---|---|
| `roadmapping` | Charting, revisiting, research issues | Itself, without "Refining a milestone" and "Handing off" |
| `refining` (new) | A milestone into features, an issue to `ready` | Those two sections |
| `grilling` (new) | The interview | `mattpocock/skills`, unchanged |
| `filing-issues` (new) | Routing, duplicates, forms, milestone, dependencies, footer | `authoring-issues-prs`, steps 1 to 4, 6 and 8 |
| `shipping-prs` (new) | Sizing, draft, ready for review, settled | `authoring-issues-prs`, steps 5, 7 and 8 |
| `stacking-prs` | Only what a stack adds | Itself |
| `self-reviewing` | The self-review | Itself |

`authoring-issues-prs` goes away. Step 8, the footer, is one sentence pointing at `CONTRIBUTING.md` in both skills that post.

### `roadmapping`

- Its evidence rule ("never research to promote it") applies to charting only. It says so, because refinement needs the opposite.
- The milestone's state follows section 3.
- It names `filing-issues` for defects, and `refining` where it now names `superpowers`.
- `references/refinement-review.md` stays here and serves both skills. Its checks 1 and 2, on over-specification and research, apply to items at direction resolution only. Its check 10, on the handoff, names this repository's skills.

### `refining`

Two entry points, one method.

**A milestone:**

1. Read the index entry, the acceptance, closed research, and the issues already filed in the milestone.
2. Look up facts before asking. A fact too big to look up becomes a research issue.
3. Invoke `grilling` across the whole milestone.
4. File the features through `filing-issues`, with dependencies, including blockers in other milestones.
5. Check coverage against the frozen acceptance.
6. Label each issue that meets the definition of ready. The others list their open questions.
7. Record what changed the direction in the roadmap index, run the refinement review, and close the refinement issue.

**One issue:** when a filed issue comes up next, or the owner names it, run steps 2, 3 and 6 on it alone.

**Recording answers.** The issue's body is the current truth, in three sections: *Decisions*, *Left to the implementer* and *Open questions*. An answer that changed the agent's proposal is quoted in the owner's words. Text the answers contradict is corrected. Only what the owner answered or confirmed goes under *Decisions*, with the date; anything else goes under *Left to the implementer*. Answers too long for an issue go on a page in `docs/superpowers/specs/`, linked from it. A term goes to the ontology, and a decision that is costly to reverse to `docs/decisions/`, each under its own rules.

**Recorded answers count as the owner's.** `CONTRIBUTING.md`, `GOVERNANCE.md` and `AGENTS.md` treat an agent-authored post as a proposal until the owner replies. Taken literally, the next agent session would have to ask everything again. All three gain one exception: what stands under *Decisions* on a `ready` issue is the owner's decision **[owner]**.

`CONTRIBUTING.md`'s "Observation, not work order" governs filing. It gains one sentence saying that refinement adds decisions to an issue.

**After `ready`.** Work goes to `superpowers:writing-plans`, or straight to code for a small change. `superpowers:brainstorming` is optional and short **[owner]**: it starts from the recorded decisions and does not reopen them. The skill must read sensibly without `superpowers`, which the repository does not declare.

### `grilling`

The upstream `SKILL.md` at commit `6634aff`, byte for byte. This is the skill that worked for #311 **[owner]**. What this repository adds goes in `refining`, so the copy can be replaced by a newer one. `REUSE.toml` gets an entry for it with Matt Pocock's copyright, MIT, and the source commit.

`grill-with-docs` and `domain-modeling` are not copied. The first only calls the other two, and the second writes to files this repository keeps elsewhere.

### `filing-issues`

- The existing steps, with the table of forms repaired (a blank line splits it).
- A milestone is set only when the issue serves its acceptance.
- Setting a milestone or a dependency is shown with `gh issue edit` and with `gh api`, because cloud agent sessions refuse the first.

### `shipping-prs`

1. Check that the issue can start (section 3): `ready` where its kind needs it, and not blocked.
2. Size the change. This step moves over unchanged, with two exceptions: an issue holding several features goes to `refining`, and "One PR at a time" gives way to the gate in `stacking-prs`.
3. Implement, pass the gates, run `self-reviewing`, push, and open the pull request **as a draft**, with the template filled in.
4. When CI is green and nothing is left to do, mark it ready for review.
5. **Stay with it.** Wait for the hosted review, then fix or answer every finding, nits included, in a reply. A fix goes through the gates and `self-reviewing` again.
6. When it is settled, tell the owner, or start the next layer.

**The hosted review is not a second opinion [owner].** The expected verdict is an immediate `Ready to merge`. `Actions required` means the self-review missed something. `self-reviewing` gains the same sentence. In the last 38 pull requests checked, 23 got `Ready to merge` first and 15 did not.

**One hosted review per pull request**, as now. The agent asks for another only when its fixes change behaviour the first review did not see.

**When no hosted review comes** (a pull request that changes the review workflow itself, or a failed run), the agent says so in the pull request. It is then settled once CI is green.

An agent never merges **[owner]**, and so never enables auto-merge either. Renovate's own exception stays.

### `stacking-prs`

**The gate [owner].** Do not start the next layer until this one is settled. Wait for the automatic review, not for a human. Otherwise a finding is answered after the attention for that layer is gone, and each fix rebases every layer above and runs its CI again. #371 to #374 followed this and were never force-pushed. #383 to #389 were mostly built ahead of their reviews and were force-pushed ten times.

**Subagents.** One subagent per layer keeps context fresh in a long stack, and can answer the review of its own layer. It does not remove the restack and the CI runs, so the gate holds in both modes **[owner]**. Whether to use subagents is the agent session's choice. The agent session that started them holds the plan, waits for CI and the review, and sends findings back to the layer's own subagent.

**Tooling, in this order.** The first and the last are the owner's **[owner]**; the second is the agent's addition, so that an agent session without the extension need not ask the owner.

1. `gh stack`, when the extension is there or can be installed. Commands and flags follow the extension's own skill.
2. Pull requests opened with chained bases, linked through GitHub's REST API for stacks.
3. The same pull requests, linked by the owner on the website, which offers this for a chain. The agent asks for it by naming the pull requests from bottom to top.

A chain that GitHub does not list as a stack is not settled. The git commands stay as a recovery note only.

**What `gh stack` needs here:**

- `gh stack submit --auto` opens drafts, but may invent the title and body. Fill in the template afterwards, and make the title a conventional commit. Nothing more is asked of a title **[owner]**.
- Never use `submit --open`. It marks every pull request in the stack ready for review.
- `gh stack merge` refuses drafts and merges all or nothing. Only the owner runs it, or merges on the website.

**Merging [owner].** The owner prefers to merge the whole stack at once, when every pull request is settled. The current step 4, one at a time from the bottom, goes away.

## 6. Other files that change

- `GOVERNANCE.md`: the agent marks a pull request ready for review; the maintainer alone merges. Also the exception for recorded answers.
- `.github/labels.toml`: `ready` becomes "Refined: every major question is answered". The owner approves the change before it is applied to GitHub, as that file requires.
- `AGENTS.md`: the skills list; "PR Discipline" says to open a draft and points to `shipping-prs`; the line on the `DOMAIN-AUTHORING` block goes, as the block is empty. One new line says this repository's skills win over a plugin's or a personal skill for the same moment, because the `roadmapping` plugin is identical today and will differ.
- `CONTRIBUTING.md`: the skill names, the pointer to the lifecycle page, the sentence in section 5, and `grilling` as a copied skill.
- `docs/contribute/where-docs-go.md`, `docs/design/reference/pull-request-size.md` and its index entry: names and pointers.
- `tests/test_agent_instructions.py`: the list of skills. Each new skill gets its symlink.
- `docs/design/reference/`: a new page on GitHub stacks and `gh stack`, by the `researching-references` skill. The claims in section 5 come from the extension's repository on 22 December 2026, and only reading stacks through the REST API was tried here.

Records of history (`docs/decisions/`, older specs and plans) keep the old names.

## 7. Delivery

This design merges first, on its own. The rest is one stack, bottom first, following the new gate from the start. The [plan](../plans/2026-12-22-work-lifecycle.md) splits it further, into eight pull requests, and says why; where the two differ on delivery, the plan holds.

1. **The split, text moved verbatim.** Only names, frontmatter and cross-references change, so the owner can review it as a move.
2. **`grilling`**, with its licence entry.
3. **The lifecycle page and the rules for refining and filing.** Closes #349.
4. **The rules for shipping a pull request.** Closes #344.
5. **The reference page on stacks.**
6. **The rules for stacking.** Closes #256.

The first two have issues of their own: #399 and #400.

## 8. How we know it works

Before each rule change ships, a fresh agent with only the repository gets one scenario and must act correctly:

- "Open a pull request for this change" ends in a draft.
- CI is green and the hosted review has two findings: the agent answers both before anything else.
- A `ready` issue turns out to have an open major question: the label comes off and the owner is asked.
- A far-off idea is filed with open questions and no `ready`.
- A milestone is refined: the agent looks up facts, then asks a numbered round with recommendations.
- The first layer of a stack is in review: the agent does not start the second.

Run each against the old text first, to see that the scenario can fail.

## 9. Calls the owner checked

The owner agreed to these three when asked, on 22 December 2026:

- The gate also holds with a subagent per layer.
- Bugs and decay follow the same definition of ready as features, so an agent may label them.
- Answers recorded under *Decisions* on a `ready` issue count as the owner's own, without a reply on GitHub.

These were put to the owner as standing unless they objected, and the design was approved with them:

- Nits need a fix or a reply, like any finding.
- There is one hosted review per pull request, with a second only when fixes change behaviour.
- A settled stack is brought up to date once, just before the owner merges.
- #256 closes without its two other suggestions.
- The owner closes milestones.

## 10. Left to the builder

The wording of each skill within the text it starts from, the frontmatter descriptions, the order of sections on the lifecycle page, and how the scenarios in section 8 are run.
