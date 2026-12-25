// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { entry, saltRoad, serving } from '../../tests/support/campaign.ts';
import { noSuchSession, savedBefore, sessionMovedOn } from '../../tests/support/problems.ts';
import { createApi, type AddedText, type Session, type TextToAdd } from './api/client.ts';
import { JournalReader, UnsavedText } from './journal.svelte.ts';

function readerOf(fetch: (request: Request) => Promise<Response>): JournalReader {
	return new JournalReader(createApi({ baseUrl: 'http://api.test', fetch }), 'salt-road', 'inn');
}

describe('JournalReader', { tags: ['small'] }, () => {
	it("gives its entity's entries in the server's order, and none before it has read them", async () => {
		const journal = [entry(1, 'Closed.'), entry(2, 'Open again.')];
		const reader = readerOf(
			serving({ ...saltRoad(), journals: { inn: journal, ferryman: [entry(2, 'Gone.')] } })
		);
		expect(reader.entries).toBeUndefined();

		await reader.read();

		expect(reader.entries).toEqual(journal);
		expect(reader.failure).toBeUndefined();
		expect(reader.failed).toBe(false);
	});

	it('keeps what it read when a later read fails, and is over that once one succeeds', async () => {
		let down = false;
		const reader = readerOf(
			serving({ ...saltRoad(), journals: { inn: [entry(1, 'Closed.')] } }, () =>
				down ? new Response(null, { status: 503 }) : undefined
			)
		);
		await reader.read();
		down = true;

		await reader.read();

		expect(reader.entries).toHaveLength(1);
		expect(reader.failure).toMatchObject({ reason: 'status', status: 503 });
		down = false;
		const next = reader.read();
		// Why is gone at once; that it failed stays until the next answer.
		expect(reader.failure).toBeUndefined();
		expect(reader.failed).toBe(true);
		await next;
		expect(reader.failed).toBe(false);
	});

	it('keeps to the read asked for last when an earlier one answers after it', async () => {
		const held = Promise.withResolvers<undefined>();
		const now = serving({ ...saltRoad(), journals: { inn: [entry(1, 'Closed.')] } });
		const before = serving(saltRoad());
		let calls = 0;
		const reader = readerOf(async (request) => {
			calls += 1;
			if (calls > 1) return now(request);
			await held.promise;
			return before(request);
		});
		const first = reader.read();
		await reader.read();

		held.resolve(undefined);
		await first;

		expect(reader.entries).toHaveLength(1);
	});

	it('takes the entries of an answer to a write, also over a read asked for before it', async () => {
		const held = Promise.withResolvers<undefined>();
		const before = serving(saltRoad());
		let down = true;
		const reader = readerOf(async (request) => {
			if (down) return new Response(null, { status: 503 });
			await held.promise;
			return before(request);
		});
		await reader.read();
		down = false;
		const late = reader.read();
		const written = [entry(1, 'Closed.')];

		reader.take(written);
		held.resolve(undefined);
		await late;

		expect(reader.entries).toEqual(written);
		expect(reader.failed).toBe(false);
	});
});

const third: Session = {
	id: 'third',
	number: 3,
	date: '2026-12-25',
	title: null,
	asks_from: '2026-12-26T15:00:00.000Z'
};
const inn = {
	id: 'inn',
	list_id: 'places',
	title: 'The Bitter Cup',
	summary: '',
	latest_session_number: 3,
	journal: [entry(3, 'Closed.')]
};
const added = (session_started = false) => {
	const body: AddedText = { position: 'p', data: inn, session: third, session_started };
	return Response.json(body, { status: 201 });
};
const lost = () => Promise.reject(new TypeError('connection lost'));

/** A text typed, a save of it that names session 3 unless told otherwise, and what each request held. */
function typed(text: string, ...answers: (() => Response | Promise<Response>)[]) {
	const sent: TextToAdd[] = [];
	const api = createApi({
		baseUrl: 'http://api.test',
		fetch: async (request) => {
			sent.push((await request.json()) as TextToAdd);
			const answer = answers[sent.length - 1];
			if (!answer) throw new Error('one request more than the test expects');
			return answer();
		}
	});
	const unsaved = new UnsavedText();
	unsaved.text = text;
	const save = (session: Parameters<UnsavedText['save']>[3] = into('third')) =>
		unsaved.save(api, 'salt-road', 'inn', session);
	return { unsaved, sent, save };
}

