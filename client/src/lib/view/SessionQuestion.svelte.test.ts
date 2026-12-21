// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { describe, expect, it, vi } from 'vitest';
import { m } from '#lib/paraglide/messages.js';
import { shownDate } from './dates.ts';
import SessionQuestion from './SessionQuestion.svelte';

describe('the question a while after the latest session', { tags: ['medium'] }, () => {
	function question(onanswer: (session: number) => void = vi.fn()): void {
		render(SessionQuestion, { latest: { number: 3, date: '2026-12-05' }, next: 4, onanswer });
	}

	it("asks whether it is still the latest session, naming that session's date", () => {
		question();

		expect(
			screen.getByText(m.session_question({ number: 3, date: shownDate('2026-12-05') }))
		).toBeTruthy();
	});

	it.each([
		[m.session_add({ number: 3 }), 3],
		[m.session_start({ number: 4 }), 4]
	])('answers %s with session %i', async (name, session) => {
		const onanswer = vi.fn();
		question(onanswer);

		await fireEvent.click(screen.getByRole('button', { name }));

		expect(onanswer).toHaveBeenCalledExactlyOnceWith(session);
	});
});
