# The browser tests in WebKit (#336)

#336 asks that the browser tests, the quality-floor checks included, also run in WebKit at an iPhone's size, locally and in CI. Every browser on an iPhone uses Safari's engine ([reference](../../design/reference/cross-platform-look.md), "The browser engine"); Playwright's WebKit is that engine built for Linux, not Safari itself.

A first run on an iPhone 17 in Playwright's WebKit 27.2 (21 December 2026) passed 117 of the 135 browser tests. The 18 that failed were of four kinds: the checks measuring WebKit differently (sizes in 64ths of a pixel, no box shadow on a button the platform draws), contrast axe could not decide (under the panel's sticky bar, at the iPhone's height in Chromium too; under a state layer), a test racing the slide between lists, and four tests that drive Chromium's DevTools protocol, which WebKit has not got.

It ships as a stack (`stacking-prs`), each pull request one behaviour.

## 1. test(client): ready the floor's checks for WebKit's engine

#383, branch `fix/336-floor-checks-webkit`, base `main`. Refs #336.

- The checks and their tests pass in both engines before WebKit runs in CI: sizes to the hundredth of a pixel, fixtures that draw their own shadow ring, contrast measured under a bar or a state layer, and a test that waits for the slide to end.

## 2. test(client): run the browser tests in WebKit at an iPhone's size

Branch `test/336-webkit`, base `fix/336-floor-checks-webkit`. Closes #336.

- A WebKit project on an iPhone, in CI on Ubuntu with its system libraries, and locally in Playwright's own image where the machine cannot run WebKit itself. The four tests on Chromium's DevTools protocol are skipped in WebKit, named in the design page as not covered there.
