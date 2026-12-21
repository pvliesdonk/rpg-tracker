// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The theme, as the built page draws it (docs/design/look.md): its ground
// and its typeface. The quality floor over everything the client shows is
// e2e/quality-floor.spec.ts.

import { m } from '#lib/paraglide/messages.js';
import { expect, test } from '@playwright/test';

// The theme's ground, --m3c-surface, light and dark (src/lib/theme/colours.css).
const GROUND = { light: 'rgb(255, 248, 246)', dark: 'rgb(26, 17, 14)' };

for (const scheme of ['light', 'dark'] as const) {
	test(
		`the page takes the theme's ground and the phone's typeface in ${scheme}`,
		{ tag: '@large' },
		async ({ page }) => {
			await page.emulateMedia({ colorScheme: scheme });
			await page.goto('/');
			await expect(page.getByRole('button', { name: m.menu() })).toBeVisible();

			const root = await page.evaluate(() => {
				const style = getComputedStyle(document.documentElement);
				return { background: style.backgroundColor, font: style.fontFamily };
			});
			expect(root.background).toBe(GROUND[scheme]);
			expect(root.font).toMatch(/^system-ui,/);
		}
	);
}
