// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { createApi, readVersion } from './client.ts';

const BASE = 'http://api.test';

/** A fetch that answers every request with one response, and keeps the requests it was given. */
function answering(response: () => Response) {
	const requests: Request[] = [];
	const fetch = (request: Request) => {
		requests.push(request);
		return Promise.resolve(response());
	};
	return { fetch, requests };
}

describe('readVersion', { tags: ['small'] }, () => {
	it('asks the version route at the base address', async () => {
		const server = answering(() => Response.json({ name: 'rpg-tracker', version: '1.2.3' }));

		await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(server.requests.map((request) => [request.method, request.url])).toEqual([
			['GET', 'http://api.test/api/version']
		]);
	});

	it("gives the server's answer", async () => {
		const server = answering(() => Response.json({ name: 'rpg-tracker', version: '1.2.3' }));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: true, value: { name: 'rpg-tracker', version: '1.2.3' } });
	});

	it('gives no answer when the server answers with an error', async () => {
		const server = answering(() => Response.json({ detail: 'Not Found' }, { status: 404 }));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false });
	});

	it('gives no answer when the server cannot be reached', async () => {
		const fetch = () => Promise.reject(new TypeError('fetch failed'));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch }));

		expect(answer).toEqual({ ok: false });
	});
});
