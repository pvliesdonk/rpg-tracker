# Capture at the table: plan

Status: agent-authored, 24 December 2026. Milestone [Capture at the table](https://github.com/pvliesdonk/whatshisname/milestone/3): its sixteen `ready` issues, [#502](https://github.com/pvliesdonk/whatshisname/issues/502) to [#517](https://github.com/pvliesdonk/whatshisname/issues/517), as one stack (the `stacking-prs` skill). What each issue asks for and what the owner decided stands on the issue; how it works, in the [capture flow](../specs/2026-12-20-capture-flow.md) (section 12 wins over the rest), the [API design](../specs/2026-12-23-api-design.md), the [storage design](../specs/2026-12-22-storage-design.md) and the [model page](../specs/2026-12-19-domain-model.md). This page only divides the work.

- **The order** follows GitHub's issue dependencies. Where they leave a choice, what the API gains stands directly below the screen that uses it, so that a shape the screen proves wrong is near.
- **[#518](https://github.com/pvliesdonk/whatshisname/issues/518) is not here**: the owner times capture against paper. It waits for #508, so it can be done once the stack is merged up to section 25.
- **Sizes** are an estimate against the `shipping-prs` skill's limits. A section that turns out bigger is split before it is coded, and this page changes with it.
- **One subagent builds each pull request** and answers its hosted review. The next one starts when it is settled.
- **A section is marked done in the pull request above it**, since a commit on a settled branch would restack everything above.
- **Every section ends with the same task**: pass the gates in `AGENTS.md`, run the `self-reviewing` skill against the pull request's base, fix or justify every finding, push, open the pull request as a draft on its base, add it to the stack, and take it through the `shipping-prs` skill, steps 5 and 6, until it is settled.
- **Each section's base** is the branch of the section above it on this page; the first one's is `main`.

What holds for every section:

- **The server works out what is worked out** (API design, section 10), and the client shows it. A moment is served, never a yes or no that the clock changes: the shapes `entrySession` and `askSession` of `client/src/lib/view/types.ts` came before that design and go.
- **The screens take the API's generated types.** `types.ts` goes as each screen is connected.
- **The sample page** at `#/sample` stays while a later section still needs it, and goes in the last one.
- **What is typed is never replaced** by something read from the server.
- **The drawings** are on the [canvas](https://claude.ai/artifact/6DyRJLtqfHg4S7BriUrD82), read again before a screen is built from one.

## The notebook opens on the campaign (#502)

### 1. feat(api): give the entities most recently changed first

Branch `feat/502-entity-order`. Refs #502. Done: [#520](https://github.com/pvliesdonk/whatshisname/pull/520).

The order the owner chose, as a rule of the server's domain. What counts as a change of an entity is worked out from the history, so that a later section adds its entries.

- **For later sections:** the rule is `most_recently_changed_first` in `whatshisname.domain.order`, which takes the number of each entity's last change. `find_entities` in storage works that number out from the entity's versions; section 15 has it look at the entries of the entity's journal too.
- **Of entities last touched by one change**, such as those of sections 18 and 33, the one added last comes first.

### 2. refactor(client): give the screens the API's shapes

Branch `refactor/502-api-shapes`. Refs #502. Done: [#521](https://github.com/pvliesdonk/whatshisname/pull/521).

The main screen, the list and the panel's title and summary take the generated types; the sample is brought into those shapes. No behaviour changes.

- **For later sections:** `List` and `Entity` come from `client/src/lib/api/client.ts`. `MainScreen` takes the lists and all entities, and filters each list's rows itself, by `list_id`.
- **Leaving archived lists out** is section 3's: `CampaignReader` does it once, before the lists reach the main screen and the sheet. `MainScreen` shows every list it is given, and an entity in a list it is not given has no row.
- **An entity's latest session is an optional input beside it** (`latestSessions`, by the entity's id), until section 15 serves it. The panel takes the journal's entries beside the entity too.

### 3. feat(client): open the notebook on the campaign

Branch `feat/502-open-campaign`. Refs #502. Done: [#524](https://github.com/pvliesdonk/whatshisname/pull/524).

The start page shows the campaign's lists and entities in place of the example coins, keeps the menu, and says when the campaign cannot be read, with a way to try again.

- **For later sections:** `CampaignReader` (`client/src/lib/campaign.svelte.ts`) holds what was read. `read()` reads everything again and keeps the old content until the new is there, or if it fails; the page then shows nothing of that failure, which section 5 decides. Of reads that overlap, the one asked for last counts.
- **Positions:** the lists and the entities each keep the `position` of their own read, for `based_on`.
- **`href` and `onadd` of `MainScreen` are optional:** without them a row is text and there is no ＋. Section 4 gives `href` and can make it required again; section 7 needs the screen without ＋.
- **On a tablet** the list takes the whole width until section 4 puts the panel beside it.
- **Browser tests:** `client/e2e/campaign.ts` gives the real campaign and its lists, and answers the read of the entities with a test's own. The tests' user has no member and cannot add any, and every test shares one database, so an entity really added in section 8 shows in the others: look for it by a title of its own. For Vitest, `client/tests/support/campaign.ts` stands in for the server.

### 4. feat(client): open an entity from its row

Branch `feat/502-entity-panel`. Refs #502. Done: [#525](https://github.com/pvliesdonk/whatshisname/pull/525).

The panel over the list on a phone and beside it on a tablet, with an address of its own. No journal, and no control that does nothing.

- **For later sections:** `MainAndPanel` (`client/src/lib/view/`) lays out the main screen and the panel, finds the entity the address names, and holds Back, the history and the document's title. The front page and the sample share it.
- **The address** is `#/<an entity's id>`, `resolve('/[[entity]]', { entity })`. A route added later with a name of its own goes before it.
- **`EntityPanel` offers what it is given:** the journal with `entries` (section 19), the bar with `onanswer` and a session or a question (20), Edit with `onedit` (26), More with `onmore` (29), Correct with `oncorrect` (31), which is not told the entry yet.
- **For section 5:** the open panel follows new content in place, with its focus. When the entity itself is gone, or its list, the panel closes and the page says "There is no entity to show at this address."; focus is then nowhere.
- **`href` of `MainScreen` is always given now**, so it can be required again, and `EntityList`'s row without a link can go.
- **The pane says "to see its journal"**, the owner's words, which come true in section 19.
- **The page has the window's height from the layout**, under what that says of an ended login.

### 5. feat(client): read the campaign again when the user returns

Branch `feat/502-read-again`. Closes #502 and #369. Done: [#526](https://github.com/pvliesdonk/whatshisname/pull/526).

On returning to the notebook and on opening an entity. When the list in view is gone, the first list shows and the row follows its tab ([#369](https://github.com/pvliesdonk/whatshisname/issues/369)).

- **For later sections:** `read()` in the front page is the one way to read the campaign again; call it after each save. It does nothing once the login has ended.
- **Content changes in place:** the open panel stays the same element while its entity is there, so what is typed in it stays. It closes when a read finds the entity or its list gone, and takes a field's text with it: sections 20 and 23 to 26 meet that. Nothing in this milestone removes either.
- **A field that starts from read content** (sections 26 and 31) must copy it once and not follow it.
- **Focus:** the page gives it back after a read when a row moved or went. A sheet opened over the page needs nothing for that while it keeps its own focus.
- **When a read fails** over what is shown, a line above everything says so (`reader.failed`). A save that failed is another thing, and is said where the text is (section 24).
- **Left out, a refactoring:** `href` of `MainScreen` can still be required, and `EntityList`'s row without a link can go (section 4).

## Who the user is (#514, #515)

### 6. feat(api): tell a user who they are

Branch `feat/514-who-am-i`. Closes #514. Done: [#527](https://github.com/pvliesdonk/whatshisname/pull/527).

The user's id and subject on `/api/me`, to that user only. Threat model.

- **For section 7:** `readCurrentUser` gives `id`, `name` and `subject`, none of them ever null. The line shows `subject`, which the roster file needs, and not `id`. The README, "Temporary: the campaign's members", sends people to `/api/me` for it until the screen shows it.
- **Whether the user is a member** a client works out itself: one of the campaign's members (`GET .../members`, which `client.ts` does not call yet) has `user_id` equal to `id` and is not `archived`.
- **The browser tests' user** has a name for a subject, the one given to the developer's script.

### 7. feat(client): tell a user without a member why they cannot write

Branch `feat/515-not-in-roster`. Closes #515.

Before any screen writes, so that every later one asks the same question in one place.

- **For later sections:** `reader.content.member` is the member the user writes as, and `undefined` when they may not write: offer ＋ (section 8), the panel's field (20), Edit (26), More (29) and Correct (31) only with one. Without `content` it is not known, and there is nothing to offer them on.
- **The line is already there,** once, at the foot of the window on every width, so none of them says anything in place of its control.
- **A write can still be refused** with `not-a-member`, when the user's member went while the page was open; `read()` then brings the line.
- **Browser tests:** `giveMembers(page, [])` in `client/e2e/campaign.ts` makes the user one without a member, whatever the tests' server has, so the tests of this section hold when section 8 makes that user a member. The others see the line until then.
- **`/api/me` is asked with each read of the campaign,** so a test that counts loads of the page counts `/api/version`.

## Adding an entity (#503)

### 8. feat(client): add an entity from the sheet

Branch `feat/503-add-entity`. Refs #503.

Saves with a `request_id`, closes when the server has confirmed, and highlights the new row. Only Cancel throws the text away. The browser tests' user becomes a member (`scripts/developer_roster.toml`), with a way to test a user without one.

### 9. feat(client): show the entities that match a title being typed

Branch `feat/503-matches`. Closes #503.

The matching the owner agreed, which the popup of section 35 uses too.

## Sessions (#504, #505)

### 10. feat(storage): keep a campaign's sessions

Branch `feat/504-session-table`. Refs #504.

`session` and its versions; numbers and the 20 hours in the domain; the start that follows a session, in one database transaction.

### 11. feat(api): read the campaign's sessions

Branch `feat/504-read-sessions`. Refs #504.

With each session's number and date, and the moment from which a new entry asks; sessions in the history.

### 12. feat(api): start a session

Branch `feat/504-start-session`. Closes #504.

`POST /sessions/start` with `follows`, and the refusal `session-moved-on`.

### 13. feat(client): show the latest session and start the next

Branch `feat/505-session-sheet`. Closes #505.

## Journals and entries (#506, #507)

### 14. feat(storage): keep the entries of a journal

Branch `feat/506-entry-table`. Refs #506.

`entry` and its versions; adding text to a session's entry, once however often it arrives.

### 15. feat(api): read an entity with its journal

Branch `feat/506-read-journal`. Refs #506.

The entries in session order, each with who wrote it; each entity's latest session; entries in the history and in the order of section 1.

### 16. feat(api): add text to an entity's journal

Branch `feat/506-append`. Refs #506.

### 17. feat(api): start a session with the text that needs one

Branch `feat/506-start-with-text`. Refs #506.

One change for both.

### 18. feat(api): add an entity with its first entry

Branch `feat/506-first-entry`. Closes #506.

### 19. feat(client): show an entity's journal

Branch `feat/507-show-journal`. Refs #507.

Also each entity's latest session in its row.

### 20. feat(client): add to an entity's journal from its panel

Branch `feat/507-write-in-panel`. Refs #507.

With the question a while later, and its answer kept on the phone.

### 21. feat(client): write a first entry while adding an entity

Branch `feat/507-first-entry`. Closes #507.

Also the match that turns the sheet into writing on that entity.

## Text that is not saved yet (#508)

### 22. docs(reference): how a browser keeps text that is not saved

Branch `docs/508-kept-text`. Refs #508.

By the `researching-references` skill, from primary sources. The comment on #508 is working notes.

### 23. feat(client): keep text that is not saved

Branch `feat/508-keep-text`. Refs #508.

For the same user only; the warning when the browser refuses. Threat model.

### 24. feat(client): say that a save failed and offer to retry

Branch `feat/508-retry`. Refs #508.

The same request again, so that a retry never saves twice, also after a reload.

### 25. feat(client): go on where the user typed last

Branch `feat/508-go-on`. Closes #508.

Also the text that was changed after "Not saved" when the first attempt had arrived.

## Correcting and moving (#509 to #513)

### 26. feat(client): correct a title or a summary

Branch `feat/509-correct-entity`. Refs #509.

### 27. feat(client): show both versions when a correction meets another

Branch `feat/509-two-versions`. Closes #509.

### 28. feat(api): move an entity to another list

Branch `feat/512-move-entity`. Closes #512.

### 29. feat(client): move an entity to another list

Branch `feat/513-move-entity`. Closes #513.

### 30. feat(api): correct an entry

Branch `feat/510-correct-entry`. Closes #510.

`PATCH /entries/{entry_id}`; an emptied entry no longer exists, and its versions stay.

### 31. feat(client): correct an entry

Branch `feat/511-correct-entry`. Closes #511.

## Mentions (#516, #517)

### 32. feat(api): keep and read mentions in an entry's text

Branch `feat/516-mentions`. Refs #516.

The token `@[e:<id>]`, checked to name an entity of the campaign, and the present titles beside each text.

### 33. feat(api): create the entities a text mentions with its save

Branch `feat/516-new-entities`. Closes #516.

### 34. feat(client): open an entity from a mention

Branch `feat/517-mention-link`. Refs #517.

### 35. feat(client): offer the entities that match after an @

Branch `feat/517-popup`. Refs #517.

The popup, and what a field remembers of the mentions in it.

### 36. feat(client): create an entity from a mention

Branch `feat/517-create-from-mention`. Closes #517.

Whether the tint lines up in Safari on an iPhone is for the owner to try; showing `@[Old Mill]` instead is a change in one place.

### 37. refactor(client): remove the sample page

Branch `refactor/502-remove-sample`. Refs #502.

Every screen runs on the campaign, so the sample, its data and its page go. Most browser tests of Back, the history and the tablet layout run on the sample (`client/e2e/sample.spec.ts`), though the notebook's own page shares that code: move them to `client/e2e/page.spec.ts` first.
