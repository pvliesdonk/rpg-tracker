# Capturing at the table: the flow (#311)

Status: agent-authored, 20 December 2026, from the owner's answers in the conversation that researched it. The agent put 36 numbered questions to the owner in four rounds, each with a recommended answer. Where the owner changed the course, their words are quoted with the question's number. Everything else the owner agreed to as the agent proposed it; the last round ended with "Agreed with all". The wording is the agent's, and section 10 holds details the agent filled in without asking. Issue: [#311](https://github.com/pvliesdonk/rpg-tracker/issues/311), milestone Capture at the table.

This page is a proposal for the owner to decide. It says what a user sees and does, and which rules hold. It does not say how any of it is built: routes, tables and components are the design of each feature.

## 1. How to read this page

- **Words.** The [ontology](../../design/ontology.md)'s, with no other meaning. Four names are this page's own, for parts of the screen:
  - **the main screen**: the campaign's lists, one at a time on a phone;
  - **the sheet**: the form that ＋ opens, to add an entity;
  - **the panel**: one entity, opened over the main screen;
  - **the session sheet**: what the session label in the top bar opens.
- **The prototype.** `prototype/index.html` shows the sheet, where a new entity lands, the panel and the `@` popup, and those were settled against it. It has one fixed session and one fixed writer. So it shows nothing of how a session starts, how a user gets a member, an empty campaign, or text that is not yet saved; those were settled from the product spec and the [model page](2026-12-19-domain-model.md).
- **What was not looked up.** No reference page covers how a browser keeps text across a reload, or what the on-screen keyboard does to a popup. The questions stayed at what a user sees, and section 11 lists the pages owed.

## 2. The flow, on a phone

The flow covers two things. The acceptance of Capture at the table names the first; the second is there because a journal has at most one entry for a session, so the second thing said that evening about the hooded stranger continues tonight's entry (Q1).

1. A new entity, with or without a first entry.
2. Writing on an entity that exists: adding to its entry for the current session, or correcting an entry.

### The main screen

- **The top bar** shows the campaign's name and the session label ("Session 13"). There is no campaign switcher and no search.
- **One list fills the screen**, and a swipe sideways brings the next, as in the prototype. A row of chips names the lists and scrolls to one.
- **A row** shows the entity's title, its summary and its latest session.
- **Every list has one order**: most recently changed first. A new entity is at the top, and what was touched tonight stays within reach without search (Q8). This is a holding rule until Finding it again decides the order of each list.
- **＋** opens the sheet.

### A new entity: the sheet

1. **＋ opens the sheet**, with the name field focused.
2. **The sheet has** a name, the list (set to the list in view), an optional first entry in which `@` makes a mention (section 4), and a line naming the session the entry goes into (section 3).
3. **While the name is typed, the sheet shows the entities that match it**, by the matching of the `@` popup. A tap on one turns the sheet into writing on that entity: the text then adds to its entry for the current session. Another phone may have added the hooded stranger a minute ago (Q17).
4. **Two entities may share a title.** The ontology makes no title unique, and refusing one would interrupt capture.
5. **Add saves.** The sheet stays open, saying that it is saving, until the server confirms (section 5).
6. **The sheet then closes** and the new entity is at the top of its list, briefly highlighted. The panel does not open by itself, so ＋ is in reach for the next capture (Q16).
7. **An entity added with no text gets no entry.** The prototype stores a line "Added." in that case; the flow stores nothing the notebook generates.

### Writing on an entity: the panel

- **A tap on a row opens the panel**, full screen on a phone.
- **The panel shows** the list's name, the title, the summary, the journal's entries in session order, each with its session and who wrote it, and a field that adds to the entry for the current session (Q18).
- **Writing at the table always adds.** The field and the sheet send only the new text, and the server puts it after what the entry already holds. Two phones writing about the Old Mill in one evening therefore never overwrite each other, which matters because nothing here is live between devices yet (Q14).
- **Title and summary are edited in the panel.**

### Correcting an entry

- **Correcting is a separate action** on an entry, of any session. It opens the entry's whole text and saves the whole text (Q15).
- **A save is refused when the entry changed since it was opened.** The user then sees both texts, and what they typed is kept. Titles and summaries get the same refusal, which the spec asks for them.

This answers the one question the model page left to this design: what happens when two users change one entry, title or summary at the same moment. Adding never conflicts, and a correction never overwrites silently.

### A wrong list

An entity's list is changed from the panel (Q19). A wrong pick in the sheet or in the popup's "Create in…" is likely at the table, and this milestone builds neither deleting nor parents, so a move is one changed fact and the only way to put a wrong pick right.

