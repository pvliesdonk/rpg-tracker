// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { relativeAssetLinks } from '../../scripts/relative-fallback.ts';

describe('relativeAssetLinks', { tags: ['small'] }, () => {
	it('makes the links and imports of the build relative to the page', () => {
		const page = [
			'<link href="/_app/immutable/entry/start.js" rel="modulepreload">',
			'import("/_app/immutable/entry/app.js")',
			"<link href='/_app/immutable/assets/0.css' rel='stylesheet'>"
		].join('\n');

		expect(relativeAssetLinks(page)).toBe(
			[
				'<link href="./_app/immutable/entry/start.js" rel="modulepreload">',
				'import("./_app/immutable/entry/app.js")',
				"<link href='./_app/immutable/assets/0.css' rel='stylesheet'>"
			].join('\n')
		);
	});

	it('leaves a path that only contains _app further on alone', () => {
		const page = '<a href="/x/_app/y">x</a> <link href="/_app/a.js">';

		expect(relativeAssetLinks(page)).toBe('<a href="/x/_app/y">x</a> <link href="./_app/a.js">');
	});

	it('refuses a page that still links /_app/ in a form it does not rewrite', () => {
		const page = '<link href="/_app/a.js"> <script>import(`/_app/b.js`)</script>';

		expect(() => relativeAssetLinks(page)).toThrow(/_app/);
	});

	it('refuses a page with no link to the build', () => {
		expect(() => relativeAssetLinks('<html><body></body></html>')).toThrow(/_app/);
	});
});
