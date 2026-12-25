// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { Entity, List } from '#lib/api/client.ts';
import { UnsavedEntity } from '#lib/new-entity.svelte.ts';
import { m } from '#lib/paraglide/messages.js';
import { standInForDialogs } from '../../../tests/support/dialog.ts';
import NewEntitySheet from './NewEntitySheet.svelte';
import type { SessionView } from './types.ts';

const lists: List[] = [
	{ id: 'quests', name: 'Quests', place: 1, has_checkbox: true, archived: false },
	{ id: 'places', name: 'Places', place: 2, has_checkbox: false, archived: false }
];

describe('the sheet that adds an entity', { tags: ['medium'] }, () => {
	let takeAway: () => void;
	beforeEach(() => {
		takeAway = standInForDialogs();
	});
	afterEach(() => {
		takeAway();
	});

	function sheet(
		props: {
			session?: number;
			asks?: { latest: SessionView; next: number };
			onanswer?: (session: number) => void;
			onclose?: () => void;
		} = {}
	): HTMLElement {
		render(NewEntitySheet, {
			lists,
			list: 'places',
			session: props.session,
			asks: props.asks,
			onanswer: props.onanswer ?? vi.fn(),
			onclose: props.onclose ?? vi.fn()
		});
		return screen.getByRole('dialog', { name: m.sheet_heading() });
	}

	it('opens as a dialog named by its heading, on the list it is given', () => {
		sheet();

		const list = screen.getByRole('combobox', { name: m.sheet_list() });
		expect(list).toHaveProperty('value', 'places');
		expect([...(list as HTMLSelectElement).options].map((option) => option.text)).toEqual([
			'Quests',
			'Places'
		]);
		expect(screen.getByRole('textbox', { name: m.sheet_title() })).toBeTruthy();
		expect(screen.getByRole('textbox', { name: m.sheet_first_entry() })).toBeTruthy();
	});

	it('takes another list when one is chosen', async () => {
		sheet();
		const list = screen.getByRole('combobox', { name: m.sheet_list() });

		await fireEvent.change(list, { target: { value: 'quests' } });

		expect(list).toHaveProperty('value', 'quests');
	});

	it('says which session a first entry goes into', () => {
		sheet({ session: 13 });
		expect(screen.getByText(m.sheet_session({ number: 13 }))).toBeTruthy();
	});

	it('names no session for a campaign that has none', () => {
		sheet();
		const [sessionWords = ''] = m.sheet_session({ number: 0 }).split('0');
		expect(screen.queryByText(new RegExp(sessionWords.trim()))).toBeNull();
	});

	it('adds only once there is a title', async () => {
		sheet();
		const add = screen.getByRole('button', { name: m.sheet_add() });
		const title = screen.getByRole('textbox', { name: m.sheet_title() });
		expect(add).toHaveProperty('disabled', true);

		await fireEvent.input(title, { target: { value: '   ' } });
		expect(add).toHaveProperty('disabled', true);

		await fireEvent.input(title, { target: { value: 'The hooded stranger' } });
		expect(add).toHaveProperty('disabled', false);
	});

	it.each([m.sheet_cancel(), m.sheet_add()])('closes on %s, and says so', async (name) => {
		const onclose = vi.fn();
		const dialog = sheet({ onclose });
		await fireEvent.input(screen.getByRole('textbox', { name: m.sheet_title() }), {
			target: { value: 'The hooded stranger' }
		});

		await fireEvent.click(screen.getByRole('button', { name }));

		expect(dialog.hasAttribute('open')).toBe(false);
		expect(onclose).toHaveBeenCalledOnce();
	});

	/** The sheet as the front page opens it, whose caller keeps what is typed; without `onanswer` there is no first entry. */
	function savingSheet(
		change: (unsaved: UnsavedEntity) => void = () => undefined,
		notSaved?: string,
		onanswer?: (session: number) => void
	) {
		const unsaved = new UnsavedEntity('places');
		unsaved.title = 'The hooded stranger';
		change(unsaved);
		const props = { onsave: vi.fn(), oncancel: vi.fn(), onclose: vi.fn() };
		render(NewEntitySheet, { lists, list: 'quests', unsaved, notSaved, onanswer, ...props });
		return { unsaved, ...props };
	}

	it('goes on with what its caller kept, and has no first entry when its caller takes none', () => {
		savingSheet();

		expect(screen.getByRole('textbox')).toHaveProperty('value', 'The hooded stranger');
		expect(screen.getByRole('combobox')).toHaveProperty('value', 'places');
	});

	it('asks to be saved, and stays open until its caller closes it', async () => {
		const { onsave, onclose } = savingSheet();

		await fireEvent.click(screen.getByRole('button', { name: m.sheet_add() }));

		expect(onsave).toHaveBeenCalledOnce();
		expect(onclose).not.toHaveBeenCalled();
	});

	it('says that it is saving, and lets nothing be changed or thrown away meanwhile', async () => {
		const { oncancel, onclose } = savingSheet((unsaved) => {
			unsaved.saving = true;
		});

		expect(screen.getByRole('status').textContent.trim()).toBe(m.sheet_saving());
		expect(screen.getByRole('textbox')).toHaveProperty('readOnly', true);
		expect(screen.getByRole('combobox')).toHaveProperty('disabled', true);
		const cancel = screen.getByRole('button', { name: m.sheet_cancel() });
		expect(cancel).toHaveProperty('disabled', true);
		await fireEvent.keyDown(document.body, { key: 'Escape' });
		expect(oncancel).not.toHaveBeenCalled();
		expect(onclose).not.toHaveBeenCalled();
		// Add keeps its focus, which a disabled button would lose.
		expect(screen.getByRole('button', { name: m.sheet_add() })).toHaveProperty('disabled', false);
	});

	it('goes on with the first entry its caller kept, which cannot be changed while it is saved', () => {
		savingSheet(
			(unsaved) => {
				unsaved.entry = 'Waiting at the ferry.';
				unsaved.saving = true;
			},
			undefined,
			vi.fn()
		);

		const entry = screen.getByRole('textbox', { name: m.sheet_first_entry() });
		expect(entry).toHaveProperty('value', 'Waiting at the ferry.');
		expect(entry).toHaveProperty('readOnly', true);
	});

	it.each(['session-moved-on', 'no-such-session', 'which-session'] as const)(
		'offers to add, and not to retry, after %s, when another request is sent next',
		(reason) => {
			savingSheet((unsaved) => {
				unsaved.problem = reason === 'session-moved-on' ? { reason, latest: null } : { reason };
			});

			expect(screen.getByRole('button', { name: m.sheet_add() })).toBeTruthy();
		}
	);

	it('says why it was not saved, and offers to retry', async () => {
		const { onsave } = savingSheet((unsaved) => {
			unsaved.problem = { reason: 'unreachable' };
		}, m.server_unreachable());

		expect(screen.getByRole('alert').textContent.trim()).toBe(
			`${m.sheet_not_saved()} ${m.server_unreachable()}`
		);
		await fireEvent.click(screen.getByRole('button', { name: m.sheet_retry() }));
		expect(onsave).toHaveBeenCalledOnce();
	});

	it('says that what is typed is thrown away on Cancel only', async () => {
		const { oncancel, onclose } = savingSheet();

		await fireEvent.click(screen.getByRole('button', { name: m.sheet_cancel() }));

		expect(oncancel).toHaveBeenCalledOnce();
		expect(onclose).toHaveBeenCalledOnce();
	});

	it('waits for another list when the one chosen is gone', async () => {
		const { unsaved } = savingSheet((entity) => {
			entity.list = 'rumours';
		});
		const add = screen.getByRole('button', { name: m.sheet_add() });
		expect(screen.getByRole('combobox')).toHaveProperty('value', '');
		expect(add).toHaveProperty('disabled', true);

		await fireEvent.change(screen.getByRole('combobox'), { target: { value: 'quests' } });

		expect(unsaved.list).toBe('quests');
		expect(add).toHaveProperty('disabled', false);
	});

	/** The sheet with what matches the title, which `show` changes as a new answer does. */
	async function matchingSheet(entities: Entity[]) {
		const href = (entity: string) => `#/${entity}`;
		const props = (each: Entity[]) => ({
			lists,
			list: 'places',
			matches: { entities: each, href },
			onclose: vi.fn()
		});
		const { rerender } = render(NewEntitySheet, props(entities));
		await fireEvent.input(screen.getByRole('textbox', { name: m.sheet_title() }), {
			target: { value: 'The hooded str' }
		});
		return { show: (next: Entity[]) => rerender(props(next)) };
	}

	const stranger = {
		id: 'stranger',
		list_id: 'quests',
		title: 'The hooded stranger',
		summary: '',
		latest_session_number: null
	};
	const inn = {
		id: 'inn',
		list_id: 'places',
		title: 'The hooded stranger',
		summary: '',
		latest_session_number: 12
	};
	const matches = () =>
		screen
			.queryAllByRole('link')
			.map((link) => [
				link.getAttribute('href'),
				...[...link.children].map((part) => part.textContent.replace(/\s+/g, ' ').trim())
			]);

	it('links to the entities that match in the order given, each with its list and its latest session if it has one, and still adds', async () => {
		await matchingSheet([stranger, inn]);

		expect(screen.getByRole('list', { name: m.sheet_matches() })).toBeTruthy();
		expect(matches()).toEqual([
			['#/stranger', 'The hooded stranger', 'Quests'],
			['#/inn', 'The hooded stranger', `Places · ${m.row_latest_session({ number: 12 })}`]
		]);
		expect(screen.getByRole('button', { name: m.sheet_add() })).toHaveProperty('disabled', false);
	});

	it('leaves out a match in a list it is not given, whose panel could not be opened', async () => {
		await matchingSheet([{ ...stranger, list_id: 'rumours' }, inn]);

		expect(matches().map(([href]) => href)).toEqual(['#/inn']);
	});

	it('announces that there are matches as the first come, and nothing as they change', async () => {
		const { show } = await matchingSheet([]);
		const region = document.querySelector('dialog p[aria-live="polite"]');
		expect(region?.textContent.trim()).toBe('');
		expect(screen.queryByRole('list')).toBeNull();

		await show([stranger]);
		const [said] = region?.childNodes ?? [];
		expect(region?.textContent.trim()).toBe(m.sheet_matches());
		await show([inn, stranger]);

		// The very same text, in the same region, which no screen reader reads again.
		expect(region?.childNodes[0]).toBe(said);
		expect(region?.textContent.trim()).toBe(m.sheet_matches());
	});

	it('keeps the focus of a match that moves, and gives that of one that goes to the title', async () => {
		const { show } = await matchingSheet([stranger, inn]);
		const [first] = screen.getAllByRole('link');
		first?.focus();

		await show([inn, stranger]);
		await vi.waitFor(() => {
			expect(document.activeElement).toBe(first);
		});

		await show([inn]);
		await vi.waitFor(() => {
			expect(document.activeElement).toBe(screen.getByRole('textbox', { name: m.sheet_title() }));
		});
	});

	// A while after session 3 started: a first entry asks whether it is still session 3.
	const asks = { latest: { number: 3, date: '2026-12-05' }, next: 4 };

	it('asks on its session line, in place of naming a session', () => {
		sheet({ asks });

		expect(screen.getByRole('button', { name: m.session_add({ number: 3 }) })).toBeTruthy();
		expect(screen.getByRole('button', { name: m.session_start({ number: 4 }) })).toBeTruthy();
		const [sessionWords = ''] = m.sheet_session({ number: 0 }).split('0');
		expect(screen.queryByText(new RegExp(sessionWords.trim()))).toBeNull();
	});

	it('adds without an answer while there is no first entry, and waits for one while there is', async () => {
		sheet({ asks });
		await fireEvent.input(screen.getByRole('textbox', { name: m.sheet_title() }), {
			target: { value: 'The hooded stranger' }
		});
		const add = screen.getByRole('button', { name: m.sheet_add() });
		expect(add).toHaveProperty('disabled', false);

		await fireEvent.input(screen.getByRole('textbox', { name: m.sheet_first_entry() }), {
			target: { value: 'Waiting at the ferry.' }
		});

		expect(add).toHaveProperty('disabled', true);
	});

	it('says the answer, and gives the first entry focus in place of the button that went', async () => {
		const onanswer = vi.fn();
		sheet({ asks, onanswer });

		await fireEvent.click(screen.getByRole('button', { name: m.session_start({ number: 4 }) }));

		expect(onanswer).toHaveBeenCalledExactlyOnceWith(4);
		expect(document.activeElement).toBe(
			screen.getByRole('textbox', { name: m.sheet_first_entry() })
		);
	});
});
