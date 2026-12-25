// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it, vi } from 'vitest';
import { noSuchSession, savedBefore, sessionMovedOn } from '../../tests/support/problems.ts';
import { createApi, type EntityToAdd } from './api/client.ts';
import { UnsavedEntity } from './new-entity.svelte.ts';

const session13 = {
	id: 'session-13',
	number: 13,
	date: '2026-12-19',
	title: null,
	asks_from: '2026-12-20T16:00:00.000Z'
};
const inSession13 = () => Promise.resolve({ session_id: session13.id });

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
/** The answer to the mill being added, without a first entry or with one in session 13. */
const added = (session: typeof session13 | null = null, started = false) =>
	Response.json({ position: 'p', data: mill, session, session_started: started }, { status: 201 });
const saved = { entity: mill, session: null, wasThere: false };

function oldMill(): UnsavedEntity {
	const entity = new UnsavedEntity('places');
	entity.title = 'The Old Mill';
	return entity;
}

describe('an entity that is not saved yet', { tags: ['small'] }, () => {
	it('is saved with its title and list, and gives the entity the server then has', async () => {
		const { api, sent } = answeringInTurn(() => added());
		const entity = oldMill();

		expect(await entity.save(api, 'salt-road', inSession13)).toEqual(saved);

		expect(sent).toMatchObject([{ list_id: 'places', title: 'The Old Mill', summary: '' }]);
		// Null is refused, and so is a blank one.
		expect(sent[0]).not.toHaveProperty('first_entry');
		expect(entity.saving).toBe(false);
		expect(entity.problem).toBeUndefined();
	});

	it('sends the very same request again after a lost answer, so nothing is added twice', async () => {
		const { api, sent } = answeringInTurn(lost, () => added());
		const entity = oldMill();

		expect(await entity.save(api, 'salt-road', inSession13)).toBeUndefined();
		expect(entity.problem).toMatchObject({ reason: 'unreachable' });
		expect(entity.title).toBe('The Old Mill');
		expect(await entity.save(api, 'salt-road', inSession13)).toEqual(saved);

		expect(sent[1]).toEqual(sent[0]);
	});

	it('keeps its request_id when it is edited, until it learns that the first try was saved', async () => {
		const { api, sent } = answeringInTurn(
			lost,
			() => savedBefore(mill),
			() => added()
		);
		const entity = oldMill();
		await entity.save(api, 'salt-road', inSession13);
		entity.title = 'The Older Mill';

		await entity.save(api, 'salt-road', inSession13);
		expect(entity.problem).toMatchObject({ reason: 'saved-before', saved: mill });
		await entity.save(api, 'salt-road', inSession13);

		const [first, edited, another] = sent;
		expect(edited?.title).toBe('The Older Mill');
		expect(edited?.request_id).toBe(first?.request_id);
		expect(another?.request_id).not.toBe(first?.request_id);
	});

	it('is saved once when it is asked twice at a time', async () => {
		const answer = Promise.withResolvers<Response>();
		const { api, sent } = answeringInTurn(() => answer.promise);
		const entity = oldMill();

		const first = entity.save(api, 'salt-road', inSession13);
		expect(entity.saving).toBe(true);
		expect(await entity.save(api, 'salt-road', inSession13)).toBeUndefined();
		answer.resolve(added());

		expect(await first).toEqual(saved);
		expect(sent).toHaveLength(1);
	});

	it('has a request_id of its own', async () => {
		const { api, sent } = answeringInTurn(
			() => added(),
			() => added()
		);

		await oldMill().save(api, 'salt-road', inSession13);
		await oldMill().save(api, 'salt-road', inSession13);

		expect(sent[0]?.request_id).not.toBe(sent[1]?.request_id);
	});

	describe('with a first entry', () => {
		function withEntry(): UnsavedEntity {
			const entity = oldMill();
			entity.entry = 'Empty.\nSince the flood.';
			return entity;
		}
		const asking = () => vi.fn(inSession13);

		it('sends the entry as it is typed, for the session it is told, and says where it went', async () => {
			const { api, sent } = answeringInTurn(() => added(session13));

			expect(await withEntry().save(api, 'salt-road', inSession13)).toEqual({
				entity: mill,
				session: session13,
				wasThere: false
			});

			expect(sent[0]?.first_entry).toEqual({
				text: 'Empty.\nSince the flood.',
				session_id: 'session-13'
			});
		});

		it('leaves out a blank one, and asks for no session then', async () => {
			const { api, sent } = answeringInTurn(() => added());
			const entity = withEntry();
			entity.entry = ' \n';
			const session = asking();

			await entity.save(api, 'salt-road', session);

			expect(sent[0]).not.toHaveProperty('first_entry');
			expect(session).not.toHaveBeenCalled();
		});

		it.each([
			['had been started already', false, true],
			['was started with it', true, false]
		])('says whether the session it was to start %s', async (_, started, wasThere) => {
			const { api } = answeringInTurn(() => added(session13, started));
			const start = { start: { follows: 'session-12', date: '2026-12-19' } };

			expect(await withEntry().save(api, 'salt-road', () => Promise.resolve(start))).toMatchObject({
				wasThere
			});
		});

		it('sends nothing while nobody has said which session it is for, and keeps the text', async () => {
			const { api, sent } = answeringInTurn();
			const entity = withEntry();

			expect(await entity.save(api, 'salt-road', () => Promise.resolve(undefined))).toBeUndefined();

			expect(sent).toEqual([]);
			expect(entity.problem).toEqual({ reason: 'which-session' });
			expect(entity.saving).toBe(false);
			expect(entity.entry).toBe('Empty.\nSince the flood.');
		});

		it('sends the same session again after a lost answer, without asking for it', async () => {
			const { api, sent } = answeringInTurn(lost, () => added(session13));
			const entity = withEntry();
			const session = asking();

			await entity.save(api, 'salt-road', session);
			expect(entity.sentFor).toMatchObject({ session_id: 'session-13' });
			await entity.save(api, 'salt-road', session);

			expect(session).toHaveBeenCalledOnce();
			expect(sent[1]).toEqual(sent[0]);
		});

		it.each<[string, (entity: UnsavedEntity) => void]>([
			['the title', (entity) => (entity.title = 'The Older Mill')],
			['the list', (entity) => (entity.list = 'quests')],
			['the first entry', (entity) => (entity.entry = 'Empty.')]
		])(
			'asks for the session again once %s is edited, under the same request_id',
			async (_, edit) => {
				const { api, sent } = answeringInTurn(lost, () => added(session13));
				const entity = withEntry();
				const session = asking();
				await entity.save(api, 'salt-road', session);

				edit(entity);
				expect(entity.sentFor).toBeUndefined();
				await entity.save(api, 'salt-road', session);

				expect(session).toHaveBeenCalledTimes(2);
				expect(sent[1]?.request_id).toBe(sent[0]?.request_id);
			}
		);

		it.each([
			['the campaign has moved on', () => sessionMovedOn(session13)],
			['its session is gone', noSuchSession]
		])('asks for the session again when %s, under the same request_id', async (_, refusal) => {
			const { api, sent } = answeringInTurn(refusal, () => added(session13));
			const entity = withEntry();
			const session = asking();
			await entity.save(api, 'salt-road', session);

			expect(entity.sentFor).toBeUndefined();
			await entity.save(api, 'salt-road', session);

			expect(session).toHaveBeenCalledTimes(2);
			expect(sent[1]?.request_id).toBe(sent[0]?.request_id);
		});
	});
});
