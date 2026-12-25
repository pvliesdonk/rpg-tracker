// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A server that has a campaign, for tests that read one: a stand-in for the
// routes under /api/campaigns (docs/design/api.md). Its answers have the
// generated types, so one that no longer matches the API's description fails
// the type check.

import type { components } from '#lib/api/generated/schema.ts';

type Schemas = components['schemas'];

/** What the server holds: the campaigns, and the lists and entities it gives of any of them. */
export interface Notebook {
	campaigns: Schemas['Campaign'][];
	lists: Schemas['List'][];
	entities: Schemas['Entity'][];
}

/** The positions of the three reads: another one each, as when a change came in between. */
export const POSITIONS = { campaigns: 'position-1', lists: 'position-2', entities: 'position-3' };

/** A campaign with two lists in use, an archived one between them, and an entity in each. */
export function saltRoad(): Notebook {
	return {
		campaigns: [
			{ id: 'salt-road', name: 'The Salt Road', archived: false, first_session_number: 1 }
		],
		lists: [
			{ id: 'quests', name: 'Quests', place: 1, has_checkbox: true, archived: false },
			{ id: 'rumours', name: 'Rumours', place: 2, has_checkbox: false, archived: true },
			{ id: 'places', name: 'Places', place: 3, has_checkbox: false, archived: false }
		],
		entities: [
			{ id: 'inn', list_id: 'places', title: 'The Bitter Cup', summary: 'The only inn.' },
			{ id: 'well', list_id: 'rumours', title: 'The well sings', summary: '' },
			{ id: 'ferryman', list_id: 'quests', title: 'Find the ferryman', summary: '' }
		]
	};
}

/** The answer to a request for `path`, or `undefined` for an address that is no campaign's. */
function answerTo(path: string, notebook: Notebook): Response | undefined {
	if (path === '/api/campaigns') {
		const body: Schemas['Answer_list_Campaign__'] = {
			position: POSITIONS.campaigns,
			data: notebook.campaigns
		};
		return Response.json(body);
	}
	const campaign = notebook.campaigns.find(({ id }) => path.startsWith(`/api/campaigns/${id}/`));
	if (campaign && path.endsWith('/lists')) {
		const body: Schemas['Answer_list_List__'] = {
			position: POSITIONS.lists,
			data: notebook.lists
		};
		return Response.json(body);
	}
	if (campaign && path.endsWith('/entities')) {
		const body: Schemas['Answer_list_Entity__'] = {
			position: POSITIONS.entities,
			data: notebook.entities
		};
		return Response.json(body);
	}
	return undefined;
}

/**
 * A `fetch` answered by a server that holds `notebook`, read at each request.
 *
 * @param notebook - What the server holds; a test may change it between requests.
 * @param instead - What answers a path first, for a refusal or another route.
 */
export function serving(
	notebook: Notebook,
	instead: (path: string) => Response | undefined = () => undefined
): (request: Request) => Promise<Response> {
	return (request) => {
		const path = new URL(request.url).pathname;
		const response = instead(path) ?? answerTo(path, notebook);
		return Promise.resolve(response ?? new Response(null, { status: 404 }));
	};
}
