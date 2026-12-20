# Sample Data for the Screens Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One sample campaign, in the shape the capture screens take as input, checked by a test that it keeps its own promises.

**Architecture:** The shapes the screens take live in `client/src/lib/view/types.ts`; the sample is data in `client/src/lib/sample/campaign.json`, typed by `client/src/lib/sample/campaign.ts`. Nothing is worked out in the client: rows carry their latest session, entries carry their session and writers. No screen uses it yet (#337 will).

**Tech Stack:** TypeScript, SvelteKit's client project, Vitest with size tags.

**Spec:** `docs/superpowers/specs/2026-12-20-sample-data-design.md` (issue #332)

## Global Constraints

- Every source file starts with `SPDX-FileCopyrightText: 2026 Peter van Liesdonk` and `SPDX-License-Identifier: MIT` in its comment syntax; the JSON file instead gets an explicit path in `REUSE.toml`'s first table.
- Every test carries exactly one size tag; these are `small`.
- No code names a list (capture flow, section 6): list names appear only in the JSON file and in the test's assertions.
- The five lists, in this order: `Quests`, `Places`, `People & things`, `Lore & rumours`, `Loot`; `Quests` and `Loot` have a checkbox.
- Content is English and the project's own: no names, places or characters from published games.
- Terms as the ontology defines them: campaign, list, entity, journal, entry, session, member, mention.
- Commits signed off (`git commit -s`), conventional subjects.

## Review Focus

- A word too long for a phone's line (a title with one 30-character word): the screens must wrap or break it. Task 2 adds it as an awkward case.
- Accented letters in a title (`Château`) and an ampersand in text: the screens must show them as written. Task 2 adds both.
- An entity whose summary is empty: rows and panels must not show a blank line as content. Task 2 adds it.
- A mention of an entity whose title appears differently in the text around it: the mention shows the entity's current title. Task 1's mention test pins that every mention's title equals its entity's.
- A session date: written as an ISO date (`YYYY-MM-DD`), shown by the screens in the phone's format later. Task 1's session test pins the format.

---

### Task 1: The shapes, the loader and the sample's promises

**Files:**
- Create: `client/src/lib/view/types.ts`
- Create: `client/src/lib/sample/campaign.json` (a minimal campaign for now: the five lists, two sessions, two entities with one entry each, one mention)
- Create: `client/src/lib/sample/campaign.ts`
- Test: `client/src/lib/sample/campaign.test.ts`
- Modify: `REUSE.toml` (add `"client/src/lib/sample/campaign.json",` to the first table's `path`, in sorted place)

**Interfaces:**
- Produces, in `#lib/view/types.ts`, all members `readonly`:
  - `SessionView { number: number; date: string; title?: string }`
  - `EntityRow { id: string; title: string; summary: string; latestSession?: number }`
  - `ListView { id: string; name: string; hasCheckbox: boolean; rows: readonly EntityRow[] }`
  - `EntryPart = { text: string } | { mention: { id: string; title: string } }`
  - `EntryView { session: number; writtenBy: readonly string[]; parts: readonly EntryPart[] }`
  - `EntityPanel { id: string; listId: string; title: string; summary: string; entries: readonly EntryView[] }`
  - `CampaignView { name: string; sessions: readonly SessionView[]; lists: readonly ListView[]; entities: readonly EntityPanel[] }`
- Produces, in `#lib/sample/campaign.ts`: `export const sampleCampaign: CampaignView`, the JSON file typed. Annotate the import directly; if TypeScript's inferred JSON type will not assign to the union `EntryPart`, use `as CampaignView` with a comment saying the test checks each part's shape.

- [ ] **Step 1: Write the failing tests** in `campaign.test.ts`, one `describe('sampleCampaign', { tags: ['small'] }, ...)`:
  - `it('holds the five lists in the flow's order')`: `sampleCampaign.lists.map((l) => l.name)` equals the five names above; `hasCheckbox` is `true` for `Quests` and `Loot` only.
  - `it('gives every row a panel in the same list with the same title and summary')`: for each list and row, exactly one entity has the row's `id`, its `listId` is the list's `id`, and its `title` and `summary` equal the row's; and every entity appears as exactly one row.
  - `it('gives each row the session of its panel's last entry, or none')`: `row.latestSession` equals the last entry's `session`, and is `undefined` when the panel has no entries.
  - `it('keeps each journal's entries in session order, at most one per session')`: each panel's entry sessions are strictly increasing.
  - `it('names only sessions the campaign has, each dated YYYY-MM-DD')`: every entry's `session` is a `number` in `sessions`; session numbers are strictly increasing; every `date` matches `/^\d{4}-\d{2}-\d{2}$/`.
  - `it('names in every mention an entity that exists, by its title')`: for each `mention` part, an entity with that `id` exists and its `title` equals the mention's `title`.
  - `it('gives every entry at least one writer and parts of one kind each')`: `writtenBy` is non-empty; `parts` is non-empty; each part has exactly one own key, `text` (a non-empty string) or `mention`.

- [ ] **Step 2: Run them to see them fail**

Run: `cd client && npx vitest run src/lib/sample/campaign.test.ts`
Expected: FAIL, `campaign.ts` not found.

- [ ] **Step 3: Write `types.ts`, the minimal `campaign.json` and `campaign.ts`** as the Interfaces block says. Each type gets a one-line doc comment saying what a screen shows from it; `types.ts`'s header comment says these are the shapes the screens take, worked out by the server, not the client (design page, section 10).

- [ ] **Step 4: Run them to see them pass**

Run: `cd client && npx vitest run src/lib/sample/campaign.test.ts`
Expected: PASS, 7 tests.

- [ ] **Step 5: Run the gates and commit**

Run: `make format && make lint && make types && make licences`
Expected: all pass.

```bash
git add client/src/lib/view/types.ts client/src/lib/sample/ REUSE.toml
git commit -s -m "feat(client): give the screens the shapes they take and a sample campaign"
```

### Task 2: The full sample, with every awkward case, and its page in the design

**Files:**
- Modify: `client/src/lib/sample/campaign.json` (the whole campaign)
- Modify: `client/src/lib/sample/campaign.test.ts` (the awkward cases)
- Modify: `docs/design/architecture.md` (the Client section's "What it holds" table)

**Interfaces:**
- Consumes: `CampaignView` and its parts from Task 1; `sampleCampaign`.

- [ ] **Step 1: Write the failing test** `it.each` over named predicates on `sampleCampaign`, titled `'holds %s'`, each expecting `true`:
  - `'a title of at least 60 characters'`
  - `'a title with a word of at least 30 letters'`
  - `'a title with an accented letter'` (`/[À-ÿ]/`)
  - `'a summary of at least 120 characters'`
  - `'an entity with an empty summary'`
  - `'an entry of at least three paragraphs'` (its text parts joined contain two or more `\n\n`)
  - `'a text with an ampersand'`
  - `'a list with no entities'`
  - `'an entity with no entry'`
  - `'an entry written by two members'`
  - `'a mention of an entity in another list'`
  - `'a session with a title and one without'`
  - `'three sessions and at least twelve entities'`

- [ ] **Step 2: Run it to see the cases fail**

Run: `cd client && npx vitest run src/lib/sample/campaign.test.ts`
Expected: FAIL on the cases the minimal sample lacks.

- [ ] **Step 3: Write the full campaign in `campaign.json`**: an original fantasy campaign, three sessions in 2026, about a dozen entities spread over four of the five lists (one list left empty), three or four members' names, entries that read like notes taken at a table, mentions across lists. Keep Task 1's promises.

- [ ] **Step 4: Run all the sample's tests to see them pass**

Run: `cd client && npx vitest run src/lib/sample/campaign.test.ts`
Expected: PASS, 7 tests and 13 cases.

- [ ] **Step 5: Add two rows to `docs/design/architecture.md`'s Client table**, after `src/lib/config.ts`:
  - `src/lib/view/`: the shapes the screens take as input (`types.ts`): a list's rows, an entity's panel with its journal's entries, the campaign's sessions. What they carry that is worked out, such as a session's number or who wrote an entry, the server works out; the client works out nothing from them.
  - `src/lib/sample/`: a sample campaign in those shapes (`campaign.json`, typed by `campaign.ts`), for designing and checking the screens before the API serves campaigns (#332); a test holds its promises and its awkward cases. It gives way to the API's data.

- [ ] **Step 6: Run the gates and commit**

Run: `make check`
Expected: passes.

```bash
git add client/src/lib/sample/ docs/design/architecture.md
git commit -s -m "feat(client): fill the sample campaign with the cases the screens must survive"
```
