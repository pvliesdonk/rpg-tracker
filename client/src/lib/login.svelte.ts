// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Whether this page's login has ended, as its calls to the server found out,
// and when to ask again. Kept apart from the API client, which stays free of
// Svelte and browser-only APIs. How each case looks to the page:
// docs/design/login.md, "Telling the client".

/** Read by the layout, which says so once the login has ended. */
export const login = $state({ ended: false });

/** Note that the server answered a call with 401. */
export function endLogin(): void {
	login.ended = true;
}

/**
 * Call `check` each time the document is shown again: a tab switched back
 * to, or a phone's browser brought back to the foreground. Nothing is asked
 * while the page is out of view, and there is no timer.
 *
 * @returns A function that stops listening.
 */
export function onShownAgain(document: Document, check: () => void): () => void {
	const listener = () => {
		if (document.visibilityState === 'visible') check();
	};
	document.addEventListener('visibilitychange', listener);
	return () => {
		document.removeEventListener('visibilitychange', listener);
	};
}
