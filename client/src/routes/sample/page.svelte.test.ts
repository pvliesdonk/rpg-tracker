// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { describe, expect, it } from 'vitest';
import { standInForDialogs } from '../../../tests/support/dialog.ts';
import { m } from '#lib/paraglide/messages.js';
import { sampleCampaign } from '#lib/sample/campaign.ts';
import Page from './+page.svelte';

describe("the sample's page", { tags: ['medium'] }, () => {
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
