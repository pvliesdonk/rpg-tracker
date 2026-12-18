# Party notebook: design

Status: provisional input. The owner approved it at a high level (sections 1 to 3); its detail is re-examined as each roadmap milestone is refined (`docs/design/roadmap.md`). The stack in section 12 is superseded by `2026-12-13-repo-foundation-design.md`, which chose SvelteKit. What is built is described in `docs/design/`, which wins where the two differ; this spec is the plan for the rest.
Date: 12 December 2026
Owner: Peter van Liesdonk
Visual reference: `prototype/index.html` (clickable prototype with invented sample data; open it in a browser at phone and tablet widths)

Conventions in this document. Statements without a marker are decisions the owner made. Lines marked **[designer's call]** were proposed during design and accepted, or not contested, by the owner; the builder may raise objections to them but should not silently change them. Lines marked **[builder's call]** are left to the builder.

---

## 1. Intent

A self-hosted, shared notebook for a tabletop roleplaying group (D&D 5e), kept from the players' side of the table.

Today one player takes notes on paper. Two months later nobody can say which side quests are still open, who a half-remembered NPC was, or where a piece of loot went, especially when that note-taker is absent. The group is bad at keeping a complete set of notes. One place that everyone can browse and add to solves that.

What success looks like: at the table, adding "the hooded stranger at the mill" takes about as long as writing it on paper, and between sessions anyone can answer "what is still open?" and "who is this?" in a few taps.

Prior art: The Goblin's Notebook (the-goblin.net). Its multi-column notebook layout, typed objects, status tracking and journal were the starting point. It is DM-centred, cloud-hosted with Google sign-in only, and gives players read access only, which is why it does not fit.

## 2. Users and context of use

- About six people: five players and the DM. All are adults and all use it the same way.
- Used at the table on phones and tablets, several devices at once, during sessions of about five and a half hours. Also used between sessions from home.
- One person usually leads note-taking, but anyone can and must be able to write.
- The DM has no special role: he can read and correct like anyone else.
- Always online. A usable connection is assumed at the table.

## 3. Goals, non-goals, anti-goals

### Goals

1. Several parallel lists (quests, places, people and things, lore and rumours, loot, handouts), each holding entries with a short summary and dated notes.
2. Fast capture during play, on a phone.
3. Browsing later: what is open, who is this, what is connected to what, what happened in session N.
4. Live updates between all devices.
5. Self-hosted behind the owner's existing Traefik reverse proxy and forward-auth.
6. Restyleable: the look can be changed without touching the data model or domain logic (see section 9).

### Non-goals for v1

- Character sheets, statblocks, dice rolling, maps or a map editor.
- Content hidden from some users (DM secrets, per-player private notes). Everyone sees everything.
- Roles or permissions. Every authenticated user can do everything.
- Offline use or offline sync.
- A narrative session journal or recap writer. The notebook supports a recap; it does not replace one.
- OIDC login inside the app (see section 10 for why the auth layer must leave room for it).
- Import from other tools. JSON re-import is optional (section 13).

### Anti-goals (it fails if this happens, even if it technically works)

- Capture is slower than pen and paper, so the note-taker goes back to paper.
- A wrong edit by someone else destroys information with no way back.
- A dropped connection silently loses something that was being typed.
- The app keeps looking "connected" after the login has expired, and silently stops saving or syncing.

## 4. Concepts

