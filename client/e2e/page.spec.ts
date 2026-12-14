// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import AxeBuilder from '@axe-core/playwright';
import { m } from '#lib/paraglide/messages.js';
import { expect, test } from '@playwright/test';

// What axe holds the page to: WCAG 2.2 at levels A and AA, and the earlier
// versions' rules it still counts.
const WCAG_AA = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];

test(
	"the page shows the server's version at phone width and passes the accessibility check",
	{ tag: '@large' },
	async ({ page, request }) => {
		// The server's answer, through the same proxy the page uses.
		const response = await request.get('/api/version');
		expect(response.ok()).toBe(true);
		const answer = (await response.json()) as { name: string; version: string };

		await page.goto('/');

		await expect(page.getByRole('status')).toHaveText(m.server_version(answer));
		// Nothing is wider than the phone. Measured against the emulated
		// viewport, not window.innerWidth: a phone widens its layout to fit the
		// content, and innerWidth with it.
		const pageWidth = await page.evaluate(() => document.documentElement.scrollWidth);
		expect(pageWidth).toBeLessThanOrEqual(page.viewportSize()?.width ?? 0);

		const { violations } = await new AxeBuilder({ page }).withTags(WCAG_AA).analyze();
		// Rule, help text and the elements it found, so a failure reads on its own.
		expect(
			violations.map(({ id, help, nodes }) => ({ id, help, targets: nodes.map((n) => n.target) }))
		).toEqual([]);
	}
);