const into = (session_id: string) => () => Promise.resolve({ session_id });
const starting = () => Promise.resolve({ start: { follows: 'second', date: '2026-12-25' } });

describe('a text that is not saved yet', { tags: ['small'] }, () => {
	it('is saved as typed, leaves the field empty, and says which session it went into', async () => {
		const { unsaved, sent, save } = typed('Closed.\nAgain. ', () => added());

		expect(await save()).toMatchObject({ data: inn });

		expect(sent).toMatchObject([{ text: 'Closed.\nAgain. ', session_id: 'third' }]);
		expect(unsaved.text).toBe('');
		expect(unsaved.added).toEqual({ session: 3, wasThere: false });
		expect(unsaved.saving).toBe(false);
	});

	it.each([
		['this start made', true, false],
		['someone else had started', false, true]
	])('tells a session %s from the other', async (_, started, wasThere) => {
		const { unsaved, save } = typed('Closed.', () => added(started));

		await save(starting);

		expect(unsaved.added).toEqual({ session: 3, wasThere });
	});

	it('sends the very same request again after a lost answer, whatever session a new one would name', async () => {
		const { unsaved, sent, save } = typed('Closed.', lost, () => added());

		expect(await save(starting)).toBeUndefined();
		expect(unsaved.problem).toMatchObject({ reason: 'unreachable' });
		expect([unsaved.text, unsaved.repeats]).toEqual(['Closed.', true]);
		await save(into('fourth'));

		expect(sent[1]).toEqual(sent[0]);
		expect(unsaved.repeats).toBe(false);
	});

	it('keeps its request_id when it is edited, until it learns that the first try was saved', async () => {
		const { unsaved, sent, save } = typed(
			'Closed.',
			lost,
			() => savedBefore(inn),
			() => added()
		);
		await save();
		unsaved.text = 'Closed for good.';
		expect(unsaved.repeats).toBe(false);

		await save(into('fourth'));
		expect(unsaved.problem).toMatchObject({ reason: 'saved-before', saved: inn });
		expect(unsaved.text).toBe('Closed for good.');
		await save(into('fourth'));

		const [first, edited, another] = sent;
		expect(edited).toEqual({
			request_id: first?.request_id,
			text: 'Closed for good.',
			session_id: 'fourth'
		});
		expect(another?.request_id).not.toBe(first?.request_id);
	});

	it('gives the next text another request_id', async () => {
		const { unsaved, sent, save } = typed(
			'Closed.',
			() => added(),
			() => added()
		);
		await save();
		unsaved.text = 'Closed.';

		await save();

		expect(sent[1]?.request_id).not.toBe(sent[0]?.request_id);
	});

	it.each([
		['the campaign has moved on', () => sessionMovedOn(third), 'session-moved-on'],
		['its session is not there', noSuchSession, 'no-such-session']
	])('names another session with the same request_id once %s', async (_, refusal, reason) => {
		const { unsaved, sent, save } = typed('Closed.', refusal, () => added());
		await save(starting);
		expect(unsaved.problem).toMatchObject({ reason });
		expect(unsaved.repeats).toBe(false);

		await save(into('third'));

		expect(sent[1]).toEqual({
			request_id: sent[0]?.request_id,
			text: 'Closed.',
			session_id: 'third'
		});
	});

	it('is not sent while the user has yet to say which session it goes into', async () => {
		const { unsaved, sent, save } = typed('Closed.');

		expect(await save(() => Promise.resolve(undefined))).toBeUndefined();

		expect(sent).toEqual([]);
		expect(unsaved.problem).toEqual({ reason: 'which-session' });
		expect([unsaved.text, unsaved.saving]).toEqual(['Closed.', false]);
	});

	it.each([
		['after it stays', 'Closed. \n\nAnd dark.', 'And dark.'],
		['in it keeps all of it', 'Closed again.', 'Closed again.']
	])('is saved once when asked twice, and what is typed meanwhile %s', async (_, now, left) => {
		const answer = Promise.withResolvers<Response>();
		const { unsaved, sent, save } = typed('Closed.', () => answer.promise);
		const first = save();
		expect(unsaved.saving).toBe(true);
		expect(await save()).toBeUndefined();

		unsaved.text = now;
		answer.resolve(added());
		await first;

		expect(sent).toHaveLength(1);
		expect(unsaved.text).toBe(left);
	});
});
