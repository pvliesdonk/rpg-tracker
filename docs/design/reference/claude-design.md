---
type: Reference
title: "Claude Design after the standalone site closed: where a design is made, how a design system gets in, and what Claude Code can do"
description: Where Claude Design lives since claude.ai/design closed on 14 December 2026, the three places a design is started from, how a design system reaches it from a chat or from Claude Code's /design-sync, what a design is exported as or handed off to, and which kinds of Claude Code session can publish one.
subject_version: "Claude Design as documented on 20 December 2026 (design systems in beta); Claude Code 2.1.353"
valid_for: "Claude Design while design systems are in beta and /design-sync is documented for React only; Claude Code 2.1.x"
generated:
  by: process:researching-references
  at: 2026-12-20T09:50:00+00:00
stale_after: 2027-03-20T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-20T10:00:00+00:00
status: stable
sources:
  - id: changelog
    title: "Claude changelog, 'Claude Design is now built into Claude', dated Dec 14, 2026"
    resource: https://claude.com/changelog/claude-design-built-into-claude
    accessed: 2026-12-20
  - id: help-start
    title: "Claude Help Center, 'Get started with Claude Design' (shows 'Updated this week', no date)"
    resource: https://support.claude.com/en/articles/14604416-get-started-with-claude-design
    accessed: 2026-12-20
  - id: help-system
    title: "Claude Help Center, 'Set up your design system in Claude Design' (shows 'Updated this week', no date)"
    resource: https://support.claude.com/en/articles/14604397-set-up-your-design-system-in-claude-design
    accessed: 2026-12-20
  - id: product
    title: "Claude Design product page"
    resource: https://claude.com/product/design
    accessed: 2026-12-20
  - id: code-artifacts
    title: "Claude Code Docs, 'Share session output as artifacts'"
    resource: https://code.claude.com/docs/en/artifacts
    accessed: 2026-12-20
  - id: code-index
    title: "Claude Code Docs, index of pages (llms.txt)"
    resource: https://code.claude.com/docs/llms.txt
    accessed: 2026-12-20
---

# Claude Design after the standalone site closed

