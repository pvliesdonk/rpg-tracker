// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The main screen on the sample campaign, at #/sample, as a phone draws it
// (docs/design/look.md, Main screen).

import { m } from '#lib/paraglide/messages.js';
import { expect, test } from '@playwright/test';

test(
	"the sample's address shows the campaign's name, says it is a sample, and shows the first list",
	{ tag: '@large' },
	async ({ page }) => {
		await page.goto('/#/sample');

		await expect(page.getByRole('heading', { level: 1 })).toHaveText('The Salt Road');
		await expect(page.getByText(m.sample_notice())).toBeVisible();
		await expect(page.getByRole('list', { name: 'Quests' }).getByRole('listitem')).toHaveCount(3);
		await expect(page.getByRole('button', { name: m.menu() })).toHaveCount(0);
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
