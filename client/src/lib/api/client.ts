// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The only way the client's own code reaches the server. The types come from
// generated/schema.ts, which is generated from the server's API description
// (`make api-client`), so a call that no longer matches the server fails the
// type check. This module stays free of Svelte and browser-only APIs, so that
// a native shell could use it (design section 12).

import createClient from 'openapi-fetch';
import type { components, paths } from './generated/schema.ts';

export type VersionInfo = components['schemas']['VersionInfo'];

/** What the server answered, or that it gave no usable answer. */
export type Answer<T> = { ok: true; value: T } | { ok: false };

export interface ApiOptions {
	/** Where the API is, without the /api prefix: '' for the page's own origin. */
	baseUrl: string;
	/** The fetch to call through; SvelteKit's in a load function. */
	fetch?: (request: Request) => Promise<Response>;
}

export function createApi(options: ApiOptions) {
	return createClient<paths>(options);
}

export type Api = ReturnType<typeof createApi>;

/** Ask the server which software is answering, and which version of it. */
export async function readVersion(api: Api): Promise<Answer<VersionInfo>> {
	try {
		const { data } = await api.GET('/api/version');
		return data === undefined ? { ok: false } : { ok: true, value: data };
	} catch {
		// No answer at all: the server is unreachable, or the address is wrong.
		return { ok: false };
	}
}
