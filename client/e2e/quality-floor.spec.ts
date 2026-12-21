// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The quality floor over everything the client shows, at phone width, in the
// light and the dark scheme (docs/design/look.md, The quality floor). A screen
// adds each of its states to STATES, and the checks of e2e/floor.ts run on it.

import { m } from '#lib/paraglide/messages.js';
import { expect, test, type Page } from '@playwright/test';
import {
	accessibilityProblems,
	focusWithoutRing,
	movingUnderReducedMotion,
	smallFields,
	smallTargets
} from './floor.ts';

/** Something the client shows, and how a test brings it about from a fresh page. */
interface State {
	name: string;
	reach: (page: Page) => Promise<void>;
}

async function openMenu(page: Page): Promise<void> {
	await page.getByRole('button', { name: m.menu() }).click();
	await expect(page.getByRole('button', { name: m.log_out() })).toBeVisible();
}

const STATES: State[] = [
	{
		name: "today's page",
		reach: async (page) => {
			await page.goto('/');
			await expect(page.getByRole('button', { name: m.menu() })).toBeVisible();
		}
	},
	{
		name: 'the open menu',
		reach: async (page) => {
			await page.goto('/');
			await openMenu(page);
			await expect(page.getByRole('status')).not.toBeEmpty();
		}
	},
	{
		name: 'the alert that logging out is not possible',
		reach: async (page) => {
			await page.goto('/');
			await openMenu(page);
			// The developer's fixed name has no logout (playwright.config.ts).
			await page.getByRole('button', { name: m.log_out() }).click();
			await expect(page.getByRole('alert')).toHaveText(m.log_out_not_possible());
		}
	},
	{
		name: "the sample campaign's first list",
		reach: async (page) => {
			await page.goto('/#/sample');
			await expect(page.getByRole('list', { name: 'Quests' })).toBeVisible();
		}
	},
	{
		name: 'the notice that the login has ended',
		reach: async (page) => {
			// What the server answers once a login has ended.
			await page.route('**/api/me', (route) => route.fulfill({ status: 401 }));
			await page.goto('/');
			await expect(page.getByRole('link', { name: m.login_again() })).toBeVisible();
		}
	},
	{
		name: 'the notice that someone has logged out',
		reach: async (page) => {
			// What the notebook's own login answers; the browser tests run the developer's fixed name.
			await page.route('**/api/logout', (route) => route.fulfill({ status: 204 }));
			await page.goto('/');
			await openMenu(page);
			await page.getByRole('button', { name: m.log_out() }).click();
			await expect(page.getByRole('alert')).toContainText(m.logged_out());
		}
	}
];

for (const { name, reach } of STATES) {
	for (const scheme of ['light', 'dark'] as const) {
		test(`${name} meets the quality floor in ${scheme}`, { tag: '@large' }, async ({ page }) => {
			await page.emulateMedia({ colorScheme: scheme });
			await reach(page);

			expect(await smallTargets(page), 'touch targets').toEqual([]);
			expect(await smallFields(page), 'fields').toEqual([]);
			expect(await accessibilityProblems(page), 'axe, WCAG AA').toEqual([]);
			expect(await focusWithoutRing(page), 'keyboard focus').toEqual([]);
		});
	}

	test(`${name} keeps still under reduced motion`, { tag: '@large' }, async ({ page }) => {
		await page.emulateMedia({ reducedMotion: 'reduce' });
		await reach(page);
		// Focus moving runs m3-svelte's focus animation, which a still page would not show.
		expect(await focusWithoutRing(page), 'keyboard focus').toEqual([]);

		expect(await movingUnderReducedMotion(page)).toEqual([]);
	});
}
