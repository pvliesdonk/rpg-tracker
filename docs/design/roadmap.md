# Party notebook roadmap

This is agent-authored synthesis, not a record of decisions. Every item is tagged `stated` (the owner's words, with where they were said), `derived` (the agent's synthesis, open to revision at any refinement) or `evidenced` (read from the repository, with a locator). Read the `roadmapping` skill before charting, refining or revisiting.

## Where things live

- This index: `docs/design/roadmap.md`. It holds the argument: direction, order, and what is not known.
- Milestones: GitHub milestones in `pvliesdonk/rpg-tracker`. A milestone is an epic. Each has an acceptance outcome and a refinement issue (label `refinement`); research issues carry the label `research` and an appetite.
- GitHub holds all state. This file holds none.
- `AGENTS.md` points at this file and says what GitHub and this file each hold; none of the argument is there.
- Order between executable issues lives in GitHub's issue dependencies. At charting, [#13](https://github.com/pvliesdonk/rpg-tracker/issues/13) blocks the refinement issues of Capture at the table, Nothing is lost and Live between devices. Since Running at home was refined, its first deployment ([#246](https://github.com/pvliesdonk/rpg-tracker/issues/246)) blocks the refinement issues of Capture at the table and Live between devices.

## Direction and constraints

`stated` — A self-hosted, shared notebook for a tabletop roleplaying group, kept from the players' side of the table: at the table, adding an entry takes about as long as writing it on paper, and between sessions anyone can answer "what is still open?" and "who is this?" in a few taps (product spec, sections 1 to 3, which the owner called approved "in high level", 13 December 2026).

`stated` — The product spec's detail is provisional: "I'm not sure if it puts some weird constraint in that will bite us eventually. So take it with a grain of sand" (13 December 2026).

`derived` — So the spec's goals, non-goals and anti-goals enter this roadmap as the owner's, and everything below that level is re-examined when the milestone that needs it is refined. No milestone inherits a schema, an endpoint or a rule from the spec without that look.

`stated` — "Never quick or MVP, but properly architected and maintainable" (13 December 2026).

`stated` — The stack: a FastAPI server, a SvelteKit client, one image; best practices at the OpenSSF silver level, with gold-level ones included while cheap (13 December 2026).

`evidenced` — The foundation's shape, gates and practice checklist: `docs/superpowers/specs/2026-12-13-repo-foundation-design.md`, approved by the owner on 13 December 2026.

`stated` — "By the time it is ready, my rpg buddies may be co-maintainers" (13 December 2026).

`derived` — Constraints every product milestone carries, because each is cheap from the first screen and expensive to retrofit:

- the threat model grows with each milestone that adds a trust boundary or stores something new;
- text shown to users comes from a message catalogue;
- browser tests check accessibility;
- visual values come from design tokens, never from literals in components;
- domain rules stay out of framework code on both sides;
- once the group's real data exists, every change carries that data forward.

## Milestones

Each entry is an idea at direction resolution: an intent, the outcome that would make it real, and what is not yet known. The order of this list is not a schedule; the argument for order is in the next section.

### Foundation

