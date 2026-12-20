# 0008. The client's look is Material 3, built on m3-svelte, in the phone's own typeface

- Status: Accepted
- Date: 20 December 2026
- Decided by: the owner, on 20 December 2026, in the design discussion that researched issue [#309](https://github.com/pvliesdonk/rpg-tracker/issues/309): choosing among three approaches with "We go for the first", and approving the [design page](../superpowers/specs/2026-12-20-notebook-look-design.md) with "Go ahead"; recorded by the agent

## Context

Research issue #309 asked what the notebook's look is. The owner's terms, 20 December 2026:

- "I want a clean look, that integrated well the system. I don't like how some DND apps have a completely skinned look. I don't like heavy graphics or vision unreadable fonts".
- "We use a mix. And I'd like something that feels at home on both, or at least not completely out of place", of iPhones and Android phones, and tablets.
- "we don't want to work on a design system from scratch", and, after a trial of m3-svelte: "I urge towards using m3 after all".

The evidence is in two references, both read on 20 December 2026:

- [design systems a Svelte 5 client can build on](../design/reference/design-systems-for-svelte.md);
- [looking at home on iPhone, Android and tablets](../design/reference/cross-platform-look.md).

## Options considered

The reasoning below is the record writer's, not the owner's.

- **One Material 3 look on every device, on m3-svelte, in the phone's own typeface.** One look to build and to check against the quality floor. On an iPhone it is a Material app: not Apple's look, and, with the system typeface and a calm accent, not out of place. m3-svelte's tabs stop at five, and it moves some indicators by script, which the reference records.
- **An iPhone look on iPhones and Material on Android.** Framework7 picks the look by itself, but brings its own router and app root beside SvelteKit. Konsta UI needs Tailwind 4 and detects neither the device nor its dark setting. Either way every screen is checked twice.
- **A neutral look of the project's own.** A design system from scratch, which the owner ruled out.

## Decision

The client's look is Material 3, built on m3-svelte, the same on every phone and tablet. Text is set in the phone's own typeface (`system-ui`); the image ships no font files. Colour comes from one accent, copper, through m3-svelte's colour properties, light and dark following the device. The design page holds the details: colours, layout, the theme's shape and the quality-floor checks.

## Consequences

The reasoning below is the record writer's.

- The client depends on m3-svelte and on the Vite settings it requires; a change of design system means rebuilding the screens' widgets, which the separation in the roadmap's acceptance for A look of its own keeps away from domain logic and data.
- No font is fetched from another host or stored in the image, so no font licence applies to the image.
- An iPhone does not get Apple's own look. If the group finds the app out of place there, that is a new decision superseding this one.
- Every browser check runs in one look; a WebKit project is still to be added (design page, section 11).
