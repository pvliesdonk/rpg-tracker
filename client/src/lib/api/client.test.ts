// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { notLoggedIn } from '../../../tests/support/problems.ts';
import { POSITIONS, saltRoad, serving } from '../../../tests/support/campaign.ts';
import {
	type User,
	createApi,
	logOut,
	readCampaigns,
	readCurrentUser,
	readEntities,
	readLists,
	readMembers,
	readVersion
} from './client.ts';

const BASE = 'http://api.test';

const zoe: User = { id: '0193e0a0-0000-7000-8000-000000000001', name: 'Zoë', subject: 'subject-z' };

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
		const server = answering(() => Response.json({ name: 'Whatshisname', version: '1.2.3' }));

		await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(server.requests.map((request) => [request.method, request.url])).toEqual([
			['GET', 'http://api.test/api/version']
		]);
	});

	it("gives the server's answer", async () => {
		const server = answering(() => Response.json({ name: 'Whatshisname', version: '1.2.3' }));

		const answer = await readVersion(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: true, value: { name: 'Whatshisname', version: '1.2.3' } });
	});

	it('names the status when the server answers with an error', async () => {
		const server = answering(() => Response.json({ title: 'Not Found' }, { status: 404 }));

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

describe('readCurrentUser', { tags: ['small'] }, () => {
	// Its failures are told apart as readVersion's are: both go through one helper.
	it('asks who is logged in at the base address and gives who that is', async () => {
		const server = answering(() => Response.json(zoe));

		const answer = await readCurrentUser(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(server.requests.map((request) => [request.method, request.url])).toEqual([
			['GET', 'http://api.test/api/me']
		]);
		expect(answer).toEqual({ ok: true, value: zoe });
	});

	it('says the login has ended when the server says nobody is logged in', async () => {
		const server = answering(notLoggedIn);

		const answer = await readCurrentUser(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false, reason: 'login-ended' });
	});
});

describe('the reads of a campaign', { tags: ['small'] }, () => {
	// Their failures are told apart as readVersion's are: all go through one helper.
	it('give what the server has, whole and in its order, with its position', async () => {
		const notebook = saltRoad();
		const api = createApi({ baseUrl: BASE, fetch: serving(notebook) });

		const answers = [
			await readCampaigns(api),
			await readLists(api, 'salt-road'),
			await readEntities(api, 'salt-road'),
			await readMembers(api, 'salt-road')
		];

		expect(answers).toEqual([
			{ ok: true, value: { position: POSITIONS.campaigns, data: notebook.campaigns } },
			{ ok: true, value: { position: POSITIONS.lists, data: notebook.lists } },
			{ ok: true, value: { position: POSITIONS.entities, data: notebook.entities } },
			{ ok: true, value: { position: POSITIONS.members, data: notebook.members } }
		]);
	});
});

describe('createApi with onLoginEnded', { tags: ['small'] }, () => {
	function counting() {
		const calls = { count: 0 };
		return { calls, onLoginEnded: () => (calls.count += 1) };
	}

	it('is told when any call finds nobody logged in', async () => {
		const { calls, onLoginEnded } = counting();
		const server = answering(notLoggedIn);
		const api = createApi({ baseUrl: BASE, fetch: server.fetch, onLoginEnded });

		const answers = [await readVersion(api), await readCurrentUser(api)];

		expect(calls.count).toBe(2);
		// Watching the answers leaves each call its own to read.
		const ended = { ok: false, reason: 'login-ended' };
		expect(answers).toEqual([ended, ended]);
	});

	it('is not told about any other answer', async () => {
		const { calls, onLoginEnded } = counting();
		const api = (status: number) =>
			createApi({
				baseUrl: BASE,
				fetch: answering(() => Response.json({}, { status })).fetch,
				onLoginEnded
			});

		for (const status of [200, 403, 500]) await readVersion(api(status));

		expect(calls.count).toBe(0);
	});

	// A proxy in front can refuse with a 401 of its own (docs/design/login.md, Telling the client).
	it.each<[string, BodyInit | null, Record<string, string>]>([
		['has no body', null, {}],
		['says its body is empty', '', { 'Content-Length': '0' }],
		['is a page', '<a href="https://auth.test">Unauthorized</a>', { 'Content-Type': 'text/html' }],
		['is JSON without members', 'null', { 'Content-Type': 'application/json' }],
		[
			'is a problem of another type',
			'{"type":"about:blank","title":"Unauthorized","status":401}',
			{ 'Content-Type': 'application/problem+json' }
		]
	])(
		'takes a 401 that %s for an error status, not for an ended login',
		async (_, body, headers) => {
			const { calls, onLoginEnded } = counting();
			const server = answering(() => new Response(body, { status: 401, headers }));

			const answer = await readCurrentUser(
				createApi({ baseUrl: BASE, fetch: server.fetch, onLoginEnded })
			);

			expect(answer).toEqual({ ok: false, reason: 'status', status: 401 });
			expect(calls.count).toBe(0);
		}
	);
});

describe('createApi', { tags: ['small'] }, () => {
	it("marks every call as the notebook's own, which the server asks of a call that changes something", async () => {
		const server = answering(() => Response.json(zoe));

		await readCurrentUser(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(server.requests.map((request) => request.headers.get('X-Requested-With'))).toEqual([
			'whatshisname'
		]);
	});
});

describe('logOut', { tags: ['small'] }, () => {
	it('asks the server to end the login session, as the page', async () => {
		const server = answering(() => new Response(null, { status: 204 }));

		const answer = await logOut(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: true, value: null });
		expect(
			server.requests.map((request) => [
				request.method,
				request.url,
				request.headers.get('X-Requested-With')
			])
		).toEqual([['POST', 'http://api.test/api/logout', 'whatshisname']]);
	});

	it('names the status when this login has no logout', async () => {
		const server = answering(() => Response.json({ detail: 'x' }, { status: 404 }));

		const answer = await logOut(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false, reason: 'status', status: 404 });
	});

	it('says the login has ended when the server says nobody is logged in', async () => {
		const server = answering(notLoggedIn);

		const answer = await logOut(createApi({ baseUrl: BASE, fetch: server.fetch }));

		expect(answer).toEqual({ ok: false, reason: 'login-ended' });
	});

	it('says the server was unreachable when the request fails', async () => {
		const fetch = () => Promise.reject(new TypeError('Failed to fetch'));

		const answer = await logOut(createApi({ baseUrl: BASE, fetch }));

		expect(answer).toEqual({ ok: false, reason: 'unreachable' });
	});
});
