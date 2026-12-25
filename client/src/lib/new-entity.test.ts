// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { savedBefore } from '../../tests/support/problems.ts';
import { createApi, type EntityToAdd } from './api/client.ts';
import { UnsavedEntity } from './new-entity.svelte.ts';

/** An API whose server gives these answers in turn, and what each request held. */
function answeringInTurn(...answers: (() => Response | Promise<Response>)[]) {
	const sent: EntityToAdd[] = [];
	const api = createApi({
		baseUrl: 'http://api.test',
		fetch: async (request) => {
			sent.push((await request.json()) as EntityToAdd);
			const answer = answers[sent.length - 1];
			if (!answer) throw new Error('one request more than the test expects');
			return answer();
		}
	});
	return { api, sent };
}

const lost = () => Promise.reject(new TypeError('connection lost'));
const mill = {
	id: 'mill',
	list_id: 'places',
	title: 'The Old Mill',
	summary: '',
	latest_session_number: null,
	journal: []
};
const added = () => Response.json({ position: 'p', data: mill }, { status: 201 });

function oldMill(): UnsavedEntity {
	const entity = new UnsavedEntity('places');
	entity.title = 'The Old Mill';
	return entity;
}

describe('an entity that is not saved yet', { tags: ['small'] }, () => {
	it('is saved with its title and list, and gives the entity the server then has', async () => {
		const { api, sent } = answeringInTurn(added);
		const entity = oldMill();

		expect(await entity.save(api, 'salt-road')).toEqual(mill);

		expect(sent).toMatchObject([{ list_id: 'places', title: 'The Old Mill', summary: '' }]);
		expect(entity.saving).toBe(false);
		expect(entity.problem).toBeUndefined();
	});

	it('sends the very same request again after a lost answer, so nothing is added twice', async () => {
		const { api, sent } = answeringInTurn(lost, added);
		const entity = oldMill();

		expect(await entity.save(api, 'salt-road')).toBeUndefined();
		expect(entity.problem).toMatchObject({ reason: 'unreachable' });
		expect(entity.title).toBe('The Old Mill');
		expect(await entity.save(api, 'salt-road')).toEqual(mill);

		expect(sent[1]).toEqual(sent[0]);
	});

	it('keeps its request_id when it is edited, until it learns that the first try was saved', async () => {
		const { api, sent } = answeringInTurn(lost, () => savedBefore(mill), added);
		const entity = oldMill();
		await entity.save(api, 'salt-road');
		entity.title = 'The Older Mill';

		await entity.save(api, 'salt-road');
		expect(entity.problem).toMatchObject({ reason: 'saved-before', saved: mill });
		await entity.save(api, 'salt-road');

		const [first, edited, another] = sent;
		expect(edited?.title).toBe('The Older Mill');
		expect(edited?.request_id).toBe(first?.request_id);
		expect(another?.request_id).not.toBe(first?.request_id);
	});

	it('is saved once when it is asked twice at a time', async () => {
		const answer = Promise.withResolvers<Response>();
		const { api, sent } = answeringInTurn(() => answer.promise);
		const entity = oldMill();

		const first = entity.save(api, 'salt-road');
		expect(entity.saving).toBe(true);
		expect(await entity.save(api, 'salt-road')).toBeUndefined();
		answer.resolve(added());

		expect(await first).toEqual(mill);
		expect(sent).toHaveLength(1);
	});

	it('has a request_id of its own', async () => {
		const { api, sent } = answeringInTurn(added, added);

		await oldMill().save(api, 'salt-road');
		await oldMill().save(api, 'salt-road');

		expect(sent[0]?.request_id).not.toBe(sent[1]?.request_id);
	});
});
