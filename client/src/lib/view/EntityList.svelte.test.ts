// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { render, screen, within } from '@testing-library/svelte';
import { describe, expect, it } from 'vitest';
import { m } from '#lib/paraglide/messages.js';
import EntityList from './EntityList.svelte';
import type { ListView } from './types.ts';

const places: ListView = {
	id: 'places',
	name: 'Places',
	hasCheckbox: false,
	rows: [
		{ id: 'inn', title: 'The Bitter Cup', summary: 'The only inn.', latestSession: 3 },
		{ id: 'jetty', title: 'The ferry landing', summary: '' },
		{ id: 'village', title: 'Brackwater', summary: 'A salt-mining village.', latestSession: 1 }
	]
};

function rows() {
	return within(screen.getByRole('list', { name: 'Places' })).getAllByRole('listitem');
}

describe("a list's rows", { tags: ['medium'] }, () => {
	it('shows each entity in the order the list gives, named by the list', () => {
		render(EntityList, { list: places });

		expect(rows().map((row) => row.querySelector('.title')?.textContent)).toEqual([
			'The Bitter Cup',
			'The ferry landing',
			'Brackwater'
		]);
	});

	it('shows the title, the latest session and the summary of a row', () => {
		render(EntityList, { list: places });

		const [inn] = rows();
		expect(inn?.textContent.replace(/\s+/g, ' ').trim()).toBe(
			`The Bitter Cup ${m.row_latest_session({ number: 3 })} The only inn.`
		);
	});

	it('shows no session and no summary for an entity that has neither', () => {
		render(EntityList, { list: places });

		const jetty = rows()[1];
		expect(jetty?.textContent.trim()).toBe('The ferry landing');
	});

	it('says that a list with no entities is empty', () => {
		render(EntityList, { list: { ...places, rows: [] } });

		expect(screen.queryByRole('list')).toBeNull();
		expect(screen.getByText(m.list_empty({ list: 'Places' }))).toBeTruthy();
	});
});
