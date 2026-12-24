// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { m } from '#lib/paraglide/messages.js';
import { expect, test, type Page } from '@playwright/test';
import { NOT_LOGGED_IN } from '../tests/support/problems.ts';
import { giveEntities, servedCampaign } from './campaign.ts';

/** Opens the top bar's menu, which holds who is logged in, the version and Log out. */
async function openMenu(page: Page): Promise<void> {
	await page.getByRole('button', { name: m.menu() }).click();
}

test(
	"the notebook opens on the campaign's first list, under the campaign's name",
	{ tag: '@large' },
	async ({ page, request }) => {
		const campaign = await servedCampaign(request);

		await page.goto('/');

		await expect(page.getByRole('heading', { level: 1 })).toHaveText(campaign.name);
		await expect(page.getByRole('radio')).toHaveCount(campaign.lists.length);
		await expect(page.getByRole('radio', { name: campaign.lists[0].name })).toBeChecked();
	}
);

test(
	'a list longer than the window scrolls inside it, under the bar and the tabs',
	{ tag: '@large' },
	async ({ page, request }) => {
		const [first] = (await servedCampaign(request)).lists;
		await giveEntities(
			page,
			Array.from({ length: 30 }, (_, index) => ({
				id: `entity-${String(index)}`,
				list_id: first.id,
				title: `Entity ${String(index)}`,
				summary: 'Somebody said so.'
			}))
		);
		await page.goto('/');

		const last = page.getByText('Entity 29', { exact: true });
		await last.scrollIntoViewIfNeeded();

		await expect(last).toBeInViewport();
		await expect(page.getByRole('heading', { level: 1 })).toBeInViewport();
		expect(await page.evaluate(() => window.scrollY)).toBe(0);
	}
);

test(
	"the page shows the server's version and who is logged in, no wider than the phone",
	{ tag: '@large' },
	async ({ page, request }) => {
		// The server's answer, through the same proxy the page uses.
		const response = await request.get('/api/version');
		expect(response.ok()).toBe(true);
		const answer = (await response.json()) as { name: string; version: string };

		await page.goto('/');
		await openMenu(page);

		await expect(page.getByRole('status')).toHaveText(m.server_version(answer));
		// The developer's fixed name the server runs with (playwright.config.ts).
		await expect(page.getByText(m.me_logged_in({ name: 'browser-test' }))).toBeVisible();
		// Nothing is wider than the phone. Measured against the emulated
		// viewport, not window.innerWidth: a phone widens its layout to fit the
		// content, and innerWidth with it.
		const pageWidth = await page.evaluate(() => document.documentElement.scrollWidth);
		expect(pageWidth).toBeLessThanOrEqual(page.viewportSize()?.width ?? 0);
	}
);

// The prefix proxy started by playwright.config.ts: it answers under
// /tracker/ only, the way an operator's proxy mounts the notebook (#262).
const PREFIXED_PAGE = 'http://127.0.0.1:4791/tracker/';

test(
	"the tab icon is the notebook's own, also under a path prefix",
	{ tag: '@large' },
	async ({ page, request }) => {
		for (const base of ['/', PREFIXED_PAGE]) {
			await page.goto(base);
			// The link's address as the browser resolved it against the page.
			const href = await page
				.locator('link[rel="icon"]')
				.evaluate((link: HTMLLinkElement) => link.href);
			expect(href).toBe(new URL('favicon.svg', page.url()).href);
			const icon = await request.get(href);
			expect(icon.ok()).toBe(true);
			expect(icon.headers()['content-type']).toMatch(/^image\/svg\+xml/);
		}
	}
);

test(
	'the same build works under a path prefix and asks for nothing outside it',
	{ tag: '@large' },
	async ({ page, request }) => {
		const answer = (await (await request.get('/api/version')).json()) as {
			name: string;
			version: string;
		};
		const outside: string[] = [];
		page.on('request', (sent) => {
			if (!sent.url().startsWith(PREFIXED_PAGE)) outside.push(sent.url());
		});

		await page.goto(PREFIXED_PAGE.slice(0, -1));

		expect(page.url()).toBe(PREFIXED_PAGE);
		await openMenu(page);
		await expect(page.getByRole('status')).toHaveText(m.server_version(answer));
		await expect(page.getByText(m.me_logged_in({ name: 'browser-test' }))).toBeVisible();
		expect(outside).toEqual([PREFIXED_PAGE.slice(0, -1)]);
	}
);

