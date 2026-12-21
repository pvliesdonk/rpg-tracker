---
type: Reference
title: "Installing a web app on a phone: Chrome's install criteria, the manifest, its icons, and the cookies their requests carry"
description: What Chrome on Android needs before its menu installs a web app, how the HTML standard and Chromium fetch the manifest and its icons and with which credentials, how a manifest's start_url and scope resolve, what a maskable icon must keep in, how WebKit collects an iPhone's home-screen icon, and which DevTools commands let a test check installability.
subject_version: "WHATWG HTML as of 2026-12-21; W3C Web Application Manifest, Editor's Draft as of 2026-12-21; Chromium 9d8b0ed925de, WebKit ac2af82 (main on 2026-12-21); web.dev install criteria updated 2024-09-19; Chrome DevTools Protocol tip-of-tree on 2026-12-21; Python 3.15.2"
valid_for: "Chrome 108+ on Android; Web Application Manifest ED; Safari 26.x"
generated:
  by: process:researching-references
  at: 2026-12-21T17:50:00+00:00
stale_after: 2027-06-21T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-21T17:53:00+00:00
status: stable
sources:
  - id: install-criteria
    title: 'web.dev, "What does it take to be installable?" (last updated 2024-09-19)'
    resource: https://web.dev/articles/install-criteria
    accessed: 2026-12-21
  - id: chrome-criteria-blog
    title: 'Chrome for Developers blog, "Revisiting Chrome''s installability criteria"'
    resource: https://developer.chrome.com/blog/update-install-criteria
    accessed: 2026-12-21
  - id: html-manifest
    title: 'WHATWG HTML, "Link type manifest"'
    resource: https://html.spec.whatwg.org/multipage/links.html#link-type-manifest
    accessed: 2026-12-21
  - id: html-cors-settings
    title: 'WHATWG HTML, "CORS settings attributes" (the CORS settings attribute credentials mode)'
    resource: https://html.spec.whatwg.org/multipage/urls-and-fetching.html#cors-settings-attributes
    accessed: 2026-12-21
  - id: manifest-spec
    title: "W3C, Web Application Manifest, Editor's Draft"
    resource: https://w3c.github.io/manifest/
    accessed: 2026-12-21
  - id: chromium-manifest-fetcher
    title: Chromium source, third_party/blink/renderer/modules/manifest/manifest_fetcher.cc
    resource: https://github.com/chromium/chromium/blob/9d8b0ed925ded449e32ba057b21a401e308ffd9d/third_party/blink/renderer/modules/manifest/manifest_fetcher.cc
    accessed: 2026-12-21
  - id: chromium-image-fetcher
    title: Chromium source, third_party/blink/renderer/modules/image_downloader/multi_resolution_image_resource_fetcher.cc
    resource: https://github.com/chromium/chromium/blob/9d8b0ed925ded449e32ba057b21a401e308ffd9d/third_party/blink/renderer/modules/image_downloader/multi_resolution_image_resource_fetcher.cc
    accessed: 2026-12-21
  - id: webkit-link-rel
    title: WebKit source, Source/WebCore/html/LinkRelAttribute.cpp
    resource: https://github.com/WebKit/WebKit/blob/ac2af825ef2fe09a5fe2216d0f4fdc4f3d7d29d6/Source/WebCore/html/LinkRelAttribute.cpp
    accessed: 2026-12-21
  - id: webkit-link-icon-collector
    title: WebKit source, Source/WebCore/html/LinkIconCollector.cpp
    resource: https://github.com/WebKit/WebKit/blob/ac2af825ef2fe09a5fe2216d0f4fdc4f3d7d29d6/Source/WebCore/html/LinkIconCollector.cpp
    accessed: 2026-12-21
  - id: chromium-webapk-proto
    title: Chromium source, components/webapps/browser/android/webapk/webapk_proto_builder.cc
    resource: https://github.com/chromium/chromium/blob/9d8b0ed925ded449e32ba057b21a401e308ffd9d/components/webapps/browser/android/webapk/webapk_proto_builder.cc
    accessed: 2026-12-21
  - id: chromium-webapk-hasher
    title: Chromium source, webapk_icons_hasher.cc and webapk_single_icon_hasher.cc (components/webapps/browser/android/webapk/)
    resource: https://github.com/chromium/chromium/blob/9d8b0ed925ded449e32ba057b21a401e308ffd9d/components/webapps/browser/android/webapk/webapk_single_icon_hasher.cc
    accessed: 2026-12-21
  - id: chromium-simple-url-loader
    title: Chromium source, services/network/public/cpp/simple_url_loader.h
    resource: https://github.com/chromium/chromium/blob/9d8b0ed925ded449e32ba057b21a401e308ffd9d/services/network/public/cpp/simple_url_loader.h
    accessed: 2026-12-21
  - id: apple-web-apps
    title: 'Apple, Safari Web Content Guide, "Configuring Web Applications" (archived documentation)'
    resource: https://developer.apple.com/library/archive/documentation/AppleApplications/Reference/SafariWebContent/ConfiguringWebApplications/ConfiguringWebApplications.html
    accessed: 2026-12-21
  - id: css-env
    title: "W3C, CSS Environment Variables Module Level 1, Editor's Draft (safe area inset variables)"
    resource: https://drafts.csswg.org/css-env-1/
    accessed: 2026-12-21
  - id: css-round-display
    title: "W3C, CSS Round Display Level 1, Editor's Draft (the viewport-fit descriptor)"
    resource: https://drafts.csswg.org/css-round-display/
    accessed: 2026-12-21
  - id: chrome-edge-to-edge
    title: 'Chrome for Developers, "Chrome on Android edge-to-edge migration guide"'
    resource: https://developer.chrome.com/docs/css-ui/edge-to-edge
    accessed: 2026-12-21
  - id: webkit-iphone-x
    title: 'WebKit blog, "Designing Websites for iPhone X"'
    resource: https://webkit.org/blog/7929/designing-websites-for-iphone-x/
    accessed: 2026-12-21
  - id: cdp
    title: Chrome DevTools Protocol, browser_protocol.json (Page and Emulation domains)
    resource: https://github.com/ChromeDevTools/devtools-protocol/blob/master/json/browser_protocol.json
    accessed: 2026-12-21
