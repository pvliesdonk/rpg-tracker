// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// What is kept of a correction of an entity. What holds for every kept text is in
// kept-texts.test.ts; here is what a correction has besides.

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { correct, saltRoad, serving, type Notebook } from '../../tests/support/campaign.ts';
import { FakeWindow, refused } from '../../tests/support/storage.ts';
import { createApi } from './api/client.ts';
import type { UnsavedCorrection } from './correction.svelte.ts';
import { KeptCorrections } from './kept-texts.svelte.ts';

const NOW = new Date('2026-12-25T20:00:00Z');
const KEY = 'whatshisname.correction.user-zoe.inn';
const place = { user: 'user-zoe', entity: 'inn', title: 'The Bitter Cup' };
/** As the server gives it: 24 bytes in base64 for addresses, of which this has both signs that plain base64 has not. */
const POSITION = 'Af-_BAUGBwgJCgsMDQ4PAAAAAAAAAAAH';
const start = { position: 'position-3', title: 'The Bitter Cup', summary: 'The only inn.' };

/** A page loaded now, on what the browser keeps: Node's own in-memory sessionStorage. */
const loaded = (from: () => Storage = () => sessionStorage) => new KeptCorrections(from);
/** What Zoë finds as she chooses Edit in the inn's panel. */
function open(page: KeptCorrections): UnsavedCorrection {
	const correction = page.of(place);
	correction.begin(start);
	return correction;
}
const wordsOf = ({ title, summary }: UnsavedCorrection) => [title, summary];

/** What a page needs to save the inn's correction in this notebook, whose answers can be held back or lost. */
function server(
	notebook: Notebook,
	answers: (answer: Response) => Promise<Response> = (a) => Promise.resolve(a)
) {
	const serve = serving(notebook);
	const sent: unknown[] = [];
	const api = createApi({
		baseUrl: 'http://api.test',
		fetch: async (request) => {
			if (request.method === 'GET') return serve(request);
			sent.push(await request.clone().json());
			return answers(await serve(request));
		}
	});
	return {
		sent,
		save: (correction: UnsavedCorrection) => correction.save(api, 'salt-road', 'inn')
	};
}
const lost = () => Promise.reject(new TypeError('connection lost'));
const titleIn = ({ entities }: Notebook) => entities.find(({ id }) => id === 'inn')?.title;

