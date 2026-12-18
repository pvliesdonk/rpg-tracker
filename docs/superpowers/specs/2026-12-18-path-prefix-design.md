# The image under a path prefix (#262), short design

## Intent

The owner runs the notebook at `https://dnd.liesdonk.nl/tracker`, beside the
group's other tools on one host. One published image must run at the root of
a domain or under any prefix, with no rebuild and no setting in the image.

## Approaches

1. **Hash routing** (chosen by the owner). SvelteKit's `router.type: 'hash'`
   makes the page compute its base in the browser
   (`new URL('.', location)`), and the client's chunks carry no absolute
   path. Addresses become `/tracker/#/...`. Supported by SvelteKit for
   servers the app does not control; rules out server rendering, which the
   app does not use.
2. Placeholder base rewritten by the server: clean addresses, but the server
   must serve and rewrite the client itself and depends on undocumented
   build internals. Not chosen.
3. Prefix fixed at build time (`paths.base`): one image per prefix, so the
   home deployment would not run the image CI checked. Not chosen.

## Design

- `client/vite.config.ts`: `router: { type: 'hash' }`.
- `client/src/routes/+layout.ts` and its test go: hash routing refuses page
  options (`router_hash_page_options`), and implies no server rendering.
- The fallback page `index.html` is still written with absolute `/_app/...`
  links (SvelteKit: fallback pages always use absolute paths). A post-build
  step in the client's `build` script rewrites them to `./_app/...`; a
  pure function does the rewrite and is unit-tested, and the step fails the
  build when it finds nothing to rewrite, so a SvelteKit change cannot pass
  silently.
- `apiBaseUrl()` returns `.` when `VITE_API_BASE_URL` is unset, so the
  client asks `./api/...` relative to the page: `/api/...` at the root,
  `/tracker/api/...` under the prefix.
- The server is unchanged: the proxy strips the prefix. The page needs its
  trailing slash (`/tracker/`); the proxy redirects `/tracker` there. Both
  are proxy configuration, documented in the README; the full proxy example
  stays #245's.
- A browser test loads the page through a small prefix-stripping proxy at
  `/tracker/` and checks the page reads the server's version, beside the
  existing test at the root.
- Docs: `architecture.md` (client and Image), the SvelteKit reference page
  (hash routing claims, observed on 3.5.3), README (running under a prefix).
  No new trust boundary.

## Left to the builder

The post-build step's language (a Node script beside the client), the
proxy's shape in the browser test, test names.
