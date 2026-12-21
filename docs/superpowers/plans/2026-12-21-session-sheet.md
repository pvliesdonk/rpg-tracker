# The session sheet (#340)

#340 asks that the session button in the top bar open the session sheet on the sample campaign, that the first entry a while after the latest session ask whether it is still that session, and that both pass the quality floor in both schemes. The capture flow's section 3 says what the sheet holds and how the question is asked; the owner drew neither, so the agent drew both on the owner's canvas (#309), in a row "Sessions", and the owner agreed to them on 21 December 2026:

- The question is two buttons on the session line of the sheet that adds an entity and of the panel's bar, as the capture flow says, not a sheet or a dialog over it (the owner's answer, 21 December 2026, where #340's text says the entry opens the session sheet).
- Its words name the latest session's date, never the hours since it: "Session 13 was on Saturday 19 December. Is this still session 13?" What matters to the group is that the notebook stops assuming it is the same session, not the exact 20 hours (the owner, on the canvas).

It ships as a stack on top of #339's (`stacking-prs`), each pull request one behaviour. Asking a while later turned out to be more than five source files, so it ships as three pull requests (4 to 6).

## 1. refactor(client): give every sheet one dialog

#375, branch `feat/340-sheet`, base `feat/339-bar`. Refs #340.

- `Sheet.svelte`: the modal dialog at the bottom, its scrim, its rise and its place above the on-screen keyboard, moved out of `NewEntitySheet.svelte`, which now holds only its fields. Its tests move with it. Nothing changes on screen; one browser test of the sheet now waits for it to finish rising before it measures (CI).

## 2. feat(client): open the session sheet from the top bar

#376, branch `feat/340-session-sheet`, base `feat/340-sheet`. Refs #340.

- The top bar's session button, "Session N", opens the session sheet: the session's number and its date, in the phone's own format, with "today" beside a date that is the phone's today, its title if it has one, and whether new entries go into it; Close.

## 3. feat(client): start the next session from the session sheet

#377, branch `feat/340-start`, base `feat/340-session-sheet`. Refs #340.

- "Start session N+1" on the sheet asks once, in the same sheet; Cancel goes back, the confirmed Start closes it and saves nothing yet. The next session's number comes from the server (the view gains `nextSession`), as the session a new entry goes into does.

## 4. feat(client): ask a while later on the new entity's session line

#378, branch `feat/340-ask-sheet`, base `feat/340-start`. Refs #340.

- The view gains `askSession`; `SessionQuestion.svelte` asks with the session's date and two buttons; the sheet that adds an entity shows it in place of its session line. The sample's page keeps this phone's answer and gives it to the sheet, the panel's bar and the session sheet. The sample does not ask yet.

## 5. feat(client): a start from the session sheet settles where this phone adds

#379, branch `feat/340-start-answers`, base `feat/340-ask-sheet`. Refs #340.

- The session sheet's confirmed Start gives the same answer as the question's Start, so the two agree on the sample.

## 6. feat(client): ask a while later in the panel's bar

Branch `feat/340-ask-bar`, base `feat/340-start-answers`. Closes #340.

- The question in the panel's bar, above its field, which then waits for the answer; the sample campaign asks (its latest session is weeks old); floor states for the sheet and the bar, asked and answered; the bar's keyboard and last-entry cases with the question showing.