describe('KeptCorrections', { tags: ['small'] }, () => {
	beforeEach(() => {
		vi.useFakeTimers({ now: NOW, toFake: ['Date'] });
		sessionStorage.clear();
	});
	afterEach(() => {
		vi.useRealTimers();
		sessionStorage.clear();
	});

	it('gives a page loaded later both fields, a title that was emptied too, and nobody else', () => {
		const correction = open(loaded());
		correction.summary = 'Burned down.';
		correction.title = '';

		const page = loaded();
		page.refresh('user-zoe');

		expect(wordsOf(open(page))).toEqual(['', 'Burned down.']);
		expect(page.waitingOf('user-zoe')).toMatchObject([{ entity: 'inn', title: 'The Bitter Cup' }]);
		expect(page.of({ ...place, user: 'user-joost' }).isBlank).toBe(true);
	});

	it('goes on from what the user started from, whatever is read since', async () => {
		const notebook = saltRoad();
		open(loaded()).title = 'The Bitter Mug';
		correct(notebook, 'inn', { title: 'The Better Cup' });

		const correction = loaded().of(place);
		correction.begin({ ...start, position: 'position-3-after-1', title: 'The Better Cup' });
		await server(notebook).save(correction);

		expect(titleIn(notebook)).toBe('The Better Cup');
		// Also after a reload, and what the user chose then after another one.
		const later = loaded().of(place);
		expect(later.choice?.theirs).toEqual({ title: 'The Better Cup' });
		expect([later.tried, later.retries]).toEqual([false, false]);
		later.choose('mine');
		await server(notebook).save(loaded().of(place));
		expect(titleIn(notebook)).toBe('The Bitter Mug');
	});

	it.each([
		[
			'is taken back',
			(correction: UnsavedCorrection) => {
				correction.title = start.title;
				return Promise.resolve();
			}
		],
		[
			'is thrown away',
			(correction: UnsavedCorrection) => {
				correction.discard();
				return Promise.resolve();
			}
		],
		[
			'is saved',
			async (correction: UnsavedCorrection) => {
				await server(saltRoad()).save(correction);
			}
		]
	])('leaves nothing of one that %s', async (_, end) => {
		const page = loaded();
		const correction = open(page);
		correction.title = 'The Bitter Mug';
		expect(correction.kept).toBe(true);

		await end(correction);

		expect(sessionStorage).toHaveLength(0);
		expect(page.waitingOf('user-zoe')).toEqual([]);
		expect(correction.kept).toBeUndefined();
	});

	it("knows after a reload that came before the answer what is the user's own", async () => {
		const notebook = saltRoad();
		const first = server(notebook, () => new Promise(() => undefined));
		const correction = open(loaded());
		correction.title = 'The Bitter Mug';
		void first.save(correction);
		await vi.waitFor(() => {
			expect(titleIn(notebook)).toBe('The Bitter Mug');
		});

		const later = loaded().of(place);
		expect([later.tried, later.retries]).toEqual([true, true]);
		later.title = 'The Bitter Jug';
		await server(notebook).save(later);

		expect(titleIn(notebook)).toBe('The Bitter Jug');
	});

	it('sends nothing as someone else, and counts nothing as sent', async () => {
		const notebook = saltRoad();
		notebook.user = { ...notebook.user, id: 'user-joost' };
		const { sent, save } = server(notebook);
		const page = loaded();
		const correction = open(page);
		correction.title = 'The Bitter Mug';

		await save(correction);

		expect(sent).toEqual([]);
		expect(correction.problem).toEqual({ ok: false, reason: 'another-user' });
		expect([correction.retries, correction.mayHaveArrived]).toEqual([false, false]);
		// Until its user is back.
		page.refresh('user-zoe');
		expect(correction.problem).toBeUndefined();
	});

	it('goes on for as long as the page lasts when the browser refuses', async () => {
		const notebook = saltRoad();
		const correction = open(loaded(refused));

		correction.title = 'The Bitter Mug';

		expect(correction.kept).toBe(false);
		expect(await server(notebook).save(correction)).toBeDefined();
	});

	describe('in two tabs', () => {
		/** Two tabs with the inn's correction open, this one told by `hear` of what the browser has now. */
		function tabs() {
			const [here, there, window] = [loaded(), loaded(), new FakeWindow()];
			here.followTabs(window as unknown as Window);
			const hear = () => {
				window.tell(KEY, sessionStorage.getItem(KEY));
			};
			return { here: open(here), there: open(there), window, hear };
		}

		it('follows what is typed there, and that it was saved', async () => {
			const { here, there, hear } = tabs();
			there.title = 'The Bitter Mug';
			hear();
			expect(here.title).toBe('The Bitter Mug');

			await server(saltRoad()).save(there);
			hear();

			expect(here.isBlank).toBe(true);
		});

		it('leaves the fields alone that someone types in here, and sends nothing that was typed over there', async () => {
			const { here, there, window, hear } = tabs();
			here.title = 'The Bitter Mug';
			window.focused = true;
			there.title = 'The Bitter Jug';
			hear();
			expect(here.title).toBe('The Bitter Mug');
			const { sent, save } = server(saltRoad());

			await save(here);

			expect(sent).toEqual([]);
			expect(here.title).toBe('The Bitter Jug');
		});

		it.each([
			['before this one hears of it', () => undefined],
			['and this one hears of it', (hear: () => void) => hear]
		])(
			'counts what is typed there as never tried while this one asked who is logged in, %s',
			async (_, listen) => {
				const { here, there, hear } = tabs();
				here.title = 'The Bitter Mug';
				const { sent, save } = server(saltRoad());

				const saving = save(here);
				there.title = 'The Bitter Jug';
				listen(hear)?.();

				expect(await saving).toBeUndefined();
				expect(sent).toEqual([]);
				expect(here.title).toBe('The Bitter Jug');
				expect([here.tried, here.retries]).toEqual([false, false]);
			}
		);

		it('still counts it as tried when that tab says so, or an earlier try may have arrived', async () => {
			const notebook = saltRoad();
			const { here, there } = tabs();
			here.title = 'The Bitter Mug';
			const { save } = server(notebook);

			const saving = save(here);
			// Loaded meanwhile, so it knows of the try.
			loaded().of(place).title = 'The Bitter Jug';
			await saving;
			expect(here.tried).toBe(true);

			here.discard();
			here.title = 'The Bitter Mug';
			await server(notebook, lost).save(here);
			const again = save(here);
			there.title = 'The Bitter Bowl';
			await again;
			expect([here.title, here.tried]).toEqual(['The Bitter Bowl', true]);
		});

		it('sends nothing that was thrown away there while this one asked who is logged in', async () => {
			const { here, there, hear } = tabs();
			here.title = 'The Bitter Mug';
			const { sent, save } = server(saltRoad());

			const saving = save(here);
			there.discard();
			hear();

			expect(await saving).toBeUndefined();
			expect(sent).toEqual([]);
			expect([here.saving, here.problem]).toEqual([false, undefined]);
		});

		it('keeps what is typed there while this one is saved, to correct what was saved', async () => {
			const notebook = saltRoad();
			const { here, there } = tabs();
			here.title = 'The Bitter Mug';
			const answer = Promise.withResolvers<undefined>();
			const { sent, save } = server(notebook, (given) => answer.promise.then(() => given));
			const saving = save(here);
			await vi.waitFor(() => {
				expect(sent).toHaveLength(1);
			});
			there.title = 'The Bitter Jug';

			answer.resolve(undefined);
			expect(await saving).toBeDefined();

			expect([here.title, here.isBlank]).toEqual(['The Bitter Jug', false]);
			await server(notebook).save(loaded().of(place));
			expect(titleIn(notebook)).toBe('The Bitter Jug');
		});

		it('remembers what it sent when the other tab, which has not heard of that, types on', async () => {
			const notebook = saltRoad();
			const { here, there, hear } = tabs();
			here.title = 'The Bitter Mug';
			await server(notebook, lost).save(here);
			there.title = 'The Bitter Jug';
			hear();

			await server(notebook).save(here);

			expect(titleIn(notebook)).toBe('The Bitter Jug');
		});

		it('chooses nothing about what another tab typed since, and shows that', async () => {
			const notebook = saltRoad();
			const { here, there } = tabs();
			here.title = 'The Bitter Mug';
			correct(notebook, 'inn', { title: 'The Better Cup' });
			await server(notebook).save(here);
			there.title = 'The Bitter Jug';

			expect(here.choose('theirs')).toBe(false);

			expect(here.title).toBe('The Bitter Jug');
		});

		it('has no choice any more once the other tab chose', async () => {
			const notebook = saltRoad();
			const { here, there, hear } = tabs();
			there.title = 'The Bitter Mug';
			there.summary = 'Burned down.';
			correct(notebook, 'inn', { title: 'The Better Cup' });
			await server(notebook).save(there);
			hear();
			expect(here.choice).toBeDefined();

			there.choose('theirs');
			hear();

			expect(here.choice).toBeUndefined();
			expect(wordsOf(here)).toEqual(['The Better Cup', 'Burned down.']);
		});

		it('says nothing of a next correction that was begun there when this one fails', async () => {
			const { here, there } = tabs();
			here.title = 'The Bitter Mug';
			const answer = Promise.withResolvers<Response>();
			const { sent, save } = server(saltRoad(), () => answer.promise);
			const saving = save(here);
			await vi.waitFor(() => {
				expect(sent).toHaveLength(1);
			});
			there.discard();
			there.begin({ ...start, position: 'position-3-after-1', title: 'The Bitter Mug' });
			there.summary = 'Burned down.';

			answer.reject(new TypeError('connection lost'));
			await saving;

			expect(wordsOf(here)).toEqual(['The Bitter Mug', 'Burned down.']);
			expect(here.problem).toBeUndefined();
		});
	});

	describe('checks what it reads back', () => {
		const good = {
			title: 'The Bitter Cup',
			words: { title: 'The Bitter Mug', summary: 'The only inn.' },
			start,
			sent: [{ title: 'The Bitter Mug' }],
			tried: true,
			changed: { position: 'q', now: { summary: 'Rebuilt.' } },
			typedAt: 1
		};

		it.each([
			['one with all it can have', good],
			[
				'one that was never sent',
				{ ...good, sent: undefined, tried: undefined, changed: undefined }
			],
			['one that takes back what was sent', { ...good, words: start }],
			[
				'one from the position that the server gives',
				{ ...good, start: { ...start, position: POSITION } }
			]
		])('takes %s', (_, value) => {
			sessionStorage.setItem(KEY, JSON.stringify(value));
			const page = loaded();

			page.refresh('user-zoe');

			expect(page.waitingOf('user-zoe')).toHaveLength(1);
		});

		it.each<[string, unknown]>([
			['no object', 'typed'],
			['no title to name it by', { ...good, title: undefined }],
			['no moment', { ...good, typedAt: '1' }],
			['nothing typed', { ...good, words: undefined }],
			['one field alone', { ...good, words: { title: 'The Bitter Mug' } }],
			['a title that is none', { ...good, words: { ...start, title: 7 } }],
			['a summary of two lines', { ...good, words: { ...start, summary: 'The only\ninn.' } }],
			['no start', { ...good, start: undefined }],
			['a start without a position', { ...good, start: { ...start, position: undefined } }],
			['a position the server would refuse', { ...good, start: { ...start, position: 'a b' } }],
			['something sent that is none', { ...good, sent: [{}] }],
			['a try that is none', { ...good, tried: 'yes' }],
			['a change that is none', { ...good, changed: { position: 'q' } }],
			['a change without a position', { ...good, changed: { now: { title: 'x' } } }],
			['nothing that differs', { ...good, words: start, sent: undefined }]
		])('takes and leaves nothing of %s', (_, value) => {
			sessionStorage.setItem(KEY, JSON.stringify(value));
			const page = loaded();

			page.refresh('user-zoe');

			expect(page.waitingOf('user-zoe')).toEqual([]);
			expect(sessionStorage).toHaveLength(0);
		});
	});
});
