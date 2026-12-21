// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { m } from '#lib/paraglide/messages.js';
import { FakeVisualViewport } from '../../../tests/support/viewport.ts';
import EntryBar from './EntryBar.svelte';

function field(): HTMLTextAreaElement {
	return screen.getByRole<HTMLTextAreaElement>('textbox', { name: m.bar_label() });
}

function send(): HTMLButtonElement {
	return screen.getByRole<HTMLButtonElement>('button', { name: m.bar_send() });
}

describe("the bar that adds to tonight's entry", { tags: ['medium'] }, () => {
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it('names the session the entry is in', () => {
		render(EntryBar, { session: 13, asks: undefined, onanswer: vi.fn() });

		expect(field().placeholder).toBe(m.bar_placeholder({ number: 13 }));
	});

	it('waits for text before it sends: blanks are none', async () => {
		render(EntryBar, { session: 13, asks: undefined, onanswer: vi.fn() });
		expect(send().disabled).toBe(true);

		await fireEvent.input(field(), { target: { value: ' \n ' } });
		expect(send().disabled).toBe(true);

		await fireEvent.input(field(), { target: { value: 'Found his coat.' } });
		expect(send().disabled).toBe(false);
	});

	it('clears the field on send', async () => {
		render(EntryBar, { session: 13, asks: undefined, onanswer: vi.fn() });
		await fireEvent.input(field(), { target: { value: 'Found his coat.' } });

		await fireEvent.click(send());

		expect(field().value).toBe('');
		expect(send().disabled).toBe(true);
	});

	it('rises above an on-screen keyboard', () => {
		const viewport = new FakeVisualViewport(915);
		vi.stubGlobal('visualViewport', viewport);
		vi.stubGlobal('innerHeight', 915);
		render(EntryBar, { session: 13, asks: undefined, onanswer: vi.fn() });

		// The keyboard takes the bottom 415 pixels.
		viewport.move(500, 0, 'resize');

		expect(field().parentElement?.style.getPropertyValue('--visible-bottom')).toBe('415px');
	});

	// A while after session 3 started: the bar asks whether it is still session 3.
	const asks = { latest: { number: 3, date: '2026-12-05' }, next: 4 };

	it('asks above the field, names no session, and waits for the answer before it sends', async () => {
		render(EntryBar, { session: undefined, asks, onanswer: vi.fn() });

		expect(screen.getByRole('button', { name: m.session_add({ number: 3 }) })).toBeTruthy();
		expect(field().placeholder).toBe(m.bar_placeholder_asking());
		await fireEvent.input(field(), { target: { value: 'Found his coat.' } });
		expect(send().disabled).toBe(true);
	});

	it('says the answer, and gives the field focus in place of the button that went', async () => {
		const onanswer = vi.fn();
		render(EntryBar, { session: undefined, asks, onanswer });

		await fireEvent.click(screen.getByRole('button', { name: m.session_add({ number: 3 }) }));

		expect(onanswer).toHaveBeenCalledExactlyOnceWith(3);
		expect(document.activeElement).toBe(field());
	});
});
