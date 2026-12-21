// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { m } from '#lib/paraglide/messages.js';
import { standInForDialogs } from '../../../tests/support/dialog.ts';
import { shownDate } from './dates.ts';
import SessionSheet from './SessionSheet.svelte';
import type { SessionView } from './types.ts';

const third: SessionView = { number: 3, date: '2026-12-05' };

describe('the session sheet', { tags: ['medium'] }, () => {
	let takeAway: () => void;
	beforeEach(() => {
		takeAway = standInForDialogs();
	});
	afterEach(() => {
		takeAway();
	});

	function sheet(
		props: {
			session?: SessionView;
			today?: string;
			takesEntries?: boolean;
			onclose?: () => void;
		} = {}
	): HTMLElement {
		render(SessionSheet, {
			session: props.session ?? third,
			next: 4,
			today: props.today ?? '2026-12-21',
			takesEntries: props.takesEntries ?? true,
			onclose: props.onclose ?? vi.fn()
		});
		return screen.getByRole('dialog', { name: m.session_name({ number: 3 }) });
	}

	it("is named by the session's number and shows its date", () => {
		sheet();

		expect(screen.getByText(shownDate('2026-12-05'))).toBeTruthy();
	});

	it("says today beside a date that is the phone's today, and only then", () => {
		sheet({ today: '2026-12-05' });

		expect(screen.getByText(m.session_date_today({ date: shownDate('2026-12-05') }))).toBeTruthy();
	});

	it('shows the title of a session that has one', () => {
		sheet({ session: { ...third, title: 'Fog over the ferry' } });

		expect(screen.getByText('Fog over the ferry')).toBeTruthy();
	});

	it('shows no title for a session whose title is empty', () => {
		const { container } = render(SessionSheet, {
			session: { ...third, title: '' },
			next: 4,
			today: '2026-12-21',
			takesEntries: false,
			onclose: vi.fn()
		});

		expect(container.ownerDocument.querySelectorAll('dialog p')).toHaveLength(1);
	});

	it('says that new entries go into the session when they do', () => {
		sheet();

		expect(screen.getByText(m.session_takes_entries())).toBeTruthy();
	});

	it('says nothing of new entries when they would not go into it', () => {
		sheet({ takesEntries: false });

		expect(screen.queryByText(m.session_takes_entries())).toBeNull();
	});

	it('closes on Close, and says so', async () => {
		const onclose = vi.fn();
		const dialog = sheet({ onclose });

		await fireEvent.click(screen.getByRole('button', { name: m.session_close() }));

		expect(dialog.hasAttribute('open')).toBe(false);
		expect(onclose).toHaveBeenCalledOnce();
	});

	it('asks once before it starts the next session, with Cancel focused', async () => {
		sheet();

		await fireEvent.click(screen.getByRole('button', { name: m.session_start({ number: 4 }) }));

		expect(
			screen.getByRole('dialog', { name: m.session_start_question({ number: 4 }) })
		).toBeTruthy();
		expect(screen.getByText(m.session_start_warning({ number: 4 }))).toBeTruthy();
		expect(document.activeElement).toBe(
			screen.getByRole('button', { name: m.session_start_cancel() })
		);
	});

	it('goes back to the session on Cancel, with Start focused again', async () => {
		const onclose = vi.fn();
		sheet({ onclose });
		await fireEvent.click(screen.getByRole('button', { name: m.session_start({ number: 4 }) }));

		await fireEvent.click(screen.getByRole('button', { name: m.session_start_cancel() }));

		expect(screen.getByRole('dialog', { name: m.session_name({ number: 3 }) })).toBeTruthy();
		const start = screen.getByRole('button', { name: m.session_start({ number: 4 }) });
		expect(document.activeElement).toBe(start);
		expect(onclose).not.toHaveBeenCalled();
	});

	it('closes once the start is confirmed, and says so', async () => {
		const onclose = vi.fn();
		const dialog = sheet({ onclose });
		await fireEvent.click(screen.getByRole('button', { name: m.session_start({ number: 4 }) }));

		await fireEvent.click(screen.getByRole('button', { name: m.session_start({ number: 4 }) }));

		expect(dialog.hasAttribute('open')).toBe(false);
		expect(onclose).toHaveBeenCalledOnce();
	});
});
