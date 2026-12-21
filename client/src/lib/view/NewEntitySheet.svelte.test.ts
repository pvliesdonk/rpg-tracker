// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { m } from '#lib/paraglide/messages.js';
import { standInForDialogs } from '../../../tests/support/dialog.ts';
import NewEntitySheet from './NewEntitySheet.svelte';
import type { ListView } from './types.ts';

const lists: ListView[] = [
	{ id: 'quests', name: 'Quests', hasCheckbox: true, rows: [] },
	{ id: 'places', name: 'Places', hasCheckbox: false, rows: [] }
];

describe('the sheet that adds an entity', { tags: ['medium'] }, () => {
	let takeAway: () => void;
	beforeEach(() => {
		takeAway = standInForDialogs();
	});
	afterEach(() => {
		takeAway();
	});

	function sheet(props: { session?: number; onclose?: () => void } = {}): HTMLElement {
		render(NewEntitySheet, {
			lists,
			list: 'places',
			session: props.session,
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

	// The dialog's box: the sheet, 400 px down a window 800 px high.
	function placed(dialog: HTMLElement): void {
		dialog.getBoundingClientRect = () => new DOMRect(0, 400, 412, 400);
	}

	it('closes on a tap on the scrim, and not on a tap inside it', async () => {
		const onclose = vi.fn();
		const dialog = sheet({ onclose });
		placed(dialog);
		const heading = screen.getByRole('heading', { name: m.sheet_heading() });

		await fireEvent.pointerDown(heading, { clientX: 100, clientY: 430 });
		await fireEvent.click(heading);
		expect(onclose).not.toHaveBeenCalled();

		// The scrim is outside the dialog's box, yet a tap on it is a press and a click on the dialog itself.
		await fireEvent.pointerDown(dialog, { clientX: 100, clientY: 200 });
		await fireEvent.click(dialog);
		expect(onclose).toHaveBeenCalledOnce();
	});

	it("stays open for a press on the sheet's own scrollbar, inside its box", async () => {
		const onclose = vi.fn();
		const dialog = sheet({ onclose });
		placed(dialog);

		await fireEvent.pointerDown(dialog, { clientX: 408, clientY: 600 });
		await fireEvent.click(dialog);

		expect(onclose).not.toHaveBeenCalled();
	});

	it('stays open for a press that starts inside and ends on the scrim', async () => {
		const onclose = vi.fn();
		const dialog = sheet({ onclose });

		// Selecting text in the title and letting go over the scrim: the click goes to the dialog.
		await fireEvent.pointerDown(screen.getByRole('textbox', { name: m.sheet_title() }));
		await fireEvent.click(dialog);

		expect(onclose).not.toHaveBeenCalled();
	});
});
