// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { createRawSnippet } from 'svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { standInForDialogs } from '../../../tests/support/dialog.ts';
import Sheet from './Sheet.svelte';

describe('a sheet', { tags: ['medium'] }, () => {
	let takeAway: () => void;
	beforeEach(() => {
		takeAway = standInForDialogs();
	});
	afterEach(() => {
		takeAway();
	});

	// A sheet holding a field and a Done button that closes it.
	function sheet(onclose: () => void = vi.fn(), held = false): HTMLElement {
		const children = createRawSnippet((close: () => () => void) => ({
			render: () => '<div><input aria-label="Note" /><button type="button">Done</button></div>',
			setup: (element: Element) => {
				element.querySelector('button')?.addEventListener('click', close());
			}
		}));
		render(Sheet, { heading: 'Session 3', held, onclose, children });
		return screen.getByRole('dialog', { name: 'Session 3' });
	}

	it('opens as a dialog named by its heading, holding what it is given', () => {
		const dialog = sheet();

		expect(dialog.hasAttribute('open')).toBe(true);
		expect(screen.getByRole('textbox', { name: 'Note' })).toBeTruthy();
	});

	it('closes when what it holds closes it, and says so', async () => {
		const onclose = vi.fn();
		const dialog = sheet(onclose);

		await fireEvent.click(screen.getByRole('button', { name: 'Done' }));

		expect(dialog.hasAttribute('open')).toBe(false);
		expect(onclose).toHaveBeenCalledOnce();
	});

	// The dialog's box: the sheet, 400 px down a window 800 px high.
	function placed(dialog: HTMLElement): void {
		dialog.getBoundingClientRect = () => new DOMRect(0, 400, 412, 400);
	}

	it('closes on a tap on the scrim, and not on a tap inside it', async () => {
		const onclose = vi.fn();
		const dialog = sheet(onclose);
		placed(dialog);
		const heading = screen.getByRole('heading', { name: 'Session 3' });

		await fireEvent.pointerDown(heading, { clientX: 100, clientY: 430 });
		await fireEvent.click(heading);
		expect(onclose).not.toHaveBeenCalled();

		// The scrim is outside the dialog's box, yet a tap on it is a press and a click on the dialog itself.
		await fireEvent.pointerDown(dialog, { clientX: 100, clientY: 200 });
		await fireEvent.click(dialog);
		expect(onclose).toHaveBeenCalledOnce();
	});

	// That the browser then leaves it open is e2e/page.spec.ts's.
	it.each([
		['while it is held', true],
		['but not otherwise', false]
	])('stops Esc and a tap on the scrim %s', async (_, held) => {
		const onclose = vi.fn();
		const dialog = sheet(onclose, held);
		placed(dialog);

		// fireEvent answers false when the event's default was prevented.
		expect(await fireEvent.keyDown(document.body, { key: 'Escape' })).toBe(!held);
		expect(await fireEvent.keyDown(document.body, { key: 'a' })).toBe(true);
		expect(await fireEvent(dialog, new Event('cancel', { cancelable: true }))).toBe(!held);
		await fireEvent.pointerDown(dialog, { clientX: 100, clientY: 200 });
		await fireEvent.click(dialog);

		expect(onclose).toHaveBeenCalledTimes(held ? 0 : 1);
	});

	it("stays open for a press on the sheet's own scrollbar, inside its box", async () => {
		const onclose = vi.fn();
		const dialog = sheet(onclose);
		placed(dialog);

		await fireEvent.pointerDown(dialog, { clientX: 408, clientY: 600 });
		await fireEvent.click(dialog);

		expect(onclose).not.toHaveBeenCalled();
	});

	it('stays open for a press that starts inside and ends on the scrim', async () => {
		const onclose = vi.fn();
		const dialog = sheet(onclose);

		// Selecting text in a field and letting go over the scrim: the click goes to the dialog.
		await fireEvent.pointerDown(screen.getByRole('textbox', { name: 'Note' }));
		await fireEvent.click(dialog);

		expect(onclose).not.toHaveBeenCalled();
	});
});
