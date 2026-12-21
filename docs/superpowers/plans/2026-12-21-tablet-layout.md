# The tablet layout (#341)

#341 asks that from 840 px wide the sample campaign's list stand at the left and the chosen entity's panel beside it, with the chosen row marked; below 840 px one screen at a time, as on a phone; both widths passing the quality floor in both schemes. The look's design page, section 9 ("On a tablet"), and the canvas's Tablet frames (#309) draw it: the list at a fixed 412 px, the panel in a pane taking the rest. Material's list-detail shows a back button in the detail only when one pane shows ([reference](../../design/reference/cross-platform-look.md), "Material 3: tablets").

The canvas did not draw a tablet before an entity is chosen, the first thing `#/sample` shows there. The agent drew it on the canvas, in a row "Tablet: before an entity is chosen", and the owner chose it on 21 December 2026: the pane says "Choose an entity in the list to see its journal.", over an empty pane and the list alone.

It ships as a stack on top of #340's (`stacking-prs`), each pull request one behaviour.

## 1. feat(client): mark the row of the entity in view, in its list

#381, branch `feat/341-current-row`, base `feat/340-ask-bar`. Refs #341.

- The main screen marks the row of the entity whose panel is in view, and brings that entity's list into view with it, at once when the page opens at the panel's address. A phone sees the second part: Back from a panel loaded at its address lands on the entity's own list, its row focused. The mark shows once the two stand side by side.

## 2. feat(client): the list beside the panel from 840 px

Branch `feat/341-tablet`, base `feat/341-current-row`. Closes #341.

- From 840 px, the top bar across the window, the list pane at 412 px with inset rounded rows, and the panel in a pane beside it, with no Back; the pane before an entity is chosen saying what to do. Below 840 px, as on a phone. The panel is keyed on its entity, so choosing another row starts it afresh. The quality floor and the browser tests run at both widths, and one browser test crosses 840 px with an entity chosen.
