// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// SvelteKit's router, for a component outside a started app. A test puts it in
// place itself, since vi.mock works only in the file that calls it:
//
//     vi.mock('$app/navigation', async () => (await import('.../navigation.ts')).navigation);
//     vi.mock('$app/state', async () => (await import('.../navigation.ts')).state);

import { onMount } from 'svelte';
import { vi } from 'vitest';

/** A place in the app: its route, and the entity its address names, if any. */
export interface Place {
	route: { id: string };
	params: { entity?: string };
}

type Arrived = (navigation: { from: Place | null; type: string; delta?: number }) => void;

type Leaving = (navigation: { to: Place | null }) => void;

const arrivals: Arrived[] = [];
const departures: Leaving[] = [];

/** Has a component be told while it is on the page, as SvelteKit does. */
function whileMounted<Callback>(callbacks: Callback[], callback: Callback): void {
	onMount(() => {
		callbacks.push(callback);
		return () => {
			callbacks.splice(callbacks.indexOf(callback), 1);
		};
	});
}

/** What stands in for $app/navigation; `goto` goes nowhere and keeps its calls, which Vitest clears before each test. */
export const navigation = {
	goto: vi.fn(() => Promise.resolve()),
	afterNavigate(callback: Arrived): void {
		whileMounted(arrivals, callback);
	},
	onNavigate(callback: Leaving): void {
		whileMounted(departures, callback);
	}
};

/** What stands in for $app/state: a test sets the place the page is at. */
export const state: { page: Place } = { page: { route: { id: '' }, params: {} } };

/** Starts a navigation to the address of an entity, or of none, as SvelteKit does before it changes the page. */
export function leaveFor(entity?: string): void {
	const to = { ...state.page, params: entity === undefined ? {} : { entity } };
	for (const callback of departures) callback({ to });
}

/** Ends a navigation to the present place, as SvelteKit tells the components on it. */
export function arrive(...[navigation]: Parameters<Arrived>): void {
	for (const callback of arrivals) callback(navigation);
}

/** Puts the router back as a test found it: on `route`, with no entity. */
export function resetNavigation(route: string): void {
	arrivals.length = 0;
	departures.length = 0;
	state.page = { route: { id: route }, params: {} };
}
