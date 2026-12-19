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
 * Why there is no usable answer: the login has ended (the server answered
 * 401, which it does for a missing or ended login and never redirects), the
 * server answered with another error status, the request never reached it,
 * or a success came back empty or not as JSON (the client's own fallback
 * page, say, when /api is not passed on). The shape of a JSON answer is not
 * checked here; the contract check keeps the types and the server in step.
 */
export type Failure =
	| { reason: 'login-ended' }
	| { reason: 'status'; status: number }
	| { reason: 'unreachable' }
	| { reason: 'unreadable' };

/** What the server answered, or why it gave no usable answer. */
export type Answer<T> = { ok: true; value: T } | ({ ok: false } & Failure);

export interface ApiOptions {
	/** Where the API is, without the /api prefix: '.' for beside the page, under its prefix. */
	baseUrl: string;
	/** The fetch to call through; SvelteKit's in a load function. */
	fetch?: (request: Request) => Promise<Response>;
	/** Called whenever the server answers 401: the login has ended. */
	onLoginEnded?: () => void;
}

/** The server's answer to a request without a live login. */
const LOGIN_ENDED = 401;

/**
 * Marks a call as the notebook's own. The server refuses a call that may
 * change something without it, since a page on another site cannot add it
 * (docs/design/login.md, Forged requests).
 */
const FROM_PAGE = { 'X-Requested-With': 'rpg-tracker' };

export function createApi({ onLoginEnded, ...options }: ApiOptions) {
	const client = createClient<paths>({ ...options, headers: FROM_PAGE });
	if (onLoginEnded) {
		// openapi-fetch runs onResponse for every answer, whatever its status,
		// so every call made through this client is watched in one place.
		client.use({
			onResponse({ response }) {
				if (response.status === LOGIN_ENDED) onLoginEnded();
				return undefined;
			}
		});
	}
	return client;
}

export type Api = ReturnType<typeof createApi>;

/** Why an answer is a failure, by its status; `undefined` for a success. */
function failureOf(response: Response): Failure | undefined {
	if (response.status === LOGIN_ENDED) return { reason: 'login-ended' };
	if (!response.ok) return { reason: 'status', status: response.status };
	return undefined;
}

/** Turn one openapi-fetch call into an Answer, telling its failures apart. */
async function answerOf<T>(call: Promise<{ data?: T; response: Response }>): Promise<Answer<T>> {
	try {
		const { data, response } = await call;
		const failure = failureOf(response);
		if (failure) return { ok: false, ...failure };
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

/** Ask the server who is logged in; a 401 means the login has ended. */
export function readCurrentPerson(api: Api): Promise<Answer<Person>> {
	return answerOf(api.GET('/api/me'));
}

/**
 * Ask the server to end this person's session; the login service's own
 * session stays. A 404 means this login has no logout (the proxy's, or a
 * developer's fixed name). The answer has no body, so success is `null`.
 */
export async function logOut(api: Api): Promise<Answer<null>> {
	try {
		const { response } = await api.POST('/api/logout');
		const failure = failureOf(response);
		return failure ? { ok: false, ...failure } : { ok: true, value: null };
	} catch {
		return { ok: false, reason: 'unreachable' };
	}
}
