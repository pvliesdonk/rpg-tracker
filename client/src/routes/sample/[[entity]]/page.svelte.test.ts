// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { standInForDialogs } from '../../../../tests/support/dialog.ts';
import { m } from '#lib/paraglide/messages.js';
import { sampleCampaign } from '#lib/sample/campaign.ts';
import Page from './+page.svelte';

// The address the page is at: #/sample, or an entity's #/sample/<id>.
const address = vi.hoisted((): { params: { entity?: string } } => ({ params: {} }));
vi.mock('$app/state', () => ({ page: address }));
const navigation = vi.hoisted(() => ({ goto: vi.fn(() => Promise.resolve()) }));
vi.mock('$app/navigation', () => navigation);

describe("the sample's page", { tags: ['medium'] }, () => {
	afterEach(() => {
		address.params = {};
		navigation.goto.mockClear();
	});

	it('shows the panel of the entity its address names, over the main screen it keeps', () => {
		address.params = { entity: 'brackwater' };
		const { container } = render(Page);

		expect(screen.getByRole('article', { name: 'Brackwater' })).toBeTruthy();
		expect(screen.getByRole('button', { name: m.panel_back({ list: 'Places' }) })).toBeTruthy();
		const covered = container.querySelector<HTMLElement>('.screen');
		expect(covered?.inert).toBe(true);
		expect(covered?.classList.contains('covered')).toBe(true);
	});

	it('shows the main screen alone for an address that names no entity of the sample', () => {
		address.params = { entity: 'nobody' };
		const { container } = render(Page);

		expect(screen.queryByRole('article')).toBeNull();
		expect(container.querySelector<HTMLElement>('.screen')?.inert).toBe(false);
	});

	it("goes back to the main screen in the panel's place in the history", async () => {
		address.params = { entity: 'brackwater' };
		render(Page);

		await fireEvent.click(screen.getByRole('button', { name: m.panel_back({ list: 'Places' }) }));

		expect(navigation.goto).toHaveBeenCalledExactlyOnceWith(expect.stringMatching(/sample$/), {
			replace: true
		});
	});

	it("is headed by the sample campaign's name and says it is a sample", () => {
		render(Page);

		expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(sampleCampaign.name);
		expect(screen.getByText(m.sample_notice())).toBeTruthy();
	});

	it("shows the campaign's first list", () => {
		render(Page);

		const [first] = sampleCampaign.lists;
		if (!first) throw new Error('the sample has no list');
		expect(screen.getByRole('list', { name: first.name }).children).toHaveLength(first.rows.length);
	});

	it('opens the sheet from ＋ on the first list, and takes it away once closed', async () => {
		const takeAway = standInForDialogs();
		try {
			render(Page);
			const [first] = sampleCampaign.lists;
			if (!first) throw new Error('the sample has no list');

			await fireEvent.click(screen.getByRole('button', { name: m.add_entity() }));
			expect(screen.getByRole('combobox', { name: m.sheet_list() })).toHaveProperty(
				'value',
				first.id
			);
			// The session the campaign gives for a new entry, not one the page works out.
			expect(
				screen.getByText(m.sheet_session({ number: sampleCampaign.entrySession ?? NaN }))
			).toBeTruthy();

			await fireEvent.click(screen.getByRole('button', { name: m.sheet_cancel() }));
			expect(screen.queryByRole('dialog')).toBeNull();
		} finally {
			takeAway();
		}
	});
});
