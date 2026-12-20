// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import icon from '../static/favicon.svg?raw';

describe('the tab icon', { tags: ['small'] }, () => {
	it('draws its question mark as a path, so it needs no typeface', () => {
		expect(icon).not.toMatch(/<text[\s>]/);
		expect(icon).toMatch(/<circle /);
	});

	it('is square, so every browser and crop keeps it whole', () => {
		expect(icon).toMatch(/viewBox="0 0 100 100"/);
	});
});
