// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import page from '../src/app.html?raw';
import colours from '../src/lib/theme/colours.css?raw';

/** The page's theme-color for one colour scheme, as app.html writes it. */
function themeColor(scheme: 'light' | 'dark'): string | undefined {
	const tag = new RegExp(
		`<meta name="theme-color" media="\\(prefers-color-scheme: ${scheme}\\)" content="(#[\\da-f]+)"`
	);
	return tag.exec(page)?.[1];
}

describe("the page's theme-color", { tags: ['small'] }, () => {
	it("is the theme's ground in light and in dark, so the browser's bar matches the page", () => {
		const [, light, dark] =
			/--m3c-surface: light-dark\((#[\da-f]+), (#[\da-f]+)\);/.exec(colours) ?? [];

		expect(light).toBeDefined();
		expect(themeColor('light')).toBe(light);
		expect(themeColor('dark')).toBe(dark);
	});
});
