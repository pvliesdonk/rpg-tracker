// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The theme, as the built page draws it (docs/design/look.md). The quality
// floor over every page and screen is #335's; these check what the theme
// itself sets.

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

test(
	'a button measures at least 44 px, and an icon-only one as wide',
	{ tag: '@large' },
	async ({ page }) => {
		await page.goto('/');
		await expect(page.getByRole('button', { name: m.menu() })).toBeVisible();
		const menuButton = await page.getByRole('button', { name: m.menu() }).boundingBox();
		await page.getByRole('button', { name: m.menu() }).click();
		await expect(page.getByRole('button', { name: m.log_out() })).toBeVisible();
		const logOut = await page.getByRole('button', { name: m.log_out() }).boundingBox();

		expect(menuButton?.height).toBeGreaterThanOrEqual(44);
		expect(menuButton?.width).toBeGreaterThanOrEqual(44);
		expect(logOut?.height).toBeGreaterThanOrEqual(44);
	}
);

test(
	'no element keeps a transition or an animation under reduced motion',
	{ tag: '@large' },
	async ({ page }) => {
		await page.emulateMedia({ reducedMotion: 'reduce' });
		await page.goto('/');
		await expect(page.getByRole('button', { name: m.menu() })).toBeVisible();

		const moving = await page.evaluate(() =>
			[...document.querySelectorAll('*')]
				.filter((element) =>
					// The element itself and the boxes CSS draws before and after it.
					[undefined, '::before', '::after'].some((pseudo) => {
						const style = getComputedStyle(element, pseudo);
						const lasts = (times: string) => times.split(',').some((time) => parseFloat(time) > 0);
						return lasts(style.transitionDuration) || style.animationName !== 'none';
					})
				)
				.map((element) => element.tagName.toLowerCase() + '.' + [...element.classList].join('.'))
		);
		expect(moving).toEqual([]);
	}
);
