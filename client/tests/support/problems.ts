// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The server's own refusals, as a test's stand-in for the server gives them
// (docs/design/errors.md). The bodies have the generated types, so one that no
// longer matches the API's description fails the type check. No Vitest here:
// the browser tests use this module too.

import type { components } from '#lib/api/generated/schema.ts';

const notLoggedInProblem: components['schemas']['NotLoggedIn'] = {
	type: 'https://github.com/pvliesdonk/whatshisname/blob/main/docs/design/errors.md#not-logged-in',
	title: 'Not logged in',
	status: 401
};

/**
 * What the server answers under /api to a request without a live login
 * session, in parts: a browser test passes it to `route.fulfill`.
 */
export const NOT_LOGGED_IN = {
	status: notLoggedInProblem.status,
	headers: { 'Content-Type': 'application/problem+json', 'Cache-Control': 'no-store' },
	body: JSON.stringify(notLoggedInProblem)
};

/** The same answer as a `Response`, a new one each time, since a body is read once. */
export function notLoggedIn(): Response {
	const { body, ...init } = NOT_LOGGED_IN;
	return new Response(body, init);
}
