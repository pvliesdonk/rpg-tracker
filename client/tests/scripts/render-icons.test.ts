// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { iconPage, SIZES } from '../../scripts/render-icons.ts';

describe('iconPage', { tags: ['small'] }, () => {
	it('shows the drawing itself, filling a square of the size asked for', () => {
		const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"/>';
		const image =
			/<img src="data:image\/svg\+xml;base64,([^"]*)" width="(\d+)" height="(\d+)"/.exec(
				iconPage(svg, 192)
			);

		expect(image?.slice(2)).toEqual(['192', '192']);
		expect(atob(image?.[1] ?? '')).toBe(svg);
	});

	it('renders the two sizes Chrome installs from', () => {
		expect(SIZES).toEqual([192, 512]);
	});
});
