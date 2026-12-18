// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Run after `vite build`: makes the fallback page's links to the build
// relative, so one build serves under any path prefix (#262). SvelteKit
// writes a fallback page with absolute paths whatever `paths.relative` says;
// with hash routing the rest of the build already finds its base itself
// (docs/design/reference/sveltekit-spa-served-by-python.md, Base path).
//
// Usage: node scripts/relative-fallback.ts build/index.html

import { readFileSync, writeFileSync } from 'node:fs';

// A quoted value that starts with /_app/: an href, a src or an import().
const ABSOLUTE_BUILD_LINK = /(["'])\/_app\//;
// /_app/ left at the start of any other value (unquoted, in backticks): a form
// SvelteKit did not use when this was written, which would break a prefix.
const LEFTOVER_BUILD_LINK = /(^|[^.\w/-])\/_app\//;

/**
 * Rewrites every quoted link that starts with `/_app/` to start with `./_app/`.
 *
 * @param html - The fallback page as SvelteKit wrote it.
 * @returns The page with its links to the build relative to the page.
 * @throws Error when the page holds no such link: SvelteKit changed how it
 *   writes the page, and the build would not work under a prefix.
 */
export function relativeAssetLinks(html: string): string {
	if (!ABSOLUTE_BUILD_LINK.test(html)) {
		throw new Error('the fallback page has no link starting with /_app/ to make relative');
	}
	const rewritten = html.replaceAll(new RegExp(ABSOLUTE_BUILD_LINK, 'g'), '$1./_app/');
	if (LEFTOVER_BUILD_LINK.test(rewritten)) {
		throw new Error('the fallback page still links /_app/ in a form this step does not rewrite');
	}
	return rewritten;
}

// Run by every client build (`npm run build`), which the browser tests and
// the image check use; the tests import the function above instead.
/* v8 ignore next 7 */
if (import.meta.main) {
	const page = process.argv[2];
	if (page === undefined) {
		throw new Error('usage: node scripts/relative-fallback.ts <fallback page>');
	}
	writeFileSync(page, relativeAssetLinks(readFileSync(page, 'utf8')));
}
