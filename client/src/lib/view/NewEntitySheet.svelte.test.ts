// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { List } from '#lib/api/client.ts';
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
