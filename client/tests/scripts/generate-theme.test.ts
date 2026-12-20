// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { SEED, themeStylesheet } from '../../scripts/generate-theme.ts';
import committed from '../../src/lib/theme/colours.css?raw';

describe('themeStylesheet', { tags: ['small'] }, () => {
	it('gives the stylesheet in the repository from the seed, so no one edits it by hand', () => {
		expect(committed).toBe(themeStylesheet(SEED));
	});

	it('takes its colours from the seed it is given', () => {
		const other = themeStylesheet(0xff1f7a6d);

		expect(other).not.toBe(themeStylesheet(SEED));
		expect(other).toContain('from the seed #1F7A6D;');
	});

	it('writes the seed with its leading zeros', () => {
		expect(themeStylesheet(0xff00aa33)).toContain('from the seed #00AA33;');
	});
});
