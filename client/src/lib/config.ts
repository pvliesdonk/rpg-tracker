// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Settings read when the client is built. The API's base address is one, so
// that the client does not assume the API is at its own origin (design
// section 12): a native shell, for one, serves the page from elsewhere.

/** Where the API is: VITE_API_BASE_URL at build time, or the page's own origin. */
export function apiBaseUrl(): string {
	return import.meta.env.VITE_API_BASE_URL ?? '';
}