### What the panel leaves to later milestones

The checkbox, the parent, pictures, "Mentioned in" and the history view.

## 3. Sessions

The owner replaced the spec's calendar-day rule with a time gap, and added a start by hand:

> "Let's assume a certain time gap between sessions. Say 20h after the start of a session we do not ask for a new one. We *should* be able to manually start a new session (suppose we do a marathon with multiple sessions on a day)" (Q5)

> "In those 20h we *assume* the user wants to continue in the same session, with 'new' an explicit override potentially via a different screen. After those 20h it makes sense to bother with a 'new session or append' type of message which would be in the way the whole live session otherwise." (Q10)

### When a session is asked for

- **Only an entry's text needs a session.** Nothing is asked on opening the notebook, or on adding an entity with no entry.
- **With no session at all, the first entry starts session 1.** The session line says so; nothing is asked.
- **The latest session is the last in the campaign's order of sessions**, which is the order of their dates. The 20 hours count from its start.
- **Less than 20 hours after the latest session started, an entry goes into that session**, and nothing is asked.
- **From 20 hours after it started, the first entry on a phone asks**: "Start session N+1, or add to session N?" The question is two buttons on the sheet's or the field's session line, not a dialog over it.
- **"Start" is settled for every phone.** No other phone is asked.
- **"Add to session N" holds on that phone** until a newer session is started, and at most the same 20 hours.

An evening that runs past midnight asks nothing, because no calendar day is involved.

### The start of a session, and the 20 hours

- **A session's start is the moment of the change that made it**, worked out from the history. Nothing new is recorded on a session (Q21).
- **That holds for a session started at the table, which is the only kind this flow makes.** A session added later for an evening that was missed was not started when it was made, and it can be the latest by its date. Adding one is left out (section 9), and its design says what its start is.
- **The 20 hours is a named constant in the domain rules, never a literal.** The owner: "I would (eventually) make the 20h configurable. Per campaign or per instance. The important part here is not to hardcode the value but at least use a constant" (Q21). So making it a campaign's or the notebook's setting later changes one place.

### Starting a session by hand

- **The session label in the top bar opens the session sheet**: the session's number and date, and one action, "Start session N+1", which asks once to confirm (Q22).
- **The confirmation is there because nothing removes a session started by mistake** (section 9).
- The spec's session view, with its picker and everything recorded that evening, waits for Finding it again.

### Two phones, one session

The owner named two guards (Q12):

> "Option 1: a session started within minutes of another session is the same session"

> "Option 2: if we start a new session the phone gives a predecessor (we start a new session after session N). That also solves the race"

The second is the rule, agreed in the next round:

- **Every start names the session it follows**, whether it comes from the question or from the session sheet.
- **The server makes a new session only if that session is still the latest.** Otherwise it answers with the one already made. Two phones starting at the same moment get one session.
- **A marathon's second session is simply the next start.** The guard needs no number of minutes and cannot swallow a deliberate start.
- **A phone that did not start it learns of the new session on its next load or save**, says so, and writes there from then on.

### "Today"

The owner: "I'm not sure we should use the term 'today' for anything than a useful local reference" (Q6). So:

- **No rule uses "today".** It is only a word a screen may put beside a date ("Session 13, today"), true when the session's date is the date on that phone.
- **A session's date is the date on the phone that starts it.** The phone at the table has the table's date.
- **The server has no time-zone setting.** A notebook that serves groups in different places needs none.
- A phone with a wrong clock gives a wrong date, which the group can correct once changing a date is built (section 9). A date earlier than the latest session's would put the new session before the one it follows; the feature's design settles that (section 10).

## 4. Mentions

The owner agreed to the largest of three sizes that were put to them (Q7): typing `@` picks an entity that exists or creates a new one, without leaving the text.

Here, in this milestone:

- **`@` in an entry's text opens the popup** of the campaign's entities, from every list, narrowing as the user types. The flow leaves the spec's matching and ranking as they are: case and accents are ignored; a title that starts with what was typed comes first, then a title with a word that starts with it, then one that contains it.
- **The popup's last choice is "Create '…' in"**, followed by the lists.
- **A mention is stored by identity**, shown with the entity's current title, and opens that entity on a tap.
- **An entity created from a mention is made with the save of the text it sits in**, as part of the same change. Nothing exists that was not saved: a cancelled sheet or a failed save leaves no entity behind, and nothing in this milestone could delete one. Until the save, the text shows the new name as a mention that is not made yet (Q29).
- **No line "Created from a mention" is stored.**

In Finding it again: "Mentioned in", mentions in a summary, and search.

