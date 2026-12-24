// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The campaign on the front page, for the browser tests. The campaign and its
// lists are the real server's; its entities can be given by the test, because
// the user the tests run as has no member and so adds none, and because every
// test shares one database, in which an entity one adds shows in the others.

import type { APIRequestContext, Page } from '@playwright/test';
import type { components } from '#lib/api/generated/schema.ts';

type Schemas = components['schemas'];

/** The campaign the server made at its start, with its lists in order. */
export interface ServedCampaign {
	id: string;
	name: string;
	/** Never empty: the server makes the first campaign with its lists. */
	lists: [Schemas['List'], ...Schemas['List'][]];
}

/** Asks the server for its campaign and the lists in it. */
export async function servedCampaign(request: APIRequestContext): Promise<ServedCampaign> {
	const campaigns = (await (
		await request.get('/api/campaigns')
	).json()) as Schemas['Answer_list_Campaign__'];
	const campaign = campaigns.data[0];
	if (!campaign) throw new Error('the server has no campaign');
	const lists = (await (
		await request.get(`/api/campaigns/${campaign.id}/lists`)
	).json()) as Schemas['Answer_list_List__'];
	const [first, ...rest] = lists.data;
	if (!first) throw new Error('the campaign has no lists');
	return { id: campaign.id, name: campaign.name, lists: [first, ...rest] };
}

/** Answers this page's read of the campaign's entities with these, in this order. */
export async function giveEntities(
	page: Page,
	entities: readonly Schemas['Entity'][]
): Promise<void> {
	const json: Schemas['Answer_list_Entity__'] = { position: 'a-position', data: [...entities] };
	await page.route('**/api/campaigns/*/entities', (route) => route.fulfill({ json }));
}

/** Answers this page's read of the campaign's lists with these, in this order. */
export async function giveLists(page: Page, lists: readonly Schemas['List'][]): Promise<void> {
	const json: Schemas['Answer_list_List__'] = { position: 'a-position', data: [...lists] };
	await page.route('**/api/campaigns/*/lists', (route) => route.fulfill({ json }));
}

/**
 * Answers this page's read of the campaign's members with these: none makes the
 * user one without a member, whatever the tests' server has.
 */
export async function giveMembers(
	page: Page,
	members: readonly Schemas['Member'][]
): Promise<void> {
	const json: Schemas['Answer_list_Member__'] = { position: 'a-position', data: [...members] };
	await page.route('**/api/campaigns/*/members', (route) => route.fulfill({ json }));
}

/** Who the server takes this page's user for. */
export async function servedUser(request: APIRequestContext): Promise<Schemas['User']> {
	return (await (await request.get('/api/me')).json()) as Schemas['User'];
}

/**
 * Tells the page that it is shown again, as when the user returns to it. Sent
 * by hand: a headless browser keeps the page visible.
 */
export async function returnToPage(page: Page): Promise<void> {
	await page.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
}
