// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The main screen on the sample campaign, at #/sample, as a phone draws it
// (docs/design/look.md, Main screen).

import { m } from '#lib/paraglide/messages.js';
import { expect, test } from '@playwright/test';
import { movingUnderReducedMotion } from './floor.ts';

// What the page shows is src/routes/sample/page.svelte.test.ts's; this checks
// that the address reaches it in the built client.
test("the sample's address shows the sample's page", { tag: '@large' }, async ({ page }) => {
	await page.goto('/#/sample');

	await expect(page.getByRole('heading', { level: 1 })).toHaveText('The Salt Road');
	await expect(page.getByText(m.sample_notice())).toBeVisible();
});

test(
	'a tab shows its list, and under reduced motion its indicator does not move',
	{ tag: '@large' },
	async ({ page }) => {
		await page.emulateMedia({ reducedMotion: 'reduce' });
		await page.goto('/#/sample');
		await expect(page.getByRole('list', { name: 'Quests' })).toBeVisible();

		await page
			.locator('label')
			.filter({ has: page.getByText('Places', { exact: true }) })
			.click();

		await expect(page.getByRole('list', { name: 'Places' })).toBeVisible();
		await expect(page.getByRole('radio', { name: 'Places' })).toBeChecked();
		// At once, before the indicator's 350 ms would have run out.
		expect(await movingUnderReducedMotion(page)).toEqual([]);
	}
);

test(
	'a long title wraps within the screen, and a long summary keeps to one line',
	{ tag: '@large' },
	async ({ page }) => {
		await page.goto('/#/sample');
		const quests = page.getByRole('list', { name: 'Quests' });
		await expect(quests).toBeVisible();

		const longTitle = quests.getByText(/^Carry the salt tithe/);
		const longSummary = quests.getByText(/^Nobody has crossed the river/);
		const shortSummary = quests.getByText(/^Three miners refuse/);
		const titleBox = await longTitle.boundingBox();
		const lineBox = await shortSummary.boundingBox();
		const summaryBox = await longSummary.boundingBox();
		const sideways = await page.evaluate(
			() => document.documentElement.scrollWidth > document.documentElement.clientWidth
		);

		// The title takes more than one line; the summary is as high as one that fits.
		expect(titleBox?.height).toBeGreaterThan(1.5 * (lineBox?.height ?? 0));
		expect(summaryBox?.height).toBe(lineBox?.height);
		expect(sideways).toBe(false);
	}
);
