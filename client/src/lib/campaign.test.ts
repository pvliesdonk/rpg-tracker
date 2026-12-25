// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { POSITIONS, saltRoad, serving, type Notebook } from '../../tests/support/campaign.ts';
import { createApi } from './api/client.ts';
import { CampaignReader } from './campaign.svelte.ts';

function readerOf(fetch: (request: Request) => Promise<Response>): CampaignReader {
	return new CampaignReader(createApi({ baseUrl: 'http://api.test', fetch }));
}

describe('CampaignReader', { tags: ['small'] }, () => {
	it('gives the campaign with its lists and entities as the server orders them, each with its position', async () => {
		const notebook = saltRoad();
		const reader = readerOf(serving(notebook));

		await reader.read();

		expect(reader.content?.campaign).toEqual(notebook.campaigns[0]);
		expect(reader.content?.lists.position).toBe(POSITIONS.lists);
		expect(reader.content?.entities).toEqual({
			position: POSITIONS.entities,
			data: notebook.entities
		});
		expect(reader.failure).toBeUndefined();
	});

	it('leaves archived lists out', async () => {
		const reader = readerOf(serving(saltRoad()));

		await reader.read();

		expect(reader.content?.lists.data.map((list) => list.name)).toEqual(['Quests', 'Places']);
	});

	it("gives the user, and the member of the campaign's that is linked to them", async () => {
		const notebook = saltRoad();
		const reader = readerOf(serving(notebook));

		await reader.read();

		expect(reader.content?.user).toEqual(notebook.user);
		expect(reader.content?.member?.name).toBe('Zoë');
	});

	it.each<[string, Notebook['members']]>([
		['the roster is empty', []],
		[
			'no member is linked to the user',
			[
				{ id: 'joost', name: 'Joost', user_id: null, archived: false },
				{ id: 'sanne', name: 'Sanne', user_id: 'user-sanne', archived: false }
			]
		],
		[
			// As the server's require_member has it (src/whatshisname/api/campaigns.py).
			"the user's member is archived",
			[{ id: 'zoe', name: 'Zoë', user_id: 'user-zoe', archived: true }]
		]
	])('gives the user without a member when %s', async (_, members) => {
		const reader = readerOf(serving({ ...saltRoad(), members }));

		await reader.read();

		expect(reader.content?.user.subject).toBe('subject-z');
		expect(reader.content?.member).toBeUndefined();
	});

	it.each([
		'/api/campaigns',
		'/api/campaigns/salt-road/lists',
		'/api/campaigns/salt-road/entities',
		'/api/campaigns/salt-road/members',
		'/api/me'
	])('says why when %s cannot be read, and gives nothing', async (refused) => {
		const reader = readerOf(
			serving(saltRoad(), (path) =>
				path === refused ? new Response(null, { status: 503 }) : undefined
			)
		);

		await reader.read();

		expect(reader.failure).toMatchObject({ reason: 'status', status: 503 });
		expect(reader.content).toBeUndefined();
	});

	it('takes an answer without a campaign for one it cannot read', async () => {
		const reader = readerOf(serving({ ...saltRoad(), campaigns: [] }));

		await reader.read();

		expect(reader.failure).toMatchObject({ reason: 'unreadable' });
	});

	it('forgets a failure when it reads again, and gives what is there by then', async () => {
		let down = true;
		const notebook = saltRoad();
		const reader = readerOf(
			serving(notebook, () => (down ? new Response(null, { status: 503 }) : undefined))
		);
		await reader.read();
		down = false;

		const reading = reader.read();
		expect(reader.failure).toBeUndefined();
		// Known to have failed until a read succeeds.
		expect(reader.failed).toBe(true);
		await reading;
		expect(reader.failed).toBe(false);

		expect(reader.content?.campaign.name).toBe('The Salt Road');
	});

	it('keeps to the read asked for last when an earlier one answers after it', async () => {
		const held = Promise.withResolvers<undefined>();
		const now = serving(saltRoad());
		const before = serving({ ...saltRoad(), campaigns: [] });
		let calls = 0;
		const reader = readerOf(async (request) => {
			calls += 1;
			if (calls > 1) return now(request);
			await held.promise;
			return before(request);
		});
		const first = reader.read();
		await reader.read();

		held.resolve(undefined);
		await first;

		expect(reader.content?.campaign.name).toBe('The Salt Road');
		expect(reader.failure).toBeUndefined();
	});

	it('is reading until the read asked for last has ended, also when that fails', async () => {
		const last = Promise.withResolvers<undefined>();
		let reads = 0;
		const reader = readerOf(async () => {
			reads += 1;
			if (reads > 1) await last.promise;
			return new Response(null, { status: 503 });
		});
		expect(reader.reading).toBe(false);
		const first = reader.read();
		const second = reader.read();

		await first;
		expect(reader.reading).toBe(true);

		last.resolve(undefined);
		await second;
		expect(reader.reading).toBe(false);
	});

	it('keeps what it read when a later read fails', async () => {
		let down = false;
		const reader = readerOf(
			serving(saltRoad(), () => (down ? new Response(null, { status: 503 }) : undefined))
		);
		await reader.read();
		down = true;

		await reader.read();

		expect(reader.content?.campaign.name).toBe('The Salt Road');
		expect(reader.failure).toMatchObject({ reason: 'status', status: 503 });
	});
});
