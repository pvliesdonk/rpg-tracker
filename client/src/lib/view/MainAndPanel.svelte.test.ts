// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen } from '@testing-library/svelte';
import { createRawSnippet } from 'svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { Entity, List } from '#lib/api/client.ts';
import { m } from '#lib/paraglide/messages.js';
import MainAndPanel from './MainAndPanel.svelte';

// The address the page is at: the main screen's, or with an entity a panel's.
const address = vi.hoisted((): { params: { entity?: string }; route: { id: string } } => ({
	params: {},
	route: { id: '/[[entity]]' }
}));
vi.mock('$app/state', () => ({ page: address }));
// The component's afterNavigate callbacks, called as SvelteKit calls them once a navigation ends.
type Arrived = (navigation: {
	from: { route: { id: string }; params: { entity?: string } } | null;
	type: string;
	delta?: number | undefined;
}) => void;
const navigation = vi.hoisted(() => ({
	goto: vi.fn(() => Promise.resolve()),
	arrived: [] as Arrived[],
	afterNavigate(callback: Arrived) {
		navigation.arrived.push(callback);
	}
}));
vi.mock('$app/navigation', () => navigation);

const inn: Entity = {
	id: 'inn',
	list_id: 'places',
	title: 'The Bitter Cup',
	summary: 'The only inn.'
};
const mill: Entity = { id: 'mill', list_id: 'places', title: 'The Old Mill', summary: '' };
const places: List = {
	id: 'places',
	name: 'Places',
	place: 1,
	has_checkbox: false,
	archived: false
};

describe("the main screen and an entity's panel", { tags: ['medium'] }, () => {
	// The window's width, as the media query reads it: a phone's unless a test says wider.
	let windowWidth = 412;

	beforeEach(() => {
		windowWidth = 412;
		vi.stubGlobal('matchMedia', (query: string) => ({
			matches: query === '(min-width: 840px)' && windowWidth >= 840,
			addEventListener: vi.fn(),
			removeEventListener: vi.fn()
		}));
	});

	afterEach(() => {
		vi.unstubAllGlobals();
		vi.restoreAllMocks();
		address.params = {};
		navigation.goto.mockClear();
		navigation.arrived.length = 0;
	});

	const onleft = vi.fn();

	// A main screen of one line, and a panel that is a button for its Back,
	// named by what the panel is given.
	function show(opened?: string, lists: readonly List[] = [places]) {
		address.params = opened === undefined ? {} : { entity: opened };
		return render(MainAndPanel, {
			lists,
			entities: [inn, mill],
			opened,
			home: '#/',
			onleft,
			top: createRawSnippet(() => ({ render: () => '<p>the bar</p>' })),
			main: createRawSnippet((shown: () => Entity | undefined) => ({
				render: () => '<p></p>',
				setup: (line) => {
					$effect(() => {
						line.textContent = `the lists, with ${shown()?.id ?? 'none'} opened`;
					});
				}
			})),
			panel: createRawSnippet(
				(
					shown: () => { entity: Entity; listName: string },
					beside: () => boolean,
					onback: () => () => void
				) => ({
					render: () => '<button></button>',
					setup: (button) => {
						$effect(() => {
							const { entity, listName } = shown();
							button.textContent = `${entity.title} in ${listName}${beside() ? ', beside' : ''}`;
						});
						button.addEventListener('click', onback());
					}
				})
			)
		});
	}

	/** Whether the main screen can be reached: nothing that holds it is inert. */
	function mainInReach(): boolean {
		let element: HTMLElement | null = screen.getByText(/^the lists/);
		while (element && !element.inert) element = element.parentElement;
		return element === null;
	}

	/** Ends a navigation to the address now, from where the page was before. */
	function arrive(from: { entity?: string } | null, type: string, delta?: number): void {
		for (const callback of navigation.arrived)
			callback({ from: from && { route: address.route, params: from }, type, delta });
	}

	it('covers the main screen with the panel on a phone, and keeps it out of reach', () => {
		show('inn');

		expect(screen.getByRole('button', { name: 'The Bitter Cup in Places' })).toBeTruthy();
		expect(mainInReach()).toBe(false);
	});

	it('shows the main screen alone on a phone before an entity is chosen', () => {
		show();

		expect(mainInReach()).toBe(true);
		expect(screen.queryByText(m.pane_choose())).toBeNull();
	});

	it.each([
		['no entity has that identity', 'nobody', [places]],
		['its list is not shown', 'inn', [{ ...places, id: 'quests' }]]
	])('shows the main screen alone when the address names an entity and %s', (_, id, lists) => {
		show(id, lists);

		expect(screen.getByText('the lists, with none opened')).toBeTruthy();
		expect(mainInReach()).toBe(true);
		expect(screen.queryByRole('button')).toBeNull();
	});

	it('puts the panel beside the main screen from 840 px, and leaves that in reach', () => {
		windowWidth = 840;
		show('inn');

		expect(screen.getByRole('button', { name: 'The Bitter Cup in Places, beside' })).toBeTruthy();
		expect(mainInReach()).toBe(true);
		expect(screen.queryByText(m.pane_choose())).toBeNull();
	});

	it('says what to do in the pane before an entity is chosen', () => {
		windowWidth = 840;
		show();

		expect(screen.getByText(m.pane_choose())).toBeTruthy();
	});

	it('asks to choose nothing while there is no list to choose from', () => {
		windowWidth = 840;
		show(undefined, []);

		expect(screen.queryByText(m.pane_choose())).toBeNull();
	});

	it('changes the panel in place when its entity is read again, and starts afresh for another', async () => {
		const { rerender } = show('inn');
		const panel = screen.getByRole('button');
		panel.focus();

		await rerender({ entities: [{ ...inn, title: 'The Sweet Cup' }, mill] });
		expect(screen.getByRole('button', { name: 'The Sweet Cup in Places' })).toBe(panel);
		expect(document.activeElement).toBe(panel);

		await rerender({ opened: 'mill' });
		expect(screen.getByRole('button', { name: 'The Old Mill in Places' })).not.toBe(panel);
	});

	// A row's link, and the browser's forward from the main screen, each leave the main screen behind the panel.
	it.each([
		['a row opened the panel', 'link', undefined],
		["the browser's forward brought it back", 'popstate', 1]
	])('goes back in the history to the main screen when %s', async (_, type, delta) => {
		const back = vi.spyOn(history, 'back').mockImplementation(() => undefined);
		show('inn');
		arrive({}, type, delta);

		await fireEvent.click(screen.getByRole('button'));

		expect(back).toHaveBeenCalledOnce();
		expect(navigation.goto).not.toHaveBeenCalled();
	});

	it.each([
		['the app opened on the panel', null, 'enter', undefined],
		['another panel was open before', { entity: 'mill' }, 'link', undefined],
		["the browser's back brought it", {}, 'popstate', -1]
	])(
		"goes to the main screen in the panel's place in the history when %s",
		async (_, from, type, delta) => {
			show('inn');
			arrive(from, type, delta);

			await fireEvent.click(screen.getByRole('button'));

			expect(navigation.goto).toHaveBeenCalledExactlyOnceWith('#/', { replace: true });
		}
	);

	it('says which panel was left once the main screen shows again', () => {
		show();

		arrive({ entity: 'inn' }, 'popstate', -1);

		expect(onleft).toHaveBeenCalledExactlyOnceWith('inn');
	});
});
