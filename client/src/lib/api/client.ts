// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The only way the client's own code reaches the server. The types come from
// generated/schema.ts, which is generated from the server's API description
// (`make api-client`), so a call that no longer matches the server fails the
// type check. This module stays free of Svelte and browser-only APIs, so that
// a native shell could use it (design section 12). How openapi-fetch answers:
// docs/design/reference/openapi-typescript-client.md.

import createClient from 'openapi-fetch';
import type { components, paths } from '#lib/api/generated/schema.ts';

export type VersionInfo = components['schemas']['VersionInfo'];
export type Person = components['schemas']['Person'];

/**
 * Why there is no usable answer: the server answered with an error status,
 * the request never reached it, or a success came back empty or not as JSON
 * (the client's own fallback page, say, when /api is not passed on). The
 * shape of a JSON answer is not checked here; the contract check keeps the
 * types and the server in step.
 */
export type Failure =
	{ reason: 'status'; status: number } | { reason: 'unreachable' } | { reason: 'unreadable' };

/** What the server answered, or why it gave no usable answer. */
export type Answer<T> = { ok: true; value: T } | ({ ok: false } & Failure);

export interface ApiOptions {
	/** Where the API is, without the /api prefix: '.' for beside the page, under its prefix. */
	baseUrl: string;
	/** The fetch to call through; SvelteKit's in a load function. */
	fetch?: (request: Request) => Promise<Response>;
}

export function createApi(options: ApiOptions) {
	return createClient<paths>(options);
}

export type Api = ReturnType<typeof createApi>;

/** Turn one openapi-fetch call into an Answer, telling its failures apart. */
async function answerOf<T>(call: Promise<{ data?: T; response: Response }>): Promise<Answer<T>> {
	try {
		const { data, response } = await call;
		if (!response.ok) return { ok: false, reason: 'status', status: response.status };
		return data === undefined ? { ok: false, reason: 'unreadable' } : { ok: true, value: data };
	} catch (error) {
		// openapi-fetch throws a SyntaxError for a success whose body is not
		// JSON; anything else thrown is the request failing on its way.
		return { ok: false, reason: error instanceof SyntaxError ? 'unreadable' : 'unreachable' };
	}
}

/** Ask the server which software is answering, and which version of it. */
export function readVersion(api: Api): Promise<Answer<VersionInfo>> {
	return answerOf(api.GET('/api/version'));
}

/** Ask the server who is logged in; a 401 means nobody is. */
export function readCurrentPerson(api: Api): Promise<Answer<Person>> {
	return answerOf(api.GET('/api/me'));
}
