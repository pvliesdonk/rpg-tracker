---
type: Reference
title: 'A browser tab''s icon: SVG support, how a browser picks and fetches it, and SvelteKit''s static files'
description: Which browsers show an SVG file as a tab's icon, how the HTML standard and the engines choose an icon and when they ask for /favicon.ico, whether the icon request carries the page's cookies, and how SvelteKit 3 copies static files and writes their links in a hash-routed fallback page.
subject_version: "WHATWG HTML as of 2026-12-20; Chromium e632efecb325, Firefox cc211618aae8, WebKit a633ccc (main on 2026-12-20); Safari 26; @mdn/browser-compat-data 8.1.14; SvelteKit 3.5.3 with adapter-static 4.0.1"
valid_for: "Chrome 80+, Firefox 41+, Safari 26.x; SvelteKit 3.x"
generated:
  by: process:researching-references
  at: 2026-12-20T20:20:00+00:00
stale_after: 2027-06-20T20:20:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-20T20:33:00+00:00
status: stable
sources:
  - id: html-icon
    title: 'WHATWG HTML, "Link type icon"'
    resource: https://html.spec.whatwg.org/multipage/links.html#rel-icon
    accessed: 2026-12-20
  - id: html-link-request
    title: 'WHATWG HTML, the link element: "create link options" and "create a link request"'
    resource: https://html.spec.whatwg.org/multipage/semantics.html#the-link-element
    accessed: 2026-12-20
  - id: html-cors-request
    title: 'WHATWG HTML, "create a potential-CORS request"'
    resource: https://html.spec.whatwg.org/multipage/urls-and-fetching.html#create-a-potential-cors-request
    accessed: 2026-12-20
  - id: chromestatus-svg-favicon
    title: 'Chrome Platform Status, "Support for SVG in favicons"'
    resource: https://chromestatus.com/feature/5180316371124224
    accessed: 2026-12-20
  - id: chromium-image-downloader
    title: 'Chromium source, image_downloader_impl.cc'
    resource: https://source.chromium.org/chromium/chromium/src/+/e632efecb325fc3846ba9f60ca509336ac387ff3:third_party/blink/renderer/modules/image_downloader/image_downloader_impl.cc
    accessed: 2026-12-20
  - id: chromium-document
    title: 'Chromium source, document.cc (icon links and the /favicon.ico fallback)'
    resource: https://source.chromium.org/chromium/chromium/src/+/e632efecb325fc3846ba9f60ca509336ac387ff3:third_party/blink/renderer/core/dom/document.cc
    accessed: 2026-12-20
  - id: chromium-fetcher
    title: 'Chromium source, multi_resolution_image_resource_fetcher.cc'
    resource: https://source.chromium.org/chromium/chromium/src/+/e632efecb325fc3846ba9f60ca509336ac387ff3:third_party/blink/renderer/modules/image_downloader/multi_resolution_image_resource_fetcher.cc
    accessed: 2026-12-20
  - id: firefox-41
    title: 'Firefox 41.0 release notes'
    resource: https://www.mozilla.org/en-US/firefox/41.0/releasenotes/
    accessed: 2026-12-20
  - id: firefox-favicon-loader
    title: 'Firefox source, browser/modules/FaviconLoader.sys.mjs'
    resource: https://github.com/mozilla-firefox/firefox/blob/cc211618aae8cff355e1eb9b47cf6e525e508545/browser/modules/FaviconLoader.sys.mjs
    accessed: 2026-12-20
  - id: firefox-link-handler
    title: 'Firefox source, browser/actors/LinkHandlerChild.sys.mjs'
    resource: https://github.com/mozilla-firefox/firefox/blob/cc211618aae8cff355e1eb9b47cf6e525e508545/browser/actors/LinkHandlerChild.sys.mjs
    accessed: 2026-12-20
  - id: safari-26-notes
    title: 'Safari 26 release notes'
    resource: https://developer.apple.com/documentation/safari-release-notes/safari-26-release-notes
    accessed: 2026-12-20
  - id: webkit-safari-26
    title: 'WebKit blog, "WebKit Features in Safari 26.0", "SVG icons"'
    resource: https://webkit.org/blog/17333/webkit-features-in-safari-26-0/
    accessed: 2026-12-20
  - id: webkit-icon-loader
    title: 'WebKit source, Source/WebCore/loader/icon/IconLoader.cpp'
    resource: https://github.com/WebKit/WebKit/blob/a633ccc/Source/WebCore/loader/icon/IconLoader.cpp
    accessed: 2026-12-20
  - id: webkit-document-loader
    title: 'WebKit source, Source/WebCore/loader/DocumentLoader.cpp'
    resource: https://github.com/WebKit/WebKit/blob/a633ccc/Source/WebCore/loader/DocumentLoader.cpp
    accessed: 2026-12-20
  - id: webkit-link-icon-collector
    title: 'WebKit source, Source/WebCore/html/LinkIconCollector.cpp'
    resource: https://github.com/WebKit/WebKit/blob/a633ccc/Source/WebCore/html/LinkIconCollector.cpp
    accessed: 2026-12-20
  - id: bcd-link-icon
    title: 'MDN browser-compat-data 8.1.14, html.elements.link.rel.icon'
    resource: https://github.com/mdn/browser-compat-data/blob/v8.1.14/html/elements/link.json
    accessed: 2026-12-20
  - id: bcd-svg
    title: 'MDN browser-compat-data 8.1.14, mediatypes.image.svg'
    resource: https://github.com/mdn/browser-compat-data/blob/v8.1.14/mediatypes/image/svg.json
    accessed: 2026-12-20
  - id: firefox-loadinfo
    title: 'Firefox source, netwerk/base/nsILoadInfo.idl'
    resource: https://github.com/mozilla-firefox/firefox/blob/cc211618aae8cff355e1eb9b47cf6e525e508545/netwerk/base/nsILoadInfo.idl
    accessed: 2026-12-20
  - id: webkit-cached-resource-loader
    title: 'WebKit source, Source/WebCore/loader/cache/CachedResourceLoader.cpp'
    resource: https://github.com/WebKit/WebKit/blob/a633ccc/Source/WebCore/loader/cache/CachedResourceLoader.cpp
    accessed: 2026-12-20
  - id: webkit-resource-request-base
    title: 'WebKit source, Source/WebCore/platform/network/ResourceRequestBase.h'
    resource: https://github.com/WebKit/WebKit/blob/a633ccc/Source/WebCore/platform/network/ResourceRequestBase.h
    accessed: 2026-12-20
  - id: webkit-network-session-cocoa
    title: 'WebKit source, Source/WebKit/NetworkProcess/cocoa/NetworkSessionCocoa.mm'
    resource: https://github.com/WebKit/WebKit/blob/a633ccc/Source/WebKit/NetworkProcess/cocoa/NetworkSessionCocoa.mm
    accessed: 2026-12-20
  - id: apple-web-clips
    title: 'Apple, Safari Web Content Guide (archived), "Configuring Web Applications"'
    resource: https://developer.apple.com/library/archive/documentation/AppleApplications/Reference/SafariWebContent/ConfiguringWebApplications/ConfiguringWebApplications.html
    accessed: 2026-12-20
  - id: kit-paths-relative
    title: 'SvelteKit 3.5.3, types/index.d.ts, paths.relative (installed package)'
    resource: https://github.com/sveltejs/kit/blob/@sveltejs/kit@3.5.3/packages/kit/types/index.d.ts
    accessed: 2026-12-20
  - id: kit-project-structure
    title: 'SvelteKit docs, "Project structure", app.html'
    resource: https://svelte.dev/docs/kit/project-structure
    accessed: 2026-12-20
