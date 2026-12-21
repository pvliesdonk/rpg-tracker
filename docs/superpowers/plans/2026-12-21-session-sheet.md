# The session sheet (#340)

#340 asks that the session button in the top bar open the session sheet on the sample campaign, that the first entry a while after the latest session ask whether it is still that session, and that both pass the quality floor in both schemes. The capture flow's section 3 says what the sheet holds and how the question is asked; the owner drew neither, so the agent drew both on the owner's canvas (#309), in a row "Sessions", and the owner agreed to them on 21 December 2026:

- The question is two buttons on the session line of the sheet that adds an entity and of the panel's bar, as the capture flow says, not a sheet or a dialog over it (the owner's answer, 21 December 2026, where #340's text says the entry opens the session sheet).
- Its words name the latest session's date, never the hours since it: "Session 13 was on Saturday 19 December. Is this still session 13?" What matters to the group is that the notebook stops assuming it is the same session, not the exact 20 hours (the owner, on the canvas).

It ships as a stack on top of #339's (`stacking-prs`), each pull request one behaviour.

## 1. refactor(client): give every sheet one dialog

#375, branch `feat/340-sheet`, base `feat/339-bar`. Refs #340.

- `Sheet.svelte`: the modal dialog at the bottom, its scrim, its rise and its place above the on-screen keyboard, moved out of `NewEntitySheet.svelte`, which now holds only its fields. Its tests move with it. Nothing changes on screen; one browser test of the sheet now waits for it to finish rising before it measures (CI).

## 2. feat(client): open the session sheet from the top bar

#376, branch `feat/340-session-sheet`, base `feat/340-sheet`. Refs #340.

- The top bar's session button, "Session N", opens the session sheet: the session's number and its date, in the phone's own format, with "today" beside a date that is the phone's today, its title if it has one, and whether new entries go into it; Close.

## 3. feat(client): start the next session from the session sheet

Branch `feat/340-start`, base `feat/340-session-sheet`. Refs #340.

- "Start session N+1" on the sheet asks once, in the same sheet; Cancel goes back, the confirmed Start closes it and saves nothing yet. The next session's number comes from the server (the view gains `nextSession`), as the session a new entry goes into does.

## 4. feat(client): ask a while later whether it is still the same session

Closes #340.

- The question on the session line, in the sheet that adds an entity and the panel's bar, with Add to session N and Start session N+1; the 20 hours are the server's, so the view says when to ask.