The mention is not in the milestone's acceptance. Creating from the text is what keeps a new name from interrupting capture, and entries written without mentions would need editing later; refining the milestone ([#3](https://github.com/pvliesdonk/rpg-tracker/issues/3)) can make it the last feature.

## 5. Text that is not yet saved

- **Every text being typed is kept on the phone as it is typed**: a name, an entry, a correction, a title, a summary. It is removed only when the server has confirmed the save (Q26).
- **After a reload, a closed tab or logging in again, the notebook reopens where the text was typed**, with the text in its field.
- **While a save is in progress, the sheet or field stays open and says so.** An entity appears in its list only once it is really saved (Q27).
- **A save that fails leaves the sheet or field open with its text**, says "Not saved" and offers Retry. That holds for a lost connection, an error from the server and an ended login alike.
- **A retry never doubles.** After "Not saved", the first attempt may have reached the server; a retry must not make a second hooded stranger or add the same text twice (Q28). How the server recognises a repeat is the feature's design.

The design not chosen closes the sheet at once and shows the row as "saving". That is a queue of unsent writes on the phone, which is offline use by another name, and the spec rules offline use out.

## 6. What the one campaign starts with

### The campaign and its lists

- **The server makes the one campaign itself**, the first time it starts with an empty database. Its name comes from an operator setting, and its first session is number 1 (Q2).
- **It starts with five lists**, the prototype's: Quests, Places, People & things, Lore & rumours, and Loot. Quests and Loot are recorded as having a checkbox, though nothing shows one until done is built. The spec's sixth, Handouts, is for entities that are mostly pictures and waits for Pictures.
- **No code names a list.** The owner: "which specific lists should be possible to set per campaign and not hardcoded. We'll do that indeed in Campaigns. We can choose a (this) list now and assume that is the configuration" (Q3). The five are data the server writes once.
- Making a campaign, renaming it and another first number wait for Campaigns and their setup.

### The roster

The agent proposed that a member be made with a user's first write, under the name the login gives. The owner refused it:

> "No, I want members via a member/Admin feature that comes later. For now we could just put in a configuration file/table that must be edited by hand. That is doable for six people, and that admin feature is not going to take months but days/weeks at most to design and build" (Q13)

> "The roster starts empty, but it is not filled *at the table* but by member screen or something (or operator intervention right now)"

So the roster is filled beforehand, and the flow at the table has no member step.

- **The roster starts empty.**
- **A user with no member reads everything and writes nothing.** ＋ and every write field are replaced by one line, "You are not in this campaign's roster yet", with the user's own identifier. The server refuses such a write as well (Q25).

### Temporary: the roster from a file

This is not design. It stands in until the roster has a screen (section 8), and it goes when that screen arrives. The owner: "The obvious downside being that eventually this information should live in the database. It should be semantically clear this is a *temporary* situation, so that future agents do not try to preserve this as by design" (Q23).

