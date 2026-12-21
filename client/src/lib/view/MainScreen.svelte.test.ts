// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import MainScreen from './MainScreen.svelte';
import type { ListView } from './types.ts';

const lists: ListView[] = [
	{
		id: 'quests',
		name: 'Quests',
		hasCheckbox: true,
		rows: [{ id: 'ferryman', title: 'Find the ferryman', summary: '' }]
	},
	{
		id: 'places',
		name: 'Places',
		hasCheckbox: false,
		rows: [{ id: 'inn', title: 'The Bitter Cup', summary: '' }]
	}
];

describe('the main screen', { tags: ['medium'] }, () => {
	// jsdom has no Web Animations: m3-svelte's tabs move their indicator with
	// element.animate, and the screen asks for reduced motion on a change.
	beforeEach(() => {
		Element.prototype.animate = vi.fn();
		vi.stubGlobal('matchMedia', () => ({ matches: false }));
	});
	afterEach(() => {
		// @ts-expect-error -- jsdom's Element has no animate of its own; the stub goes with the test.
		delete Element.prototype.animate;
		vi.unstubAllGlobals();
	});

	it('names each list in a tab, in order, and opens on the first', () => {
		render(MainScreen, { lists });

		const tabs = screen.getAllByRole('radio');
		expect(tabs.map((tab) => tab.getAttribute('value'))).toEqual(['quests', 'places']);
		expect(screen.getByRole('radio', { name: 'Quests' })).toHaveProperty('checked', true);
		expect(screen.getByRole('list', { name: 'Quests' })).toBeTruthy();
	});

	it("shows a list's rows once its tab is chosen", async () => {
		render(MainScreen, { lists });

		await fireEvent.click(screen.getByRole('radio', { name: 'Places' }));

		expect(screen.getByRole('list', { name: 'Places' }).textContent).toContain('The Bitter Cup');
		expect(screen.queryByRole('list', { name: 'Quests' })).toBeNull();
	});

	it('shows nothing for a campaign with no lists', () => {
		render(MainScreen, { lists: [] });

		expect(screen.queryByRole('radio')).toBeNull();
		expect(screen.queryByRole('list')).toBeNull();
	});
});