The owner wants the notebook's look designed with Claude Design
([#309](https://github.com/pvliesdonk/rpg-tracker/issues/309)). Its
standalone site closed six days before this page was written, so this page
records where it lives now and what each route into it needs. It covers the
routes a one-person project with a Svelte client can use; it leaves out the
administration of Team and Enterprise plans and moving old projects over.
The subject changed homes this month and its help pages carry no date, so
this page is due for review after three months, not six.

## Scope

- Covers: where a design is started, what can be given to it, how a design
  system is made, what comes out, and what a Claude Code session can and
  cannot publish.
- Does not cover: organisation settings, sharing rules, moving projects from
  the closed site, slide decks, or the keyboard and screen-reader use of the
  canvas.
- Depended on by: the design page that answers #309 under
  `docs/superpowers/specs/`. No code depends on it.

## Claims

### Where it lives

- The separate site closed on 14 December 2026: "we closed the separate site
  at claude.ai/design on December 14, 2026", and "going there now opens
  Claude". [source: changelog]
- A design is started in one of three places: "you can start a design in any
  chat, in Claude Code, or from the Artifacts page, and new designs open on a
  full canvas". [source: changelog]
- Claude Design is "one of the templates you can start an artifact from", so
  a design is an artifact and is kept with the others on the Artifacts tab.
  [source: help-start]
- It is "available on Free, Pro, Max, Ultra, Team, and Enterprise plans, and
  it's on by default". [source: help-start]
- It has no allowance of its own any more: "Claude Design counts toward the
  same usage limits as the rest of Claude", a pool that includes Claude Code,
  and when the limit is reached "Claude Design is unavailable until your
  limits reset". [source: help-start]
- Chats and comments made on the closed site "don't move over and can no
  longer be read". [source: changelog]

### Starting a design

- In a chat: ask for one, or "select **Output** > **Design** in the message
  box"; Claude "builds it beside your conversation". [source: help-start]
- On the Artifacts tab: "pick a Design template", or "click 'New' in the top
  right" when no template shows. [source: help-start]
- In Claude Code: "Ask Claude to turn your idea into a design, or use
  `/design` to create a design, on desktop or in the terminal".
  [source: help-start]
- `/design` takes a brief: "Claude drafts the design as artboards on one
  canvas and publishes the canvas as a Claude Design artifact". It needs
  Claude Code 2.1.265 or later. The artifact is reviewed "in a desktop
  browser"; selecting an element changes it, and each artboard exports as PNG
  or PDF. [source: code-artifacts]
- The help page's order of work is: start, "Attach or import the design
  system you want Claude to build with", "Add any relevant context
  (screenshots, a codebase)", describe, review on the canvas, refine, export
  or share. [source: help-start]
- Context it names: "screenshots of existing designs, competitor products,
  wireframes, or visual inspiration", and "Link a code repository so Claude
  understands your existing components, architecture, and styling patterns".
  [source: help-start] The product page adds "DOCX, PPTX, and XLSX files".
  [source: product]
- Whether an HTML file such as `prototype/index.html` can be attached as
  context is not stated on any of the three pages. [unverified] Attaching it
  to a chat and asking for a design would settle it.
- Alternatives are asked for in words: "Show me 2–3 alternative layouts for
  this page". [source: help-start]
- The size to design for is said in the brief: "Mention whether your design
  needs to work on mobile, tablet, and desktop, or just one of those". No
  device frames are described. [source: help-start]
- None of the pages says anything about light and dark themes, or names the
  technology a design is made of. [source: help-start] [source: product]
  Asking for both themes in the brief, and reading the standalone HTML
  export, would settle both.
- A design keeps no earlier states: "Claude Design doesn't have version history
  yet". [source: help-start]

### Design systems

- "A design system captures your colors, typography, components, and layout
  patterns, so Claude applies them to every new design and deck"; Claude
  "extracts them from the assets you provide". [source: help-system]
- They are "available in beta on Pro, Max, Ultra, Team, and Enterprise
  plans". [source: help-system]
- From a chat: "Ask Claude to build a design system from your connected apps,
  uploaded files, Figma files, decks, logos, and fonts. This works best for
  brand design systems with fonts, colors, and guidelines". The page gives no
  steps, no accepted file types and no font formats for this route.
  [source: help-system]
- From Claude Code: "If your design system already exists as React
  components, run /design-sync in Claude Code. It reads your tokens and
  components directly". [source: help-system]
- `/design-sync` "publishes the components in a React design system's
  repository to claude.ai as a Design System artifact, so your designs use
  your real components". React is the only framework either page names; they
  say nothing of Svelte components or of a file of CSS custom properties on
  its own. [source: code-artifacts] [source: help-system]
- Whether `/design-sync` does anything useful in a repository whose
  components are Svelte is therefore unknown. [unverified] Running it in this
  repository, from a local Claude Code, once components exist would settle
  it.
- A design system synced from Claude Code is read-only on claude.ai: "edit
  the code and run `/design-sync` again". One made in a chat can be edited
  "on its page or ask Claude to make the changes". [source: code-artifacts]
  [source: help-system]
- `/design-sync` records the artifact's link in `.design-sync/artifact.json`,
  which is meant to be committed; a first sync "verifies every component and
  can take a few hours on a large repository"; the limits are "At most 4,080
  published files and 256 MiB in total". [source: code-artifacts]
- More than one design system can be brought in: "Bring in one or several
  design systems from a GitHub repo, design files, raw uploads, or your local
  codebase". [source: help-start]
- No page says whether a design can be made with no design system attached,
  or offers a published design system such as Material Design to start from.
  [source: help-start] [source: help-system] [source: product]

### Out of a design

- Export offers "Download as .zip", "Export as PDF", "Export as PPTX",
  "Export to Google Slides" and "Export as standalone HTML", and sending to a
  number of other tools; Figma is not among them. [source: help-start]
- To build a design in a repository: "open the menu under the design's name
  and choose 'Hand off to Claude Code'"; Claude Code then "continues from
  your existing work instead of starting over from a screenshot". What the
  handoff contains is not stated. [source: help-start]
- A design starts "private to you"; **Share** sets who can open it, and those
  it is shared with "can view, comment on, or edit it". [source: help-start]

### What a Claude Code session can publish

- An artifact published from Claude Code is "a live, interactive web page"
  at "a private URL on claude.ai", "one self-contained page with no backend".
  [source: code-artifacts]
- Publishing needs a Pro, Max, Ultra, Team or Enterprise plan, a login with a
  claude.ai account (`/login`), and Claude Code 2.1.281 or later; a session
  on an API key, a gateway token or a cloud provider's credential "cannot
  publish". [source: code-artifacts]
- Artifacts are "off by default" in the Agent SDK, the GitHub Action and
  MCP-server contexts, and when Claude Code runs with `-p`.
  [source: code-artifacts]
- "Cloud sessions and `claude remote-control` sessions can't sync to an
  artifact", so `/design-sync` needs a session started locally.
  [source: code-artifacts]
- A published page "can load scripts from six public CDN hosts: cdnjs,
  Tailwind, jQuery, unpkg, Plotly, and selected paths on jsDelivr", and "The
  CSP blocks all other third-party scripts". [source: code-artifacts]
- Typefaces: "The page can load typefaces from Google Fonts", and "Claude
  inlines any other typeface as a @font-face data URI". So a face that Google
  Fonts carries shows in a published page without being embedded, and any
  other face has to be given to Claude as a file. [source: code-artifacts]
  The page says this of artifacts published from Claude Code; that a design
  made in a chat follows the same rule is not stated. [unverified] A design
  that names a Google Fonts face, opened in a browser, would settle it.
- The docs index lists no other page with "design" in its title or
  description; the artifacts page is the whole of Claude Code's
  documentation on `/design` and `/design-sync`. [source: code-index]
- A Claude Code 2.1.353 session that was started remotely and not at a
  terminal was offered neither an artifact tool nor `/design`, and every tool
  of its `claude_design` connector answered only "Claude Design now lives in
  Claude, so tools like Claude Code can't reach standalone projects".
  [observed: the session that wrote this page, 20 December 2026; `claude
  --version` gave 2.1.353]

## Where this project departs from the subject

Nowhere yet. The notebook's client is Svelte, so the one documented route
from a repository's components into a design system (`/design-sync`, React)
is not known to apply; the design page for #309 says which route the project
takes.

## Not covered

- What `/design` does in a local session of this repository: not run. The
  owner running it once settles what it asks for and what it publishes.
- What "Hand off to Claude Code" delivers: not stated by any page read.
  Handing off one design settles it.
- Whether a design system made in a chat from an uploaded stylesheet keeps
  the stylesheet's custom-property names: not stated. Making one settles it.
