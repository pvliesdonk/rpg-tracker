# Sample data for the screens (#332)

Status: agent-authored, 20 December 2026; a short design for a small change. Issue: [#332](https://github.com/pvliesdonk/rpg-tracker/issues/332), milestone A look of its own.

## Intent

The capture screens (#337 to #341) are designed and checked before the API serves campaigns, lists, entities or entries. They need realistic content to be designed on, and the content must survive the awkward cases a real campaign produces. The owner: "Also a sample data, otherwise we are actually missing the design for a lot of the components".

- **Goal:** one sample campaign, in the shape the screens take as input, that every screen feature and its browser checks can use.
- **Non-goal:** any screen. #337 is the first to show the sample.
- **Anti-goal:** rules in the client. The sample holds what the server will one day work out (session numbers, who wrote an entry); the client works out nothing from it.

## Approaches

- **As the screens show it** (chosen; the owner: "Your pick is fine"). Every row carries its latest session's number; every entry carries its session and who wrote it. This is the shape the API would answer, so the screens stay display only, and the rules that a native app or an MCP interface would also need stay behind the server's API (design page, section 10).
- **As the model records it.** Normalised facts, from which the client works out numbers and authors. Faithful to the model page, but it puts those rules in the client's TypeScript.

## The design

- **What the sample holds:**
  - one campaign, named, with its sessions: number, date, an optional title;
  - its five lists, in the flow's order (Quests, Places, People & things, Lore & rumours, Loot), and whether each has a checkbox;
  - each list's entities as rows: title, summary, and the number of the latest session with an entry;
  - each entity's panel: its list, title, summary, and its journal's entries in session order, each with its session and the names of the members who wrote it;
  - entry text as a sequence of plain text and mentions, each mention naming an entity by identity and carrying its title.
- **The awkward cases**, each present at least once: a title long enough to wrap, a summary longer than one line, a long entry of several paragraphs, a list with no entities, an entity with no entry, an entry written by two members, a mention of an entity in another list, a session with a title and one without, and two entities sharing a title (capture flow, section 2: "Two entities may share a title"), added after the final review.
- **Content:** English, an original fantasy campaign of the project's own, about three sessions and a dozen entities across the lists. No names, places or characters from published games.
- **Where it lives:** the sample as a JSON file, since it is data and no code may name a list (capture flow, section 6); beside it, the types of the shapes the screens take, which outlive the sample. The JSON file gets its licence entry in `REUSE.toml`.
- **Checked by a test** that the sample keeps its own promises: five lists; every mention names an entity that exists; each entity's entries in session order, at most one per session; a row's latest session matches its panel's last entry; every awkward case present.

## Agent's calls, open to the owner

- Mentions as a sequence of text and mention parts rather than a markup inside the text: how the API will carry mentions is not decided (capture flow, section 4), and a sequence invents no syntax.
- The types of the screens' input live outside the domain module, since they describe what is shown, not a rule.

## Left to the builder

File names and the exact type names; the campaign's story.
