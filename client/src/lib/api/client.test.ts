// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { createApi, readCurrentPerson, readVersion } from './client.ts';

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

	it('names the status when the server answers with an error', async () => {
		const server = answering(() => Response.json({ detail: 'Not Found' }, { status: 404 }));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false, reason: 'status', status: 404 });
	});

	it('names the status of an error whose body is not JSON', async () => {
		const server = answering(() => new Response('Bad Gateway', { status: 502 }));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false, reason: 'status', status: 502 });
	});

	it('says the server could not be reached when the request fails', async () => {
		const fetch = () => Promise.reject(new TypeError('fetch failed'));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch }));

		expect(answer).toEqual({ ok: false, reason: 'unreachable' });
	});

	it('says the answer was unreadable when a success is not JSON', async () => {
		// What the page gets when /api reaches the client's own fallback page.
		const server = answering(() => new Response('<!doctype html>', { status: 200 }));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false, reason: 'unreadable' });
	});

	it('says the answer was unreadable when a success is empty', async () => {
		const server = answering(() => new Response(null, { status: 204 }));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false, reason: 'unreadable' });
	});
});

describe('readCurrentPerson', { tags: ['small'] }, () => {
	// Its failures are told apart as readVersion's are: both go through one helper.
	it('asks who is logged in at the base address and gives the name', async () => {
		const server = answering(() => Response.json({ name: 'Zoë' }));

		const answer = await readCurrentPerson(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(server.requests.map((request) => [request.method, request.url])).toEqual([
			['GET', 'http://api.test/api/me']
		]);
		expect(answer).toEqual({ ok: true, value: { name: 'Zoë' } });
	});

	it('names the 401 the server answers when nobody is logged in', async () => {
		const server = answering(() => Response.json({ detail: 'Not logged in' }, { status: 401 }));

		const answer = await readCurrentPerson(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false, reason: 'status', status: 401 });
	});
});
