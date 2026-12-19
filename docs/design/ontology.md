# Ontology

The words of the notebook's domain: what each concept is, what it belongs to and holds, and what makes two of them the same one. Use each word with the meaning given here, and no other word for its concept, in domain code, API shapes, interface text and documents (`AGENTS.md`, Design).

This page governs words from the day the owner decides a term, so it runs ahead of the rest of `docs/design/`: none of these concepts is built yet, and [`architecture.md`](architecture.md) says what is. The owner decided the terms on 19 December 2026, in the session that researched the domain model ([#310](https://github.com/pvliesdonk/rpg-tracker/issues/310)); the wording of each definition, and each list of words to avoid, is the agent's, written from the owner's answers there. What the data model records for each concept is that research's to say, not this page's.

## Reading this page

- **Belongs to** and **holds** give a concept's place: what it is part of and what is part of it.
- **The same one** says what may change while the concept stays itself.
- **Avoid** lists words not to use for the concept.
- A container is a concept even when nothing is recorded on it: a journal is where an entity's entries are, and a roster is where a campaign's members are.

## The install and its people

**Install**: one running copy of the notebook.

- Holds: campaigns and persons.
- A rename to "notebook" is proposed (Proposed, not confirmed, below).

**Person**: someone who has logged in.

- Belongs to: the install, not a campaign.
- The same one: the same issuer and subject at the login service, whatever name it gives.
- Avoid: username, account.
- A rename to "user" is proposed (Proposed, not confirmed, below).

## A campaign

**Campaign**: one game the group plays over many play sessions.

- Belongs to: the install.
- Holds: lists, play sessions, a roster and marks. Each belongs to exactly one campaign, and nothing in one campaign points into another.
- The same one: it stays itself through a rename.

**List**: a named group of entities, as the group sorts them (Quests, Places). A campaign's lists are the group's own; the code knows no particular list.

- Belongs to: one campaign.
- Holds: entities.
- The same one: it stays itself through a rename.
- Avoid: category, type, kind.

**Play session**: one evening of play.

- Belongs to: one campaign.
- A rename to "session" is proposed (Proposed, not confirmed, below). Until it is decided, "session" alone is not used for this.

## Entities and what is written about them

**Entity**: something in the campaign the group keeps track of: a person in the story, a place, a quest, an object, a rumour. Every entity is the same kind of thing, whatever list it is in.

- Belongs to: exactly one list.
- Holds: exactly one journal.
- May have one parent entity in the same list, to any depth and never in a cycle.
- The same one: it stays itself through a rename and through a move to another list.
- Avoid: entry (its name until 19 December 2026), item, thing, object, subject, page.

**Journal**: what the group has written about one entity over the campaign, play session by play session.

- Belongs to: one entity, which has exactly one.
- Holds: zero or more entries.
- The same one: the same entity.
- Avoid: notes, log, history, timeline (a view, below).

**Entry**: what a journal says for one play session: freeform text on what happened to the entity, or was learned about it, in that play session.

- Belongs to: one journal and one play session. A journal has at most one entry for a play session.
- An entry may be corrected later, for a spelling mistake or a mistake of fact. A later development in the story goes in a later play session's entry.
- The same one: the same journal and the same play session.
- Avoid: note (its name until 19 December 2026), post, comment.

**Mention**: a place in a text that points at an entity. It points at the entity itself and not at its title, so it follows a rename.

- Sits in: an entry, or an entity's summary.
- Points at: an entity, and nothing else.
- Avoid: link, reference, tag.

## The group

**Roster**: the people of one campaign's group.

- Belongs to: one campaign, which has exactly one.
- Holds: members.

**Member**: one human in a campaign's group. A member need not ever log in. Being a member gives no rights: everyone who can log in reads and writes every campaign.

- Belongs to: one roster.
- May be linked to one person; a person has at most one member in a campaign.
- The same one: it stays itself through a rename.
- Avoid: player (a member may run the game), roster member.

**Character**: an entity that a member plays.

- Joins: one member and one entity. A member plays zero or more entities, and an entity is played by at most one member at a time.
- Ending it leaves the entity as it is.
- The same one: the same member and the same entity.

**Mark**: a yes-or-no thing a campaign keeps about its members, such as "Hosted" or "DM". A member holds a mark or does not; there is no third state.

- Belongs to: one campaign. A campaign's marks are the group's own; the code knows none but Present.
- Has a scope: a member holds it for one play session, or for the campaign. A mark held for the campaign can be given and taken at any time.
- Marks are independent of each other.
- The same one: it stays itself through a rename.
- Avoid: role, flag, badge.

**Present**: the mark every campaign has: the member was at that play session.

- Avoid: attendance.

**DM** (or GM) is not a concept. A campaign that wants one defines a mark for it, with the scope that suits the group; no rule asks for a DM.

## What changed

These two are the words of decision [0006](../decisions/0006-one-change-log.md).

**Change set**: one thing a person did, which may touch several things, recorded as one.

- Belongs to: the change log.
- The same one: its place in the order.

**Change log**: every change set, in the order the writes were committed.

- Renames to "change" and "history" are proposed (Proposed, not confirmed, below).

## States

**Deleted**: said of an entity that is hidden and can be brought back. Nothing a person does in the notebook removes information for good.

**Archived**: said of a campaign, list, member or mark that is kept and no longer in use. None of these is ever deleted.

## Views

**Timeline**: what the screen shows for one entity: its journal's entries in play-session order, with lines worked out from the change log ("Done", "Moved") between them. A timeline is a view and holds nothing; the app never stores a line it generates as an entry.

## Words no longer used

Pages written before 19 December 2026 use older words: the product spec, the roadmap, issue [#311](https://github.com/pvliesdonk/rpg-tracker/issues/311) and the acceptance of the milestone Capture at the table. Read them with this table until they are reworded.

| Older word | Now |
|---|---|
| entry | entity |
| note | entry, the nearest concept: the spec allows any number of notes for a play session, and a journal has at most one entry for it |
| system note | a line of the timeline, worked out from the change log |
| an entry's timeline of notes | the entity's journal; "timeline" is now the view |
| session | play session |
| roster member | member |
| login username | person, identified by issuer and subject |
| a roster member's character name | character |
| presence | the mark Present |

## Proposed, not confirmed

The agent proposed these renames on 19 December 2026 and the owner has not answered. Until then the word on the left is the term.

| Term now | Proposed | The reason given |
|---|---|---|
| person | user | A member who never logs in is a person too, and so is a person in the story |
| play session | session | The other session, a login's, is not a concept of the domain |
| install | notebook | "Install" names how the thing is run, not what it is |
| change set | change | It is one thing a person did |
| change log | history | Someone in the group could call either the journal or a change log "the log" |

## Open

Research issue #310 has not settled these, so no term here answers them:

- where the text a play session has of its own, about no entity, lives;
- what makes a play session the same one, and who sets its number and date;
- how several people write one entry, and what "who wrote it" means for an entry;
- whether the notebook enforces that an entry is only corrected;
- what deleting an entry means;
- what an entity's summary is for;
- whether "done" names a play session;
- whether Present is only ever set by hand;
- the words for the coin purse, pictures, export and search;
- what a change set holds.

## Choosing or changing a term

The owner decides each term. Propose one with its definition and its place among the others, and judge it inside the domain only:

1. One word, one concept: would someone in the group use the word for two things in this ontology?
2. The word says what the thing is, without its definition having to rule out the obvious reading.
3. The part-whole sentences read naturally: "a journal has entries", "the journal of an entity".

What a word means outside the ontology (in a database, in a framework, in an older page) is no reason for or against it. When a term changes, add the old word to Words no longer used, and reword the pages that use it in the pull request that changes it or list them there as still to do.
