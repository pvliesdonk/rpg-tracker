// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { render, screen } from '@testing-library/svelte';
import { describe, expect, it } from 'vitest';
import { m } from '#lib/paraglide/messages.js';
import Page from './+page.svelte';

describe('the page', { tags: ['medium'] }, () => {
	it('shows its title from the message catalogue', () => {
		render(Page);

		const heading = screen.getByRole('heading', { level: 1 });
		expect(heading.textContent).toBe('Party notebook');
		expect(heading.textContent).toBe(m.app_title());
	});

	it('lists the purse totals of its example', () => {
		render(Page);

		const lines = screen.getAllByRole('listitem').map((item) => item.textContent);
		expect(lines).toEqual(['9 gp', '5 sp', '40 cp']);
	});
});
