// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A server that has a campaign, for tests that read one: a stand-in for the
// routes under /api/campaigns and for /api/me (docs/design/api.md). It adds every
// entity it is asked to, and knows no request again. Its answers have the
// generated types, so one that no longer matches the API's description fails
// the type check.

import type { components } from '#lib/api/generated/schema.ts';

type Schemas = components['schemas'];

/** What the server holds: the campaigns, what it gives of any of them, and who it takes everyone for. */
export interface Notebook {
	campaigns: Schemas['Campaign'][];
	lists: Schemas['List'][];
	entities: Schemas['Entity'][];
	members: Schemas['Member'][];
	user: Schemas['User'];
}

/** The positions of the reads: another one each, as when a change came in between. */
export const POSITIONS = {
	campaigns: 'position-1',
	lists: 'position-2',
	entities: 'position-3',
	members: 'position-4'
};

/**
 * A campaign with two lists in use, an archived one between them, and an entity
 * in each. The user, Zoë, is one of its two members; the other never logs in.
 */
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
		],
		members: [
			{ id: 'joost', name: 'Joost', user_id: null, archived: false },
			{ id: 'zoe', name: 'Zoë', user_id: 'user-zoe', archived: false }
		],
		user: { id: 'user-zoe', name: 'Zoë', subject: 'subject-z' }
	};
}

/** Adds an entity the way the server does, at the top as the one changed last, and answers with it. */
async function add(request: Request, notebook: Notebook): Promise<Response> {
	const { list_id, title, summary } = (await request.json()) as Schemas['EntityToAdd'];
	const entity = { id: `added-${String(notebook.entities.length)}`, list_id, title, summary };
	notebook.entities = [entity, ...notebook.entities];
	const body: Schemas['Answer_Entity_'] = { position: 'position-5', data: entity };
	return Response.json(body, { status: 201 });
}

/** The answer to a read of `path`, or `undefined` for an address that is no campaign's. */
function answerTo(path: string, notebook: Notebook): Response | undefined {
	if (path === '/api/campaigns') {
		const body: Schemas['Answer_list_Campaign__'] = {
			position: POSITIONS.campaigns,
			data: notebook.campaigns
		};
		return Response.json(body);
	}
	if (path === '/api/me') return Response.json(notebook.user);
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
	if (campaign && path.endsWith('/members')) {
		const body: Schemas['Answer_list_Member__'] = {
			position: POSITIONS.members,
			data: notebook.members
		};
		return Response.json(body);
	}
	return undefined;
}

/**
 * A `fetch` answered by a server that holds `notebook`, read at each request. An
 * entity it is asked to add goes into `notebook`, for the reads after it.
 *
 * @param notebook - What the server holds; a test may change it between requests.
 * @param instead - What answers a request first, for a refusal or another route.
 */
export function serving(
	notebook: Notebook,
	instead: (path: string, request: Request) => Response | undefined = () => undefined
): (request: Request) => Promise<Response> {
	return async (request) => {
		const path = new URL(request.url).pathname;
		const first = instead(path, request);
		if (first) return first;
		if (request.method === 'POST' && path.endsWith('/entities')) return add(request, notebook);
		const response = request.method === 'GET' ? answerTo(path, notebook) : undefined;
		return response ?? new Response(null, { status: 404 });
	};
}