[Milestone 1](https://github.com/pvliesdonk/rpg-tracker/milestone/1) · refinement issue [#1](https://github.com/pvliesdonk/rpg-tracker/issues/1)

`evidenced` — Intent and scope: the approved foundation design (locator above).

**Acceptance.** A change cannot reach `main` without passing every gate; each gate has been seen to fail when it should; and a person or an agent arriving with only the repository can find how to work here.

Unknowns:

- The points the design marks "check first": how a failed SonarQube gate fails a job, which tool checks licence headers across both languages, which tool generates tests from the API description, and how a repository declares the plugins it expects. `evidenced` — Three are resolved by reference pages: `docs/design/reference/sonarqube-cloud-ci-analysis.md`, `reuse.md` and `claude-code-project-plugins.md`. The tests generated from the API description moved to Capture at the table ([#22](https://github.com/pvliesdonk/rpg-tracker/issues/22), with fuzzing in [#223](https://github.com/pvliesdonk/rpg-tracker/issues/223)), where the first routes that take input arrive.
- Whether the gold coverage figures hold once real interface code exists. Resolved by: Capture at the table, the first milestone with real components. If they do not hold, that is a change of direction to record here, not a number to lower quietly. Still open: Foundation's slice held them, but it has one route and one page.

`evidenced` — Closed on 18 December 2026, with its acceptance met: the audit in [#36](https://github.com/pvliesdonk/rpg-tracker/issues/36) recorded each gate failing, a fresh clone passing `make check`, and a fresh session finding its way. One limit stays on record there: the code-scanning rule refusing a merge was seen only together with other failures.

### Running at home

[Milestone 2](https://github.com/pvliesdonk/rpg-tracker/milestone/2) · refinement issue [#2](https://github.com/pvliesdonk/rpg-tracker/issues/2)

`derived` — The app, still empty of features, reachable by the group through the owner's own proxy and login, on the owner's own hardware, updated as the project moves.

**Acceptance.** Each member of the group opens the app on their own phone through the owner's proxy and is recognised by name; a request that did not come through the proxy is refused; and the owner brings a newer build into use with one documented step.

Unknowns:

- How forward-auth login behaves in a web app installed on a phone's home screen. Resolved by: the first deployment, [#246](https://github.com/pvliesdonk/rpg-tracker/issues/246).
- Whether live updates pass cleanly through the proxy and its login layer. Resolved by: the first deployment, [#246](https://github.com/pvliesdonk/rpg-tracker/issues/246), as far as an app without live updates can show it; the answer feeds the refinement of Live between devices.

Settled at refinement, 18 December 2026:

- `stated` — "Recognised by name" means the name the owner's proxy passes for the logged-in person, and this milestone stores nothing. The owner's choice between two options the agent put to them in the refinement session; the wording is the agent's.
- `derived` — So identity stops at that name, and the roster begins with the milestone that first stores campaign data (Capture at the table, below).
- `stated` — CI builds, checks and publishes one image, and the owner's host pulls it. The owner's choice in the same session, and in the same way.
- `derived` — The option not chosen was building on the host from a checkout (`docs/design/reference/container-image-ci.md`).
- `stated` — "This works for me" (18 December 2026), to the agent's proposal for [#242](https://github.com/pvliesdonk/rpg-tracker/issues/242): an `edge` image on a merge to `main` that changes what goes into the image, an image check on a pull request only when the build recipe changes, the check run on the image that is published, and base images pulled with the hosted runners' shared Docker Hub login. The owner's reason for not building on every run: "Every CI run or commit I find a waste of resources."
- `stated` — Without a login, only a bare health answer responds ([#241](https://github.com/pvliesdonk/rpg-tracker/issues/241)). The owner's choice among three options the agent put to them; the wording is the agent's.
- `derived` — Versioned releases, signing and reproducible builds stay with First release; this milestone publishes an image the owner can pull, not a release.
- `derived` — The spec's `basic` login mode is asked for by nothing in the acceptance. It is an open question on [#244](https://github.com/pvliesdonk/rpg-tracker/issues/244), not a feature.

Settled at a second refinement, 18 December 2026, after the first deployment at `dnd.liesdonk.nl/tracker`:

- `stated` — The deployment example names Traefik with Authelia, at a domain's root and under a path prefix, with no automated proxy check ([#245](https://github.com/pvliesdonk/rpg-tracker/issues/245)). The owner's choice among three options the agent put to them.
- `stated` — A developer's local run without a proxy ([#244](https://github.com/pvliesdonk/rpg-tracker/issues/244)) stays separate from a default name for an internal network, which is later work ([#265](https://github.com/pvliesdonk/rpg-tracker/issues/265)). Same session.
- `stated` — The API's description and its interactive page stay served in a deployment, with the page's assets from the CDN ([#42](https://github.com/pvliesdonk/rpg-tracker/issues/42)): "Eventually people will want other ways of interacting with the API, and for that it is good practice to serve the openapi."
- `stated` — Reading the description without a login waits for the API to get a login of its own, separate from the web login, "token authenticated or something" ([#266](https://github.com/pvliesdonk/rpg-tracker/issues/266)).

New unknown:

- How the web client should authenticate its API calls. Today every call rides on the login service's session cookie through forward-auth, which bears on expiry, forged cross-site requests, long-lived connections and home-screen apps. Resolved by: research issue [#267](https://github.com/pvliesdonk/rpg-tracker/issues/267), appetite up to one day, which blocks the refinement of Capture at the table and Live between devices.

### Capture at the table

[Milestone 3](https://github.com/pvliesdonk/rpg-tracker/milestone/3) · refinement issue [#3](https://github.com/pvliesdonk/rpg-tracker/issues/3)

`stated` — "At the table, adding 'the hooded stranger at the mill' takes about as long as writing it on paper" (product spec, section 1). The spec calls quick add the most important flow.

**Acceptance.** At the table, on a phone, a player adds a new entry with a first note in about the time it takes to write it on paper; the note carries who wrote it and in which session; and text being typed is still there after a reload or a dropped connection.

Unknowns:

- Whether change history and the live-update stream are one mechanism or two. This decides how every write is recorded, so it must be known before this milestone is shaped. Resolved by: research issue [#13](https://github.com/pvliesdonk/rpg-tracker/issues/13), appetite up to two days, which blocks this milestone's refinement.
- Whether capture really is as fast as paper. Resolved by: the group using it at the table once this milestone, Running at home and Nothing is lost are real.
- How much of the `@` mention belongs here (typing a new name must not interrupt capture) and how much in Finding it again. Resolved by: refining this milestone.
- Whether the session-start question the spec describes is what the note-taker wants. Resolved by: first real use.
- How the name the proxy passes becomes a roster member with a display name. Running at home stores nothing, so the first note that "carries who wrote it" is where this lands. Resolved by: refining this milestone.

### Nothing is lost

[Milestone 4](https://github.com/pvliesdonk/rpg-tracker/milestone/4) · refinement issue [#4](https://github.com/pvliesdonk/rpg-tracker/issues/4)

`stated` — It fails if "a wrong edit by someone else destroys information with no way back" (product spec, anti-goals).

`derived` — This covers the operator as well as the users: a notebook that survives every wrong edit and then dies with a disk has still lost everything.

**Acceptance.** Any edit or delete, by anyone, can be seen and reversed by anyone; and the owner can restore the whole notebook from a backup taken while it was running.

Unknowns:

- The same research question as Capture at the table. Resolved by: [#13](https://github.com/pvliesdonk/rpg-tracker/issues/13), which blocks this milestone's refinement.
- Whether restoring a deleted parent with moved children, as the spec describes it, is understandable in use. Resolved by: refining this milestone.

### Live between devices

[Milestone 5](https://github.com/pvliesdonk/rpg-tracker/milestone/5) · refinement issue [#5](https://github.com/pvliesdonk/rpg-tracker/issues/5)

`stated` — Live updates between all devices; and it fails if the app "keeps looking connected after the login has expired" (product spec, goals and anti-goals).

**Acceptance.** With several devices open on one campaign, a change made on one appears on the others within a couple of seconds without moving what someone is reading or typing; and a device whose login has expired says so and stops, keeping any unsent text.

Unknowns:

- What the proxy does to a long-lived connection, and what an expired login looks like from the client. Resolved by: the first deployment in Running at home, [#246](https://github.com/pvliesdonk/rpg-tracker/issues/246), which blocks this milestone's refinement issue.
- How a device catches up after a gap. Resolved by: [#13](https://github.com/pvliesdonk/rpg-tracker/issues/13), which blocks this milestone's refinement, then by refining it.
- Live updates held in the server's memory mean one server process. Recorded as a decision in the foundation ([0003](../decisions/0003-single-server-process.md)); not knowing more changes nothing now.

### Finding it again

[Milestone 6](https://github.com/pvliesdonk/rpg-tracker/milestone/6) · refinement issue [#6](https://github.com/pvliesdonk/rpg-tracker/issues/6)

`stated` — "Between sessions anyone can answer 'what is still open?' and 'who is this?' in a few taps" (product spec, section 1).

**Acceptance.** Between sessions, anyone answers in a few taps: what is still open, who or what is this, what is it connected to, and what happened in session N.

Unknowns:

- Which of these the group reaches for first. Resolved by: first real use.
- Whether the ordering rules the spec gives for nested and finished entries match how the group reads a list. Resolved by: refining this milestone, with the prototype in hand.

### Pictures

[Milestone 7](https://github.com/pvliesdonk/rpg-tracker/milestone/7) · refinement issue [#7](https://github.com/pvliesdonk/rpg-tracker/issues/7)

`derived` — Handouts photographed at the table, handled as untrusted input.

**Acceptance.** A player photographs a handout at the table and it appears on its entry for everyone; and no picture stored or served carries location data or is the file as uploaded.

Unknowns:

- What phones actually send, and whether the server can read all of it. Resolved by: refining this milestone.

### Coin purse

[Milestone 8](https://github.com/pvliesdonk/rpg-tracker/milestone/8) · refinement issue [#8](https://github.com/pvliesdonk/rpg-tracker/issues/8)

`derived` — The party's shared coins, with their own small history.

**Acceptance.** The group sees what the party holds in coins and how it got there, and cannot spend coins it does not have.

Unknowns:

- Whether the purse is its own thing or a kind of entry. Resolved by: refining this milestone. The answer to [#13](https://github.com/pvliesdonk/rpg-tracker/issues/13) informs it but does not block it.

### Campaigns and their setup

[Milestone 9](https://github.com/pvliesdonk/rpg-tracker/milestone/9) · refinement issue [#9](https://github.com/pvliesdonk/rpg-tracker/issues/9)

`derived` — More than one campaign, each with lists and a roster the group shapes itself.

**Acceptance.** The group starts a second campaign, shapes its lists and roster, and archives a finished one, all from the app.

Unknowns:

- How much setup the first campaign needs before this milestone exists. Resolved by: refining Capture at the table, which must seed something.

### Taking it with you

[Milestone 10](https://github.com/pvliesdonk/rpg-tracker/milestone/10) · refinement issue [#10](https://github.com/pvliesdonk/rpg-tracker/issues/10)

`derived` — A campaign can leave the app.

**Acceptance.** A campaign leaves the app as files a person can read without the app, and as one complete file from which nothing is missing.

Unknowns:

- Whether coming back in (re-import) is wanted. The spec calls it optional. Nothing planned resolves this; not knowing changes nothing until someone asks for it.

### First release

[Milestone 11](https://github.com/pvliesdonk/rpg-tracker/milestone/11) · refinement issue [#11](https://github.com/pvliesdonk/rpg-tracker/issues/11)

`derived` — The point at which someone outside the group can rely on it.

**Acceptance.** Someone outside the group self-hosts a versioned, signed release by following the documentation, knows what security to expect from it, and can upgrade to the release after it.

Unknowns:

- Whether the image can be built reproducibly. Resolved by: refining this milestone. Cheap to find out; not knowing changes nothing before then.
- Who performs the security review the practice checklist asks for. Resolved by: refining this milestone.

`stated` — The OpenSSF badge: "We don't care about the badge, that does not mean we don't want it if possible. Just not at any price" (18 December 2026). `evidenced` — Two passing-level MUST criteria, unique version numbers and release notes, need a release (`docs/contribute/openssf-criteria-map.md`, Passing), so registering is [#222](https://github.com/pvliesdonk/rpg-tracker/issues/222), in this milestone.

### Shared maintenance

[Milestone 12](https://github.com/pvliesdonk/rpg-tracker/milestone/12) · refinement issue [#12](https://github.com/pvliesdonk/rpg-tracker/issues/12)

`stated` — "My rpg buddies may be co-maintainers" (13 December 2026).

**Acceptance.** A second person changes, reviews and releases the project without the owner, and the project carries on if either is unavailable.

Unknowns:

- Whether anyone in the group wants this. Resolved by: the owner asking. Nothing here is shapeable before that.

## The argument for order

`evidenced` — Foundation is done, and taught what it was ordered first for: the two languages share one set of gates, and `make contract` enforces the contract between server and client ([#36](https://github.com/pvliesdonk/rpg-tracker/issues/36)). Whether the coverage figures stay livable is left to Capture at the table, as above. Running at home is next.

`derived` — Foundation came first for what it teaches as much as for what depends on it. Its thin slice is the cheapest test of the assumptions every later milestone leans on: that two languages can share one set of gates, that the contract between server and client can be enforced, and that the coverage figures are livable. Finding any of those wrong after product code exists costs far more.

`derived` — Running at home comes before any product feature. Deploying an empty app is the cheapest moment to learn how the owner's proxy and login treat it, and two later milestones (Live between devices, and the login-expiry half of Capture at the table) rest on that answer, so the first deployment ([#246](https://github.com/pvliesdonk/rpg-tracker/issues/246)) blocks the refinement of both. It also means every later milestone is tried on real phones as it lands.

`derived` — The research issue on change history and live updates ([#13](https://github.com/pvliesdonk/rpg-tracker/issues/13)) comes before Capture at the table is shaped. It is the one unknown that changes what happens next: Capture at the table, Nothing is lost and Live between devices all record or replay changes, and the first of them to be built fixes how.

`derived` — Capture at the table comes next among the product milestones because the product's main risk is the one the spec names first: capture slower than paper sends the note-taker back to paper, and only use at a table can test that.

`derived` — Nothing is lost comes before the group relies on the app. Real notes entered at the table, with no way back from a wrong edit and no backup, would meet two anti-goals on the first night.

`derived` — So the first real session at the table needs four milestones: Foundation, Running at home, Capture at the table, Nothing is lost. That session is the roadmap's largest source of information, and what the group misses there should set the order of what follows.

`derived` — Live between devices leans next: one person usually leads note-taking, so a first session works without it, but the spec expects several devices at once.

`derived` — Finding it again, Pictures, Coin purse, Campaigns and their setup, and Taking it with you have no argued order among themselves yet. That is deliberate: the first real session decides it.

`derived` — First release follows whatever the group needs to rely on the app itself. Shared maintenance has no place in the order; it depends on people, not on work.

## Not on the roadmap

`stated` — Out of scope for the first version (product spec, non-goals and section 16): character sheets, dice and maps; content hidden from some users; roles and permissions; offline use; a recap writer; login built into the app; import from other tools; per-entry custom fields.

`stated` — A native app is not a goal; it is to stay possible if that is free (13 December 2026). `evidenced` — The foundation design, section 12, lists the three constraints that keep it possible.

## History

- 13 December 2026: charted. Compared with the first sketch of eight areas: Running at home moved ahead of Capture at the table; backup moved into Nothing is lost, which moved ahead of Live between devices; "Pictures, loot and purse" split into Pictures and Coin purse (loot is a list like any other); export split from First release; Campaigns and their setup and Shared maintenance added.
- 18 December 2026: Foundation closed, its acceptance met (#36). The open question on tests generated from the API description moved with #22 to Capture at the table. The owner's position on the OpenSSF badge was recorded under First release, where #222 moved because two passing criteria need a release.
- 18 December 2026: Running at home refined into features. The owner settled two of its unknowns: the name is the proxy's and nothing is stored, and CI publishes the image. The roster question moved to Capture at the table. The first deployment (#246) now blocks the refinement of Capture at the table and Live between devices, as the argument for order already said.