- **The operator writes a small file**: each member's name and the user it is linked to.
- **The server reads it when it starts** and adds to, or renames in, the roster in its database. It never removes a member. The roster's home is the database from the first day; the file is only how it gets there.
- **The file names a user by the login service's subject**, never by username or email (Q24). Authelia's subject is a random identifier per user, made at their first login, and Authelia gives a username or an email no guarantee of staying the same, so neither may be what links a member to a user ([reference](../../design/reference/authelia.md), Claims and the subject). The operator learns a subject from Authelia's export (`authelia storage user identifiers export`), or from the user, who sees their own on the line above.
- **A changed roster needs a restart**, which logs everyone out until login sessions survive one ([#279](https://github.com/pvliesdonk/rpg-tracker/issues/279)).
- **So a member is prepared in three steps**, since a subject exists only once the user has logged in: the user logs in once, the operator adds them to the file, and the server is restarted. Only then can they write. This sentence is the agent's, from the reference page; the owner was not asked.

It is marked temporary in three places (Q30):

- its setting's name says it: `RPG_TRACKER_TEMPORARY_ROSTER_FILE`;
- its section in `docs/design/` is titled "Temporary: the roster from a file", and says what replaces it and that the roster's home is the database;
- an issue for removing the file and its reader exists from the day it is built, blocked by the feature that gives the roster a screen, and the code and the docs both link to it.

## 7. Where the flow departs from the spec

Each line is a proposal to change the product spec's sections 6 and 7, which this page leaves untouched. The model page's seventeen departures are not repeated. The owner agreed to the first twelve lines as a table (Q35); the last two follow from Q8, Q22 and Q34 and were not in it. The left column keeps the spec's own words, such as note and device; the ontology's table of words no longer used reads them.

| The spec says | The flow says |
|---|---|
| Ask on the first write of a later calendar day | Ask only when the latest session started 20 hours ago or more, and only when an entry's text is saved |
| Asked once on each device | "Start" is settled for every phone; "add" holds on that phone until a newer session, at most 20 hours |
| No way to start a session by hand | A start from the session label, at any time |
| Creating a session for a date is idempotent | A start names the session it follows; two phones naming the same one get one session |
| "Today" is the server's configured time zone | No rule uses "today"; a session's date is the starting phone's date; no time-zone setting |
| A mention creates the entity at once | It is made with the save of the text it sits in |
| `@` works in any note, summary or purse note | Here in an entry's text only |
| A note is a new piece of text each time | Writing adds to the session's entry; the server puts it after what is there |
| Last save wins, with a warning for title and summary | The same warning for a corrected entry: the save is refused, and both texts are shown |
| Quick add shows a name, a list and a note | It also shows the entities that match the name |
| An unmapped login writes under its own name (section 10) | A user with no member reads and cannot write |
| A failed save shows and can be retried | Also: an entity appears only once saved, and a retry never doubles |
| Lists with a checkbox are ordered by last activity, the others by title | One order for every list, most recently changed first, until Finding it again |
| The session label opens the session view | It opens the session sheet; the session view waits for Finding it again |

## 8. What the flow asks of the ontology, the model, the roadmap and the threat model

The pull request that adds this page makes these changes with it.

- **The notebook itself may make a change** (Q31). The campaign, its five lists and the roster from the file are written by the server, not by a user. Each is a change like any other, with no user: the campaign's making in the notebook's own history, its lists and its members in the campaign's. Everything in the database is then made by a change. The ontology's Change said "one thing a user did" and "the user who made it"; it now allows for none.
- **"Anyone can become one" is gone** (Q32). The ontology's Member now says: "Reading needs none. Who gives a user a member is open."
- **A write needs a member, so the roster now decides who writes.** This follows from Q13 and Q25, and the owner agreed to the behaviour, not to a rewording. The ontology, the model page and the roadmap said that membership gates nothing and that "every user reads and writes every campaign", which is the owner's answer to #310's fourth question. They now say that every user reads every campaign, and writes in those they have a member in. The owner confirmed these rewordings on 20 December 2026, while [#327](https://github.com/pvliesdonk/rpg-tracker/pull/327) was reviewed.
- **Being a member is a permission, the notebook's only one.** The agent asked whether it was, while [#327](https://github.com/pvliesdonk/rpg-tracker/pull/327) was reviewed, and the owner answered: "A permission. With a further authX model postponed. Maybe create an open issues for that (to work out ideas for a proper authX model) so we can track it". So the threat model and the roadmap's "Not on the roadmap" now say that a write needs a member and that roles stay out. Research issue [#328](https://github.com/pvliesdonk/rpg-tracker/issues/328) holds the fuller model of who may do what, and has no milestone. The product spec's non-goal, "Roles or permissions. Every authenticated user can do everything", is a fifteenth departure, from its section 3.
- **Whether this gets a decision record of its own is not answered.** The agent asked and the owner left the question unanswered, so none is added.
- **The roster's screen belongs to Campaigns and their setup**, whose acceptance already asks that the group "shapes its lists and roster" (Q33). The roadmap records that the owner expects it soon; Capture at the table's acceptance does not change.

Decision [0006](../../decisions/0006-one-change-log.md) called a change "one thing a user did". The owner approved its rewording on 20 December 2026, and the record now carries a line that says so.

## 9. Not in this flow, and left open

The owner agreed that these are left out (Q34). The place that answers each is the agent's proposal.

| Left out or open | Answered by |
|---|---|
| A new entry in an older session, where the journal has none for it. Correcting an entry of any session is in | refining Finding it again, whose session view is where a session is chosen |
| Changing a session's date, and adding a session that was missed, with what the start of such a session is for the 20 hours | the same |
| Removing a session started by mistake. The ontology has no state for it: only an entity is deleted, and only a campaign, list, member or mark is archived | refining Nothing is lost, which reverses any change |
| The spec's session view, search, "Mentioned in", and mentions in a summary | Finding it again |
| The order of each list, in place of the one holding rule | refining Finding it again |
| Whether the 20 hours, and the question after it, are what the group wants | first real use |
| The roster's screen, and removing the temporary file | Campaigns and their setup |

## 10. Details the agent filled in

The owner was not asked these. Each is the agent's reading, for the feature that meets it to confirm or change.

- **The top bar shows the campaign's name**, as the prototype does. The owner was asked about the session label and about search, not about the name.
- **Titles and summaries keep the spec's warning.** The owner was asked about a corrected entry (Q15) and agreed to the row in the table of departures (Q35); the title and the summary were no question of their own.
- **"Add to session N" holds for at most 20 hours from the answer.** The owner agreed to "at most 20 hours"; counting from the answer is the agent's reading.
- **The first start names no session.** With no session at all, two phones may both save a first entry. Each start then says that it follows none, and the server makes session 1 only if the campaign still has none.
- **A session started at the table comes last among the sessions of its date.** The model records a session's place among those of the same date, and a start follows the latest.
- **A starting phone whose date is earlier than the latest session's date** would put the new session before the one it follows, since sessions are in the order of their dates. The agent's lean: the new session takes the later of the two dates. The feature's design decides.
- **A save that is under way when another phone starts a session goes where the phone said.** The server does not move text to the newer session; the phone learns of it from the answer.
- **"Who wrote it" may be several members**, since several users may write one entry.
- **The developer's fixed name has no subject.** That login names a user by a name only (`rpg_tracker.api.login.FixedNameBackend`), so the file cannot link it as it links a user of the login service. How a developer's run and the browser tests get a member is the feature's design.
- **The threat model gains entries when these are built**, not with this page: the roster file, which decides who may write, and the text a phone keeps until it is saved. Its line on what a user may expect from other users is reworded now (section 8).

## 11. Reference pages owed

None of these existed when this page was written; the [index](../../design/reference/index.md) lists those that do now. Each is written, by the `researching-references` method, before the feature that depends on it.

- How a browser keeps text across a reload, a closed tab and a trip to the login service: which storage, and what private browsing or a full phone does to it.
- What the on-screen keyboard does to a popup that must stay in view on a phone.
- The three SQLite behaviours decision [0007](../../decisions/0007-sqlite.md) already lists.

## 12. Settled at refinement, 24 December 2026

The agent asked these while refining Capture at the table, and the owner agreed to each as proposed ("All agreed", twice, then "Agreed"; the round comments on [#3](https://github.com/pvliesdonk/whatshisname/issues/3)). Where they answer something above, they win.

- **Scope.** The milestone builds the whole flow, with mentions as its last feature. The campaign's own journal, which this page does not mention, waits for Finding it again, with the session view.
- **What others wrote** appears when the notebook opens, when the user returns to it, when they open an entity, and after each save, until Live between devices. It never replaces text being typed.
- **Closing the sheet.** Only Cancel throws the text away. After a tap beside the sheet or Esc, ＋ brings it back.
- **Unsaved text in several places** (section 5): the notebook reopens where the user typed last, and the rest waits in its own fields.
- **Unsaved text and logging out** (section 5): it stays on the phone and comes back only for the same user. The owner: "shared phones are rare where I live, and definitely not between to users of the app". So nothing is built beyond that rule.
- **What "kept" does not cover** (section 5): a crash of the whole browser or phone can lose the last seconds, in Chrome possibly up to a minute; Safari can delete the text after seven days of use without a visit, unless the notebook is installed; private browsing loses it on closing. The page warns only when the browser refuses to keep text. These limits come from documentation and browser source, not from a trial on a phone; the reference page (section 11) comes with [#508](https://github.com/pvliesdonk/whatshisname/issues/508).
- **Text changed after "Not saved"**, when the first attempt had arrived after all: the notebook says so and shows both, and the user chooses.
- **A starting phone whose date is before the latest session's** (section 10): the new session takes the latest session's date.
- **Clearing an entry** while correcting it is allowed, after one question.
- **A user with no member** (section 6) learns their own identifier from the API, which gives it to that user only.
- **A mention in the field** (section 4) is plain text while typing, and changing its letters makes it ordinary text again. A tint behind it shows where it ends, which a title with a space would otherwise hide (the owner's concern). If the tint does not line up in Safari on an iPhone, which was not tried, the field shows "@[Old Mill]" instead ([#517](https://github.com/pvliesdonk/whatshisname/issues/517)).
- **The popup** (section 4) goes on past spaces, so "@old mi" finds Old Mill and a new name may have several words. It closes on a choice, a new line, or a full stop, comma or other closing punctuation. If nothing was chosen, what was typed stays ordinary text.
- **A saved mention** is a link; links inside running text are the one exception to the 44 px touch target.
- **The screens** the look did not describe are drawn on the [canvas](https://claude.ai/artifact/6DyRJLtqfHg4S7BriUrD82), in its rows "Capture at the table".
