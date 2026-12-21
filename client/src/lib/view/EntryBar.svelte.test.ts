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
		render(EntryBar, { session: 13 });

		expect(field().placeholder).toBe(m.bar_placeholder({ number: 13 }));
	});

	it('waits for text before it sends: blanks are none', async () => {
		render(EntryBar, { session: 13 });
		expect(send().disabled).toBe(true);

		await fireEvent.input(field(), { target: { value: ' \n ' } });
		expect(send().disabled).toBe(true);

		await fireEvent.input(field(), { target: { value: 'Found his coat.' } });
		expect(send().disabled).toBe(false);
	});

	it('clears the field on send', async () => {
		render(EntryBar, { session: 13 });
		await fireEvent.input(field(), { target: { value: 'Found his coat.' } });

		await fireEvent.click(send());

		expect(field().value).toBe('');
		expect(send().disabled).toBe(true);
	});

	it('rises above an on-screen keyboard', () => {
		const viewport = new FakeVisualViewport(915);
		vi.stubGlobal('visualViewport', viewport);
		vi.stubGlobal('innerHeight', 915);
		render(EntryBar, { session: 13 });

		// The keyboard takes the bottom 415 pixels.
		viewport.move(500, 0, 'resize');

		expect(field().parentElement?.style.getPropertyValue('--visible-bottom')).toBe('415px');
	});
});