---

# A browser tab's icon: SVG support, how a browser picks and fetches it, and SvelteKit's static files

What the client's tab icon (#50) depends on: which browsers show an SVG icon, how a browser chooses among icon links and when it asks the host for `/favicon.ico`, whether the icon request carries the login cookie the server requires, and how SvelteKit copies `client/static/` and writes a link in the hash-routed fallback page. Home-screen icons, the manifest and `apple-touch-icon` belong to #296 and are covered only where they change the tab icon.

## Scope

- Covers: SVG `rel="icon"` support in Chromium, Firefox and Safari; choosing among icon links; the `/favicon.ico` fallback; credentials on the icon request; SvelteKit's static files and `%sveltekit.assets%` in the fallback page.
- Does not cover: the web app manifest, `apple-touch-icon` and maskable icons (#296); dark-mode icons; Firefox for Android.
- Depended on by: `client/src/app.html` (the icon link), `client/static/favicon.svg`, `src/whatshisname/api/login.py` (which paths answer without a login), `docs/design/architecture.md` § Client.

## Claims

### Which browsers show an SVG icon

- @mdn/browser-compat-data 8.1.14 has no entry for an SVG file as an icon, only `html.elements.link.rel.icon` and the SVG media type. [source: bcd-link-icon] [source: bcd-svg]
- Chrome shows an SVG `rel="icon"` from version 80, on desktop and Android; the entry gives no version for Chrome on iOS, which runs on Safari's engine. [source: chromestatus-svg-favicon] Chromium decodes an icon as SVG when the response's type is `image/svg+xml`. [source: chromium-image-downloader]
- Firefox shows SVG icons from version 41 (22 September 2015), and its desktop loader prefers an SVG icon over the others, telling one by the link's `type` or the file's extension. [source: firefox-41] [source: firefox-favicon-loader]
- Safari 26 (15 September 2025) "Added support for SVG icons", used "everyplace there are icons in the interface, including favicons" and in Safari's tabs. [source: safari-26-notes] [source: webkit-safari-26] The release notes say Safari 26 is available for iOS 26, iPadOS 26 and macOS 26; the SVG item itself names no platform. [source: safari-26-notes]
- Chrome's status entry for the feature, created in 2019 and last changed in 2022, says Safari took SVG "for rel="mask-icon" (with restrictions) but not rel="icon"". [source: chromestatus-svg-favicon]
- browser-compat-data still says Safari on iOS uses no favicons at all, citing caniuse, in a note from April 2020 that predates Safari 26. [source: bcd-link-icon] Whether Safari on an iPhone shows a tab icon is [unverified]; no Apple page says so for the iPhone in particular. An iPhone with Safari 26 settles it.
- Safari 26 also takes icons given as `data:` URLs. [source: safari-26-notes]
- When a page also has an `apple-touch-icon`, WebKit ranks it above `rel="icon"`; WebKit then asks Safari whether to load each icon, in code that is not public. [source: webkit-link-icon-collector] [source: webkit-document-loader]

### How a browser chooses an icon, and `/favicon.ico`

- A browser selects "the most appropriate icon according to the type, media, and sizes attributes", uses the last of equals in tree order, and tries the next one when an icon cannot be used; `sizes="any"` marks a scalable icon such as an SVG. [source: html-icon]
- The `type` attribute is a hint that lets a browser skip a format it does not support. [source: html-link-request] Chromium and Firefox both check the response's type before decoding an icon as SVG. [source: chromium-image-downloader] [source: firefox-favicon-loader]
- "In the absence of a link with the icon keyword", a browser may fetch `/favicon.ico`, resolved against the host's root, not the page's directory. [source: html-icon] Chromium, Firefox and WebKit each ask for it only when the page has no `rel="icon"` link; a touch-icon link alone does not stop it. [source: chromium-document] [source: firefox-link-handler] [source: webkit-document-loader] So, for the tab's icon, a page under `/tracker/` with an icon link sends no request outside its prefix.
- Safari's older guide for home-screen icons says that "if no icons are specified using a link element, the website root directory is searched for icons with the apple-touch-icon... prefix". [source: apple-web-clips] That is #296's concern: such a search goes to the host's root, outside a path prefix.
- An icon link's `href` resolves against the document's base URL, which is the page's own address when it has no `<base>`. [source: html-link-request]

### Whether the icon request carries the login cookie

- The standard fetches an icon link with credentials mode "include", or "same-origin" when it has `crossorigin="anonymous"`; either sends cookies to an icon on the page's own origin. The `/favicon.ico` fallback uses "include". [source: html-cors-request] [source: html-icon]
- Chromium fetches the icon with credentials included and the document's site for cookies. [source: chromium-fetcher] Firefox fetches it with its default cookie policy, which is "SEC_COOKIES_INCLUDE" outside CORS mode. [source: firefox-favicon-loader] [source: firefox-loadinfo]
- WebKit's icon loader sets credentials "omit" and does not use stored credentials. [source: webkit-icon-loader] Its source still suggests the cookie goes along: a request allows cookies unless changed, the one place that turns "omit" into no cookies runs only for loads that use stored credentials, and the session for loads that do not keeps the cookie storage. [source: webkit-resource-request-base] [source: webkit-cached-resource-loader] [source: webkit-network-session-cocoa] Whether Safari sends the login's cookie with the icon request is [unverified]: Apple's network layer and Safari's decision whether to load an icon are not public. An iPhone with Safari 26 loading the page, with the server's log of the icon request, settles it.

### SvelteKit's static files and the link in the fallback page

- SvelteKit copies `static/` to the root of the client build, and adapter-static writes it into `build/` beside `index.html`. [observed: `npm run build` in a copy of `client/` with `static/favicon.svg`, SvelteKit 3.5.3, 2026-12-20, twice]
- `%sveltekit.assets%` in `app.html` is "either paths.assets, if specified, or a relative path to paths.base". [source: kit-project-structure] But "fallback pages will always use absolute paths, regardless of" `paths.relative`. [source: kit-paths-relative] In this build, SvelteKit wrote `href="%sveltekit.assets%/favicon.svg"` as `href="/favicon.svg"`, which misses the file under a path prefix, while `href="./favicon.svg"` was kept as written and resolves under any prefix. [observed: the same builds]
- `client/scripts/relative-fallback.ts` rewrites only `"/_app/` links, so it does not fix an asset link. [observed: the same builds]

### Small sizes

- Chromium draws an SVG icon as an `<img>` at the size the place it is shown asks for, and the feature's motivation names "hand-tuned icon(s) for small sizes and use a scalable icon as a catch-all". [source: chromestatus-svg-favicon] Safari makes the rasterised sizes itself. [source: webkit-safari-26]
- Safari before 26 shows no SVG icon, and with an icon link present it would not try `/favicon.ico`. [unverified] That follows from WebKit's current source, not from a test on an older Safari.

## Where this project departs from the subject

The client links one SVG and no ICO or PNG: every browser on the group's iPhones runs Safari's engine, which takes SVG icons from Safari 26, and the Android phones run a current Chrome. An older Safari shows no icon. The decision is in `docs/design/architecture.md`, Client. The server answers the icon without a login, so that it shows whatever Safari does with the cookie ([Login](../login.md)).

## Not covered

- Whether Safari on an iPhone shows a tab icon, and whether it sends the login cookie with the icon request (both `[unverified]` above).
- How the 16 and 32 px renderings look in each browser: no primary source discusses hinting of SVG icons.
- Firefox for Android, and Chrome for Android's tab switcher.
