// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { entry, saltRoad, serving } from '../../tests/support/campaign.ts';
import { createApi } from './api/client.ts';
import { JournalReader } from './journal.svelte.ts';

function readerOf(fetch: (request: Request) => Promise<Response>): JournalReader {
	return new JournalReader(createApi({ baseUrl: 'http://api.test', fetch }), 'salt-road', 'inn');
}

describe('JournalReader', { tags: ['small'] }, () => {
	it("gives its entity's entries in the server's order, and none before it has read them", async () => {
		const journal = [entry(1, 'Closed.'), entry(2, 'Open again.')];
		const reader = readerOf(
			serving({ ...saltRoad(), journals: { inn: journal, ferryman: [entry(2, 'Gone.')] } })
		);
		expect(reader.entries).toBeUndefined();

		await reader.read();

		expect(reader.entries).toEqual(journal);
		expect(reader.failure).toBeUndefined();
		expect(reader.failed).toBe(false);
	});

	it('keeps what it read when a later read fails, and is over that once one succeeds', async () => {
		let down = false;
		const reader = readerOf(
			serving({ ...saltRoad(), journals: { inn: [entry(1, 'Closed.')] } }, () =>
				down ? new Response(null, { status: 503 }) : undefined
			)
		);
		await reader.read();
		down = true;

		await reader.read();

		expect(reader.entries).toHaveLength(1);
		expect(reader.failure).toMatchObject({ reason: 'status', status: 503 });
		down = false;
		const next = reader.read();
		// Why is gone at once; that it failed stays until the next answer.
		expect(reader.failure).toBeUndefined();
		expect(reader.failed).toBe(true);
		await next;
		expect(reader.failed).toBe(false);
	});

	it('keeps to the read asked for last when an earlier one answers after it', async () => {
		const held = Promise.withResolvers<undefined>();
		const now = serving({ ...saltRoad(), journals: { inn: [entry(1, 'Closed.')] } });
		const before = serving(saltRoad());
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

		expect(reader.entries).toHaveLength(1);
	});
});