test(
	'a page whose login has ended says so and offers to log in again',
	{ tag: '@large' },
	async ({ page }) => {
		// The server's answer to a call without a live login, which the fixed
		// name of the browser tests cannot produce on its own.
		await page.route('**/api/me', (route) => route.fulfill(NOT_LOGGED_IN));

		await page.goto('/');

		const notice = page.getByRole('alert');
		await expect(notice).toContainText(m.login_ended());
		await expect(notice.getByRole('link', { name: m.login_again() })).toBeVisible();
		await expect(page.getByText(m.me_unknown())).toHaveCount(0);
	}
);

test(
	'a page that cannot reach the server says so, and not that the login ended',
	{ tag: '@large' },
	async ({ page }) => {
		await page.route('**/api/**', (route) => route.abort('connectionrefused'));

		await page.goto('/');
		await openMenu(page);

		await expect(page.getByRole('status')).toHaveText(m.server_unreachable());
		const alert = page.getByRole('alert');
		await expect(alert).toContainText(m.campaign_not_read());
		await expect(alert).not.toContainText(m.login_ended());
	}
);

test(
	'after logging in again the page goes back to the place it kept',
	{ tag: '@large' },
	async ({ page, request }) => {
		const campaign = await servedCampaign(request);
		await page.goto('/');
		// Started, so that this load's own start cannot take the place first.
		await openMenu(page);
		await expect(page.getByText(m.me_logged_in({ name: 'browser-test' }))).toBeVisible();
		// What the "Log in again" link keeps before the page leaves; the only
		// route there is, with a query to tell the place from the front page.
		await page.evaluate(() => {
			sessionStorage.setItem('whatshisname.place-before-login', '#/?kept=1');
		});

		await page.reload();

		await expect(page).toHaveURL(/#\/\?kept=1$/);
		await expect(page.getByRole('heading', { level: 1 })).toHaveText(campaign.name);
		// Forgotten once used; SvelteKit keeps entries of its own beside it.
		expect(
			await page.evaluate(() => sessionStorage.getItem('whatshisname.place-before-login'))
		).toBeNull();
	}
);

test(
	'a page whose login ends while it is open says so when shown again, and names nobody',
	{ tag: '@large' },
	async ({ page }) => {
		await page.goto('/');
		await openMenu(page);
		const name = page.getByText(m.me_logged_in({ name: 'browser-test' }));
		await expect(name).toBeVisible();
		// The login ends: from now on the server says nobody is logged in.
		await page.route('**/api/me', (route) => route.fulfill(NOT_LOGGED_IN));

		// What the browser fires when the page is shown again; headless
		// Chromium keeps the page visible, so the event is sent by hand.
		await page.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));

		await expect(page.getByRole('alert')).toContainText(m.login_ended());
		await expect(name).toHaveCount(0);
	}
);

test(
	'under the developer’s fixed name the server takes the page’s logout past the forged-request defence and says it has none',
	{ tag: '@large' },
	async ({ page }) => {
		await page.goto('/');
		await openMenu(page);

		await page.getByRole('button', { name: m.log_out() }).click();

		// A 404 from the logout route, not the defence's 403: the page's header came through.
		await expect(page.getByRole('alert')).toHaveText(m.log_out_not_possible());
		await openMenu(page);
		await expect(page.getByText(m.me_logged_in({ name: 'browser-test' }))).toBeVisible();
	}
);

test(
	'someone who logs out is told so, offered to log in again, and named nowhere',
	{ tag: '@large' },
	async ({ page }) => {
		// What the notebook's own login answers; the browser tests run the developer's fixed name.
		await page.route('**/api/logout', (route) => route.fulfill({ status: 204 }));
		await page.goto('/');
		await openMenu(page);

		await page.getByRole('button', { name: m.log_out() }).click();

		await expect(page.getByRole('alert')).toContainText(m.logged_out());
		await expect(page.getByRole('link', { name: m.login_again() })).toBeVisible();
		await expect(page.getByText(m.me_logged_in({ name: 'browser-test' }))).toHaveCount(0);
		await expect(page.getByRole('button', { name: m.log_out() })).toHaveCount(0);
	}
);
