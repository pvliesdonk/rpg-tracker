// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { createApi, readVersion } from '#lib/api/client.ts';
import { apiBaseUrl } from '#lib/config.ts';
import type { PageLoad } from './$types';

// The answer is passed on as a promise, not awaited, so that the page shows
// at once and fills in the version when the server answers. `satisfies`
// keeps the shape of the data, which the page's props are typed from.
export const load = (({ fetch }) => ({
	version: readVersion(createApi({ baseUrl: apiBaseUrl(), fetch }))
})) satisfies PageLoad;
