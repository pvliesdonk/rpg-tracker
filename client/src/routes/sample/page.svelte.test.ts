// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { render, screen } from '@testing-library/svelte';
import { describe, expect, it } from 'vitest';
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
});