---

# Installing a web app on a phone

What installing the notebook on a phone (#296) depends on: what Chrome on Android asks of a page before its menu installs it, how the manifest and its icons are fetched behind the notebook's login, how the manifest's addresses resolve under a path prefix, what a maskable icon keeps, and how a test can ask Chromium whether the page is installable. How the tab's icon is fetched, WebKit's icon loader included, is in [a browser tab's icon](browser-tab-icon.md); how a login carries into a home-screen app, in [what a browser app sees when its login ends](browser-login-failure-modes.md), "Home-screen web apps".

## Scope

- Covers: Chrome's install criteria on Android; the safe areas and `viewport-fit` of a page drawn under a phone's bars; the manifest's fetch and its credentials, in the standard and in Chromium; `start_url`, `scope` and `display`; icon purposes and the maskable safe zone; the credentials of a manifest icon's fetch in Chromium; WebKit's `apple-touch-icon` links; DevTools commands for installability and safe areas.
- Not covered: Safari's own install flow and which icon it puts on the Home Screen (Apple's code is not public); Firefox; desktop installs; service workers and offline use, a non-goal.
- Depended on by: `client/static/manifest.webmanifest`, `client/src/app.html`, `client/scripts/render-icons.ts`, `src/whatshisname/api/login.py` (which paths answer without a login), the safe-area padding in `client/src/lib/theme/theme.css` and `client/src/lib/view/`, and `client/e2e/install.spec.ts` and `client/e2e/safe-areas.spec.ts` (#296).

## Claims

### What Chrome asks before it installs

- Chrome shows its install promotion and fires `beforeinstallprompt` when the page is served over HTTPS, is not installed, meets an engagement heuristic, and links a manifest with `short_name` or `name`, icons including a 192 px and a 512 px one, `start_url`, a `display` of `fullscreen`, `standalone`, `minimal-ui` or `window-controls-overlay`, and no `prefer_related_applications` set true. [source: install-criteria]
- Since Chrome 108 on mobile and 112 on desktop, installing from the browser's menu no longer needs a service worker with a fetch handler; the install prompt still did when the post was written. [source: chrome-criteria-blog] So a page with a manifest and no service worker installs from the menu, which is what #296 asks.
- Users can install a page that misses the criteria too; the menu then adds a shortcut that opens in the browser [source: install-criteria], which is what the owner's phone did before the notebook had a manifest (#296).

### The manifest's fetch

- The standard fetches a manifest link with mode "cors", destination "manifest", and the credentials mode of the link's `crossorigin` attribute. [source: html-manifest] No attribute and `anonymous` both give "same-origin", `use-credentials` gives "include". [source: html-cors-settings] By the standard, then, a same-origin manifest carries the page's cookies either way.
- Chromium departs from that: it fetches the manifest with credentials "omit" unless the link asks for credentials, and "include" when it does. [source: chromium-manifest-fetcher] Behind a login that needs a cookie, Chrome reaches the manifest only through a link with `crossorigin="use-credentials"`.
- A manifest answered with a Content-Type that is not a JSON MIME type is not processed. [source: html-manifest] Its media type is `application/manifest+json`, registered with the extension `.webmanifest`. [source: manifest-spec] Python 3.15.2's `mimetypes` maps `.webmanifest` to `application/manifest+json` [observed: `mimetypes.guess_type`, 2026-12-21], which is what Starlette's static files answer.

### What the manifest's members mean

- `start_url` is parsed with the manifest's own URL as its base, and ignored unless it is on the document's origin; without it, the start URL is the document's URL. [source: manifest-spec] So `"./"` in a manifest at `/tracker/manifest.webmanifest` starts the app at `/tracker/`, under whatever prefix the page is served.
- `scope` is parsed with the manifest's URL as its base too; without it, the scope is the start URL with its filename, query and fragment removed. [source: manifest-spec]
- `display` defaults to "browser"; a value not in the list of display modes is ignored. [source: manifest-spec]
- An icon's `purpose` is a list of "monochrome", "maskable" and "any", "any" by default; an icon with several purposes may be used for any of them, and one with none recognised is ignored. A maskable icon keeps what matters inside its safe zone, a circle with a radius of 40% of the icon's size, centred, since a platform may mask everything outside it. [source: manifest-spec]

### The icons' fetch

- Chromium downloads a manifest's icons with mode "no-cors" and credentials "include" [source: chromium-image-fetcher], so the icons behind the login arrive with its cookie, as the tab's icon does in Chromium ([a browser tab's icon](browser-tab-icon.md)).
- Installing on Android mints a WebAPK, and the phone's request carries each icon's address, its hash when it has one, and its bytes (`image_data`) when it has them. [source: chromium-webapk-proto] The phone downloads each icon itself with credentials "omit", so behind the login the answer is a 401. SimpleURLLoader returns no body for a non-2xx answer unless asked (`SetAllowHttpErrorResults`), and the hasher does not ask, so that icon gets neither bytes nor a hash; only a 2xx answer that is not a PNG or JPEG is fetched again, through the page's frame. The launcher icon then falls back to the bitmap the phone already holds, fetched with the cookie (The icons' fetch, above). [source: chromium-webapk-hasher] [source: chromium-simple-url-loader] So the launcher icon's bytes reach the request; a splash icon of the other size goes with its address alone. What Google's minting server does with an icon without bytes, and whether it fetches the address itself, which would get the 401, is [unverified]: its code is not public. If the owner's phone installs a shortcut instead of a WebAPK, or the app opens without its splash icon, opening `icon-192.png` and `icon-512.png` without a login, as the tab's icon is, would settle it.
- Apple's guide names the home-screen icon of a site a Web Clip icon: a PNG file at the site's root named `apple-touch-icon.png`, or one named by a `<link rel="apple-touch-icon">`, with a `sizes` attribute per resolution, 180×180 for an iPhone's retina screen; the most appropriate size for the device is used. [source: apple-web-apps] Under a path prefix the file at the host's root is outside the notebook, so the page links its own.
- WebKit reads `apple-touch-icon` and `apple-touch-icon-precomposed` links as icon links of their own type [source: webkit-link-rel], collected with the tab's icons, touch icons first. [source: webkit-link-icon-collector] WebKit's icon loader fetches with credentials "omit" ([a browser tab's icon](browser-tab-icon.md)). Whether Safari's Add to Home Screen loads the touch icon through that loader, and so without the login's cookie, is [unverified]: Safari's code for it is not public. An iPhone adding the page to its Home Screen, with the server's log of the icon's request, settles it.

### Checking it in a test

- The DevTools protocol's `Page.getAppManifest` returns the current document's processed manifest, waiting for it to load, and `Page.getInstallabilityErrors` (experimental) lists why the page is not installable. [source: cdp] Both are Chromium's; WebKit has no DevTools protocol in Playwright.
- In Playwright 1.66.1's headless Chromium 161, `Page.getInstallabilityErrors` returned no errors even for a page with no manifest, so it says nothing there; `Page.getAppManifest` returned a broken manifest's parse error and the processed members (`display`, `startUrl`, `scope`). [observed: a probe spec, 2026-12-21] `client/e2e/install.spec.ts` asks the second, and fails when `display` is not `standalone`.
- `Emulation.setSafeAreaInsetsOverride` (experimental) sets the values of `env(safe-area-inset-*)` and `env(safe-area-max-inset-*)`. [source: cdp]

### Safe areas

- The safe area insets, `env(safe-area-inset-top|right|bottom|left)`, are lengths that define a rectangle inside the viewport in which all content is visible on a display that is not rectangular; on a rectangular display they are all zero. [source: css-env] (§2.1) They are dynamic; `safe-area-max-inset-*` hold their largest values. [source: css-env] (§2.2)
- `viewport-fit` in the viewport `<meta>` chooses the viewport's rectangle: `contain`, the largest rectangle inside the display; `cover`, the smallest rectangle around it. [source: css-round-display] WebKit's default, `auto`, insets the page itself; with `cover`, the page lays out to the full screen, and the author pads what matters with the insets. [source: webkit-iphone-x]
- Chrome on Android draws edge to edge from Chrome 135 on small screens: the viewport may extend into the gesture navigation bar when Chrome's toolbars are retracted. A page opts in with `viewport-fit=cover`, and an element fixed to the bottom uses `safe-area-inset-bottom`, which follows the bar as it moves. [source: chrome-edge-to-edge]
- What `safe-area-inset-bottom` reads while the on-screen keyboard is up, on an iPhone and on Android, is [unverified]: the sources above say nothing about the keyboard. The notebook assumes the keyboard covers the home indicator and that the inset stays, as the owner's note on #296 does, and takes the inset less the keyboard's height (`--visible-bottom`, never below 0). A phone with the keyboard up settles it.
- `Emulation.setSafeAreaInsetsOverride` in headless Chromium 161 set the insets that `env()` reads on a page, also with `viewport-fit` taken out of the page, so the browser tests check the padding and not whether a phone gives insets. [observed: `client/e2e/safe-areas.spec.ts`, with and without `viewport-fit=cover`, 2026-12-21] An inset left out of the call reads as undefined. [source: cdp]

## Where this project departs from the subject

- The page links its manifest with `crossorigin="use-credentials"`, which the standard does not need for a same-origin manifest, because Chromium omits the cookie without it (the owner's choice on #296, 21 December 2026, over serving the manifest without a login).
- `/apple-touch-icon.png` answers without a login, as `/favicon.svg` does, because WebKit's icon loader omits credentials (the owner's choice on #296, 21 December 2026).

## Not covered

- Which icon Safari puts on an iPhone's Home Screen without an `apple-touch-icon`, and whether it reads the manifest's.
- What Google's minting server does with the icons it is sent, beyond what the phone sends it.
