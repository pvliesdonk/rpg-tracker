// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { afterEach, describe, expect, it, vi } from 'vitest';
import type { PageLoad } from './$types';
import { load } from './+page.ts';

type LoadEvent = Parameters<PageLoad>[0];

describe('the page’s load function', { tags: ['small'] }, () => {
	afterEach(() => {
		vi.unstubAllEnvs();
	});

	it('asks the server at the configured address, through the fetch it is given', async () => {
		vi.stubEnv('VITE_API_BASE_URL', 'http://api.test');
		const urls: string[] = [];
		const fetch = (request: Request) => {
			urls.push(request.url);
			return Promise.resolve(Response.json({ name: 'rpg-tracker', version: '1.2.3' }));
		};

		// The load function reads nothing of its event but fetch.
		const data = load({ fetch } as unknown as LoadEvent);

		expect(await data.version).toEqual({
			ok: true,
			value: { name: 'rpg-tracker', version: '1.2.3' }
		});
		expect(urls).toEqual(['http://api.test/api/version']);
	});
});