- **Campaign.** One install holds several campaigns, with a switcher. A finished campaign can be archived (read-only), so the current one stays the focus.
- **List.** A named list within a campaign. Lists are defined per campaign, not hard-coded **[designer's call]**. Each list has a name, a colour (one of a fixed set of design-token keys, see section 9), an order, and a switch for whether entries have an open/done checkbox.
- **Entry.** An item in a list: a title, an optional one-line summary, optionally a parent entry, optionally done, and a timeline of dated notes.
- **Note.** A dated, attributed piece of text and/or pictures, attached to an entry or to a session. Text may contain mentions.
- **Mention.** A link from a note or summary to an entry, written by typing `@`.
- **Session.** One play session: a sequence number, a date, an optional title, its own optional notes, and a presence list.
- **Roster.** The people in a campaign's group.
- **Coin purse.** The party's shared coins, shown at the top of the Loot list.

### Seeded lists for a new campaign

| List | Checkbox | Notes |
|---|---|---|
| Quests | on ("done") | Open/done is enough; failed, abandoned etc. go in notes. |
| Places | off | Nesting is natural here (town › inn). |
| People & things | off | People, factions and the few notable items together. "Dead" or "destroyed" goes in notes. |
| Lore & rumours | off | "Turned out false" goes in notes. |
| Loot | on ("taken") | Common loot. Ticked means taken from the stash into someone's inventory. Shows the coin purse. |
| Handouts | off | Entries that are mostly pictures (a letter, a map) that don't belong to an existing entry. |

The owner can rename, reorder, recolour, add and archive lists per campaign.

## 5. Data model

Logical model. Names and exact types are **[builder's call]**; the relationships and rules are not.

- **Campaign**: id, name, archived flag, currency denominations (ordered list of short codes, default `pp, gp, sp, cp`; `ep` can be added), created/updated.
- **List**: id, campaign, name, colour key, position, has_checkbox, checkbox wording ("done", "taken"), shows_purse (at most one list per campaign), archived.
- **Entry**: id, list, title, summary (short text, may contain mentions), parent (nullable, must be in the same list, no cycles), done (only meaningful if the list has a checkbox), deleted_at (soft delete), created/updated.
- **Session**: id, campaign, number (1, 2, 3…, unique per campaign), date, title (optional), created.
- **Note**: id, target (exactly one of: entry, session, or purse change, see below), session (the stamp), author (roster member, see section 10), text (may be empty if it has pictures), is_system (generated by the app, such as "Done"), deleted_at, created/updated.
- **Picture**: id, note, position within the note, stored file references for display size and thumbnail, width, height, created.
- **Mention index**: derived from text, one row per (source note or entry summary, mentioned entry). Rebuilt whenever a note or summary is saved. Used for "Mentioned in" and for the session view.
- **Roster member**: id, campaign, display name, character name (optional), login username (optional, used to map the forward-auth username), active.
- **Presence**: (session, roster member).
- **Purse change**: id, campaign, session, author, amounts per denomination (signed integers), optional note text (may contain mentions), created. Purse totals are the sum of all changes.
- **Change log**: append-only. Who, when, object type and id, action (create, update, delete, restore), and the state before and after. This drives the history view and undo.

### Mention storage

Mentions are stored by entry id, not by name, so renaming an entry updates every place that mentions it. Text holds a token for each mention, for example `@[e:01HX…]` (exact format **[builder's call]**). The interface always renders the entry's current title. A mention of a soft-deleted entry stays visible but greyed, and still links to it so it can be restored.

## 6. Behaviour rules

### Sessions and stamping

- Every note carries the session it was written in. The stamp can be corrected afterwards (for notes written later about an earlier session).
- The app numbers sessions itself. When someone first writes on a calendar day that is later than the latest session's date, the app asks once on that device: "Start session N+1 today, or add to session N?" The second answer covers tidying notes the day after a session **[designer's call]**.
- Creating a session for a date must be idempotent on the server: two phones answering "start session 13" at the same moment must produce one session, not two.
- "Today" is the server's configured time zone (default Europe/Amsterdam), not UTC.

### Checkboxes

- Ticking or unticking an entry adds a system note to its timeline ("Done", "Reopened", "Taken from the stash"), stamped with the current session **[designer's call]**. This answers "when did we finish that?".
- In a list, open entries come first, most recently touched at the top. Done entries collapse under "N done" ("N taken" for Loot), struck through.

### Nesting

- Any entry may have a parent in the same list, to any depth. Lists show this as a collapsible indented tree.
- When a parent is deleted, its children move up to the deleted entry's own parent, and the change log records it **[designer's call]**.
- Moving an entry under one of its own descendants is refused.

### Ordering and nesting together **[designer's call]**

- **Lists with a checkbox** (Quests, Loot):
  - Top-level open entries are ordered by last activity, most recent first. An entry's last activity includes activity on any of its descendants, so a quest moves up when one of its sub-quests gets a note.
  - Children sit under their parent in the same order.
  - A done child under an open parent stays in the tree, in place, struck through. It does not move to "N done".
  - A done top-level entry moves, with its whole subtree, under "N done".
  - An open child of a done parent is shown at top level among the open entries, with an "in <parent>" hint, so an open quest is never hidden.
- **Lists without a checkbox** (Places, People & things, Lore & rumours, Handouts): alphabetical at every level, ignoring case, accents and a leading "The". This makes finding a name quick; recency is already visible in the session stamp on each row.
- **Live re-sorting** must not move rows under someone's finger. While a user is scrolling or touching a list, incoming changes update row contents in place, and re-ordering is applied once the list has been idle for a moment. How that is done is **[builder's call]**.

### Moving an entry to another list **[designer's call]**

A wrong pick in quick add or in the `@` popup's "Create in…" is likely at the table, so entries can move between lists of the same campaign:
- the entry moves with its whole subtree;
- its parent is cleared (parents must be in the same list);
- its id is kept, so its timeline and all mentions of it survive;
- done state is kept if the target list has a checkbox, and dropped otherwise (the change log keeps the old value);
- a system note "Moved from <list> to <list>" is added to its timeline.

### Mentions and the `@` popup

- Mentions are optional. Plain text always works.
- Typing `@` in any note, summary or purse note opens a popup of existing entries from all lists in the campaign, narrowing as you type. Matching ignores case and accents. Ranking: title starts with the query, then a word in the title starts with it, then contains it. Ties go to the most recently touched entry. The entry being edited is excluded.
- The last option in the popup is "Create '<typed text>' in" followed by the list names. Choosing one creates the entry immediately (with a system note "Created from a mention") and inserts the mention, so a new name never interrupts typing.
- Enter picks the top suggestion. Escape closes the popup.
- On a phone, the popup must stay on screen above the on-screen keyboard.

### Editing, deleting, history and undo

- Anyone can edit or delete anything.
- Deletion is soft: deleted entries and notes are recoverable.
- Every entry has a history view listing its changes (who, when, what) with a way to restore an earlier state or a deleted note.
- **Recently deleted [designer's call]:** a view reachable from the campaign menu lists deleted entries and notes, newest first, with who deleted them and a Restore button. A deleted entry is otherwise only reachable through a greyed mention, so without this view the anti-goal on lost information would fail.
- **Immediate undo [designer's call]:** deleting something, ticking or unticking a checkbox, and moving an entry show a short "Deleted. Undo" (or "Done. Undo", "Moved. Undo") prompt for a few seconds. Undo here reverts exactly that action.
- **Restoring a deleted parent [designer's call]:** children that moved up when it was deleted go back under it, but only if they are still where the deletion put them. A child that has since been moved elsewhere stays where it is.
- Concurrency: last save wins, per field **[designer's call]**. With one main writer, real conflicts are rare; accidental overwrites are the real risk, and history covers those. The one required safeguard: if an entry's summary or title changed on the server while someone was editing it, saving tells them it was changed by someone else and shows both versions, rather than overwriting silently.

### Presence

- The session view starts with the roster as check marks. Anyone can tick or untick them.
- Anyone who creates or changes something during a session is ticked automatically for that session; the tick can be removed by hand **[designer's call]**.

### Coin purse

- Totals per denomination, shown at the top of the list flagged `shows_purse`.
- "Change coins" takes signed amounts for any denominations at once (so converting 1 gp into 10 sp is one change), plus an optional note with mentions.
- A change that would make any total negative is refused, with a message saying which denomination **[designer's call]**.
- The purse's own small log shows recent changes; the full set is in the change log.

### Search

- Always visible. Searches titles, summaries and note text in the current campaign, ignoring case and accents.
- In the column view it filters each list in place, keeping the parents of matching nested entries visible.

## 7. Screens and interaction

The prototype shows the intended layout and behaviour. Where this section and the prototype differ, this section wins. The prototype's sample content is invented.

### Main view: the notebook

- A top bar with the campaign name (tap to switch campaigns), search, and the current session ("Session 13, today"; tap opens the session view).
- A row of list chips in each list's colour, highlighting the lists in view. Tapping a chip scrolls to that list.
- The lists side by side as columns, each with a header in the list's colour, scrolling vertically on its own:
  - phone: 1 column, swiped sideways with snapping;
  - narrow tablet or portrait (from about 700 px): 2 columns;
  - landscape tablet (from about 1000 px): 3 columns;
  - large (from about 1300 px): 4 columns; very large: all.

  Exact breakpoints are **[builder's call]**.
- A list row shows the title (up to two lines, never truncated to one line), the summary on one line, and the session it was last touched ("S12"). Lists with a checkbox show it as a 44 px tap target at the start of the row.
- A floating ＋ button for quick add.

### Quick add (the most important flow)

- ＋ opens a sheet with a name field (focused), a choice of list (defaulting to the list in view), and an optional first note with `@` mentions. Stamped with the current session.
- Adding scrolls to the new entry and briefly highlights it.
- Target: from ＋ to saved in two taps plus typing.

### Entry panel

- Opens over the columns: full screen on a phone, a panel from the right (about 560 px) on larger screens. Closes with ×, Escape or tapping outside.
- Contents, top to bottom:
  - list name in the list's colour;
  - title;
  - "in <parent>" if nested;
  - summary;
  - the checkbox if the list has one;
  - a strip of picture thumbnails if any of its notes have pictures;
  - the timeline: notes in session order, each with its session (tappable, opens that session) and author, system notes styled quieter;
  - the add-note field with `@` mentions and "add picture";
  - "Mentioned in";
  - and a way to open the history.
- Title, summary, parent and list are editable from the panel. Changing the list follows the rules in "Moving an entry to another list".

### Session view

- Session picker (S1…SN, newest first), the session's date and optional title.
- Presence: the roster as check marks.
- The session's own notes at the top, with an add field.
- Below that, everything recorded in that session, grouped by entry: notes written, entries created, entries ticked or reopened, purse changes.
- A line stating that this supports a recap and is not the whole story.

### Pictures

- "Add picture" on any note field offers the camera or the photo library (standard file input with `accept="image/*"`; mobile browsers offer both).
- A note can hold one or more pictures, with or without text.
- Tapping a thumbnail opens it full screen with pinch-zoom and swipe between the entry's pictures.

### Settings (per campaign)

Lists (name, colour, order, checkbox and its wording, purse, archive), roster, currency denominations, campaign name, archive campaign, export. Settings need not be optimised for phones, but must work on one.

### Login expiry

If a request or the live-update connection gets a login redirect or a non-API response instead of data, the app stops, keeps any unsent text, and shows "Your login has expired. Tap to reload." It must never keep looking connected while it is not.

### Unsent text

Any text being typed in a note, summary or quick-add field is kept on the device (browser storage) until the server has confirmed the save, and offered again after a reload or reconnect. A save that fails shows clearly and can be retried.

## 8. Live updates

- All open devices for a campaign see changes within a second or two, without reloading.
- Transport: Server-Sent Events **[designer's call]**: one direction (server to device), plain HTTP, simple through Traefik.
- Event payloads and the client's reconnect strategy (replay from an event id, or refetch the affected lists) are **[builder's call]**. After a reconnect, the device must end up consistent with the server.
- Updates to a list must not yank the list a user is scrolling or a field they are typing in.

## 9. Visual design and restyle-ability

### The restyle requirement

The owner wants to restyle the interface without worrying about the data model or the domain logic. Concretely:

- All visual values (colours, type, sizes, spacing, radii, shadows, the per-list colour palette, light and dark variants) live in one design-token file, as CSS custom properties.
- Components refer only to tokens, never to literal colours or font names.
- List colours are stored in the data as token keys (for example `list-1` to `list-8`), never as hex values, so a new theme recolours everything.
- Domain logic (session rules, mention parsing, ranking, purse arithmetic) lives in the server and in a small client-side module with no styling, never inside presentational components.

### The current direction

As in the prototype **[designer's call]**:

- **Ground:** graph paper, like a dungeon-mapping pad. A white ground with a faint blue grid; in dark mode, a deep slate ground with a faint grid.
- **Ink:** graphite text.
- **One coloured pencil per list.** The colour carries meaning: column header, chip, `@` links and the entry panel's header all show which list an entry belongs to. Colour is never the only signal; the list name is always shown with it.
- **Type:** Sofia Sans Semi Condensed for text; Sofia Sans Extra Condensed (bold) for list headers and entry titles. The narrow face lets long quest names fit in narrow columns. Fonts are self-hosted in the image, not loaded from Google at runtime **[designer's call]**.
- **Theme:** light and dark follow the device setting.
- **Quality floor:** 44 px touch targets, 16 px inputs (no iOS zoom on focus), visible keyboard focus, reduced motion respected, contrast meeting WCAG AA in both themes.

## 10. Access and identity

- The app sits behind Traefik forward-auth. The proxy blocks everyone not logged in and passes the username in a header. The app trusts that header.
- Configurable: header name (default `Remote-User`) and the trusted proxy address range(s). The header is honoured only from those addresses.
- A request without the header is refused (401). There is no anonymous access.
- The app's port is not published. It listens only on the internal Docker network that Traefik uses. The deployment example must show this.
- Auth sits behind one small interface with these modes: `header` (default), `basic` (HTTP basic auth against a configured user list, as a fallback for running without a forward-auth proxy), and `dev` (fixed user, refuses to start unless explicitly enabled). OIDC is not in v1, but the interface must let it be added later. A likely reason to add it: mobile home-screen web apps handle forward-auth login redirects badly.
- Users are not differentiated beyond attribution. The username maps to a roster member (by the roster's login username field). An unmapped username is shown as itself, and the settings screen offers to map it.

## 11. Pictures: handling and security

- Accept common image uploads only (JPEG, PNG, WebP; HEIC if the server can decode it; whether to support HEIC is **[builder's call]**, after checking what mobile browsers actually send).
- Size cap on upload (about 25 MB; exact figure **[builder's call]**).
- The server decodes and re-encodes every upload, producing a display version (long edge about 2048 px) and a thumbnail. It never stores or serves the original file. Re-encoding strips all metadata, including location data from phone photos.
- Pictures are served only through the authenticated app, with an explicit image content type and `X-Content-Type-Options: nosniff`.
- Stored in a folder next to the database, both inside one data volume.

## 12. Architecture (approach A)

- **Server:** Python, FastAPI, SQLite (WAL mode). Pillow for pictures. Server-Sent Events for live updates. Schema migrations from day one. ORM or query layer is **[builder's call]**.
- **API:** JSON over HTTP under `/api`, documented through FastAPI's generated OpenAPI description. That description is the contract between server and interface.
- **Client:** Svelte with Vite, built to static files. A typed API client generated from the OpenAPI description is recommended (**[builder's call]**). A small framework-free domain module on the client (mention parsing, `@` ranking) is shared by the components.
- **Packaging:** one Docker image serving the API and the static client. One data volume (database plus pictures). Configuration through environment variables. A `docker-compose` example with Traefik labels, the port not published, and forward-auth middleware.
- **Tests:**
  - unit tests for the domain rules in section 6 (session creation and idempotency, mention tokens and the index, nesting moves and cycle refusal, list ordering with nested and done entries, moving between lists, purse arithmetic and the negative check, presence auto-ticking, history, restore and the parent-restore rule);
  - API tests for auth modes and the header trust rule;
  - one end-to-end test of quick add and of an `@` mention at phone size.

## 13. Export and backup

- **Backup:** the data volume (database plus pictures). Document how to take a consistent copy of SQLite while running (for example SQLite's online backup, or a backup command in the app).
- **Export per campaign, as a downloadable zip:**
  - Markdown, one file per entry, grouped in folders per list. Front matter carries the list, done state, parent and summary; the timeline is a dated list with session numbers and authors; mentions become `[[Entry title]]` links; pictures go in an `images/` folder and are linked.
  - One file per session, with presence, its notes and links to what happened.
  - A full JSON export of the campaign, for re-import. Re-import itself is optional for v1.

## 14. Approaches considered

- **A. Python API (FastAPI, SQLite, Server-Sent Events) with a Svelte client. Chosen.** It gives a documented API contract for free, keeps the domain rules in plain testable code, and matches the owner's existing Python and Docker tooling, which matters if he maintains or extends it himself.
- **B. PocketBase as the backend, with a custom client.** Least code: live updates, file uploads and an admin screen are built in. Rejected because its login uses its own accounts and tokens, so trusting the forward-auth username needs custom middleware (its trusted-proxy setting covers client IP addresses only). The domain rules would also end up as hooks around its generic record API, and the project would be tied to PocketBase's upgrade path.
- **C. Full-stack TypeScript (SvelteKit) with SQLite.** One language, shared types, fewer moving parts. Equally restyleable. Not chosen because there is no generated API contract between data and interface, and the owner maintains Python more than Node.

## 15. Left to the builder

Marked **[builder's call]** above, plus:
- exact API shape and endpoint names;
- database schema details and indexes;
- full-text search mechanism (SQLite FTS5 with diacritics removal is the obvious fit);
- client state management and routing;
- how the history view presents changes;
- empty states and error wording, following the tone of the prototype: plain, short, and saying what to do next.

## 16. Possible later additions (not v1)

OIDC login; a home-screen web app manifest (check forward-auth behaviour first); offline use; JSON re-import; content hidden from some users; per-entry custom fields.
