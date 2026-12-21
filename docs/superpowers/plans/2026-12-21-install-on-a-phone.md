# Installing the notebook on a phone (#296)

#296 asks that on Android, Chrome's menu offer to install the notebook, and that the installed app open on its own, without the browser's address bar, under whatever path prefix the deployment uses. The owner chose on 21 December 2026 (recorded on #296):

- the manifest stays behind the login, linked with `crossorigin="use-credentials"`, since Chromium fetches a manifest without the login's cookie otherwise and its icons with it;
- the iPhone's home-screen icon answers without a login, as the tab's icon does, since WebKit's icon loader sends no cookies;
- the safe areas (`viewport-fit=cover`) are part of this issue.

#50 had already settled the drawing. The reference is [installing a web app on a phone](../../design/reference/web-app-install.md).

It ships as a stack on top of #336's (`stacking-prs`), each pull request one behaviour. The acceptance is the owner's Android phone installing it.

## 1. feat(client): install the notebook from Chrome's menu

Branch `feat/296-manifest`, base `test/336-webkit`. Refs #296.

- A manifest with the name, `start_url` and `scope` `./`, `display: standalone` and the icon at 192 and 512 px, linked with the login's cookie; the PNG files rendered from `favicon.svg` by a script.

## 2. feat: an iPhone's home-screen icon, answered without a login

Branch `feat/296-touch-icon`, base `feat/296-manifest`.

Refs #296.

- `apple-touch-icon.png` at 180 px, linked from the page and among the server's open paths, with the threat model and the login page saying so.

## 3. feat(client): the page under the status bar and the home indicator

Branch `feat/296-safe-areas`, base `feat/296-touch-icon`.

Refs #296.

- `viewport-fit=cover`, with the top bar padded for the status bar and the bars at the foot for the home indicator, checked with Chromium's safe-area override.

## 4. feat(client): the entity panel clear of the status bar and the notch

Branch `feat/296-panel-safe-areas`, base `feat/296-safe-areas`. Closes #296.

- Added after Claude's review of #388: the entity panel over the window is fixed, so it covers the top bar and lies outside the body's padding; its own edges stand in by the top and side insets, so what scrolls in it stays clear of the status bar, and beside the list, in the page's flow, they do not apply. ＋ stops adding the right inset the body's padding already gives it. Its own pull request, since #388 already changes five source files.
