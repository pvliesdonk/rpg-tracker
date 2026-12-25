// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { fireEvent, render, screen, within } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, onTestFinished, vi } from 'vitest';
import { standInForDialogs } from '../../../../tests/support/dialog.ts';
import { m } from '#lib/paraglide/messages.js';
import { sampleCampaign } from '#lib/sample/campaign.ts';
import Page from './+page.svelte';

// The address the page is at: #/sample, or an entity's #/sample/<id>.
const address = vi.hoisted((): { params: { entity?: string }; route: { id: string } } => ({
	params: {},
	route: { id: '/sample/[[entity]]' }
}));
vi.mock('$app/state', () => ({ page: address }));
// The page's afterNavigate callbacks, called as SvelteKit calls them once a navigation ends.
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
// What a test changes in the sample's campaign, as the server would give another state.
const sample = vi.hoisted(() => ({ changes: {} }));
vi.mock('#lib/sample/campaign.ts', async (importOriginal) => {
	const real = await importOriginal<typeof import('#lib/sample/campaign.ts')>();
	return {
		get sampleCampaign() {
			return { ...real.sampleCampaign, ...sample.changes };
		}
	};
});

describe("the sample's page", { tags: ['medium'] }, () => {
	// Less than 20 hours after session 3 started: a new entry goes into it, and nothing asks.
	function inSession(): void {
		sample.changes = { entrySession: 3, askSession: undefined };
	}

	// The window's width, as the page's media queries read it: a phone's unless a test says wider.
	let windowWidth = 412;

	// jsdom has no Web Animations, does not scroll and has no media queries: the
	// main screen's tabs animate, ask for reduced motion, and scroll to the list
	// of the entity in view; the page asks whether the window is 840 px wide.
	beforeEach(() => {
		windowWidth = 412;
		Element.prototype.animate = vi.fn();
		Element.prototype.scrollTo = vi.fn();
		vi.stubGlobal('matchMedia', (query: string) => ({
			matches: query === '(min-width: 840px)' && windowWidth >= 840,
			addEventListener: vi.fn(),
			removeEventListener: vi.fn()
		}));
	});

	afterEach(() => {
		// @ts-expect-error -- jsdom's Element has no animate of its own; the stub goes with the test.
		delete Element.prototype.animate;
		// @ts-expect-error -- nor a scrollTo that scrolls; the stub goes with the test.
		delete Element.prototype.scrollTo;
		vi.unstubAllGlobals();
		sample.changes = {};
		address.params = {};
		navigation.goto.mockClear();
		navigation.arrived.length = 0;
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

	it("adds to the entry of the campaign's session from the panel's bar", () => {
		inSession();
		address.params = { entity: 'brackwater' };
		render(Page);

		expect(screen.getByRole('textbox', { name: m.bar_label() }).getAttribute('placeholder')).toBe(
			m.bar_placeholder({ number: sampleCampaign.entrySession ?? 0 })
		);
	});

	it('marks the row of the entity whose panel is in view, in its list', () => {
		address.params = { entity: 'brackwater' };
		const { container } = render(Page);

		const marked = container.querySelectorAll('a[aria-current="page"]');
		expect([...marked].map((link) => link.getAttribute('data-entity'))).toEqual(['brackwater']);
		expect(screen.getByRole('radio', { name: 'Places' })).toHaveProperty('checked', true);
	});

	it('shows the main screen alone for an address that names no entity of the sample', () => {
		address.params = { entity: 'nobody' };
		const { container } = render(Page);

		expect(screen.queryByRole('article')).toBeNull();
		expect(container.querySelector<HTMLElement>('.screen')?.inert).toBe(false);
	});

	/** Ends a navigation to the page's address now, from where the page was before. */
	function arrive(from: { entity?: string } | null, type: string, delta?: number): void {
		for (const callback of navigation.arrived)
			callback({
				from: from && { route: { id: '/sample/[[entity]]' }, params: from },
				type,
				delta
			});
	}

	/** Stands in for the browser's history.back, for this test only. */
	function spyOnBack() {
		const back = vi.spyOn(history, 'back').mockImplementation(() => undefined);
		onTestFinished(() => {
			back.mockRestore();
		});
		return back;
	}

	// A row's link, and the browser's forward from the main screen, each leave the main screen behind the panel.
	for (const [way, type, delta] of [
		['a row opened the panel', 'link', undefined],
		["the browser's forward brought it back", 'popstate', 1]
	] as const) {
		it(`goes back in the history to the main screen when ${way}`, async () => {
			address.params = { entity: 'brackwater' };
			render(Page);
			const back = spyOnBack();
			arrive({}, type, delta);

			await fireEvent.click(screen.getByRole('button', { name: m.panel_back({ list: 'Places' }) }));

			expect(back).toHaveBeenCalledOnce();
			expect(navigation.goto).not.toHaveBeenCalled();
		});
	}

	it('gives focus back to the row of the panel it leaves', () => {
		render(Page);

		arrive({ entity: 'find-the-ferryman' }, 'popstate');

		expect(document.activeElement).toBe(
			screen.getByRole('link', { name: /^Find the missing ferryman/ })
		);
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
		expect(screen.getByRole('list', { name: first.name }).children).toHaveLength(
			sampleCampaign.entities.filter((entity) => entity.list_id === first.id).length
		);
	});

	it('opens the sheet from ＋ on the first list, and takes it away once closed', async () => {
		inSession();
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

	it("opens the session sheet on the campaign's latest session from the top bar", async () => {
		inSession();
		const takeAway = standInForDialogs();
		try {
			render(Page);
			const latest = sampleCampaign.sessions.at(-1);
			if (!latest) throw new Error('the sample has no session');

			await fireEvent.click(
				screen.getByRole('button', { name: m.session_name({ number: latest.number }) })
			);
			expect(
				screen.getByRole('dialog', { name: m.session_name({ number: latest.number }) })
			).toBeTruthy();
			// The campaign gives a session for a new entry, so the sheet says entries go into it.
			expect(screen.getByText(m.session_takes_entries())).toBeTruthy();
			// The number the campaign gives a session started now, not one the page works out.
			expect(
				screen.getByRole('button', {
					name: m.session_start({ number: sampleCampaign.nextSession })
				})
			).toBeTruthy();

			await fireEvent.click(screen.getByRole('button', { name: m.session_close() }));
			expect(screen.queryByRole('dialog')).toBeNull();
		} finally {
			takeAway();
		}
	});

	it('a start from the session sheet settles where this phone adds, as the question does', async () => {
		address.params = { entity: 'brackwater' };
		const takeAway = standInForDialogs();
		onTestFinished(takeAway);
		render(Page);
		const next = sampleCampaign.nextSession;

		await fireEvent.click(screen.getByRole('button', { name: m.session_name({ number: 3 }) }));
		const sheet = within(screen.getByRole('dialog'));
		await fireEvent.click(sheet.getByRole('button', { name: m.session_start({ number: next }) }));
		await fireEvent.click(sheet.getByRole('button', { name: m.session_start({ number: next }) }));

		expect(screen.getByRole('textbox', { name: m.bar_label() }).getAttribute('placeholder')).toBe(
			m.bar_placeholder({ number: next })
		);
		await fireEvent.click(screen.getByRole('button', { name: m.add_entity() }));
		expect(screen.getByText(m.sheet_session({ number: next }))).toBeTruthy();
		await fireEvent.click(screen.getByRole('button', { name: m.sheet_cancel() }));
		await fireEvent.click(screen.getByRole('button', { name: m.session_name({ number: 3 }) }));
		expect(screen.queryByText(m.session_takes_entries())).toBeNull();
	});

	describe('from 840 px wide', () => {
		it('puts the panel beside the list, with no Back, and leaves the list in reach', () => {
			windowWidth = 1280;
			address.params = { entity: 'brackwater' };
			const { container } = render(Page);

			expect(screen.getByRole('article', { name: 'Brackwater' })).toBeTruthy();
			expect(screen.queryByRole('button', { name: m.panel_back({ list: 'Places' }) })).toBeNull();
			const list = container.querySelector<HTMLElement>('.screen');
			expect(list?.inert).toBe(false);
			expect(list?.classList.contains('covered')).toBe(false);
			expect(screen.queryByText(m.pane_choose())).toBeNull();
		});

		it('says what to do in the pane before an entity is chosen', () => {
			windowWidth = 1280;
			render(Page);

			expect(screen.getByText(m.pane_choose())).toBeTruthy();
			expect(screen.queryByRole('article')).toBeNull();
		});

		it('shows no such pane on a phone, where the main screen is alone', () => {
			render(Page);

			expect(screen.queryByText(m.pane_choose())).toBeNull();
		});
	});

	describe('a while after the latest session started', () => {
		// The server asks about session 3, and gives no session for a new entry.
		function asking(): void {
			sample.changes = { entrySession: undefined, askSession: 3 };
		}

		it.each([
			[m.session_add({ number: 3 }), 3, true],
			[m.session_start({ number: 4 }), 4, false]
		])(
			'asks on the sheet, and the answer %s settles where this phone adds',
			async (answer, session, intoLatest) => {
				asking();
				address.params = { entity: 'brackwater' };
				const takeAway = standInForDialogs();
				onTestFinished(takeAway);
				render(Page);

				await fireEvent.click(screen.getByRole('button', { name: m.add_entity() }));
				await fireEvent.click(
					within(screen.getByRole('dialog')).getByRole('button', { name: answer })
				);

				// The question is answered for every place this phone adds from.
				expect(screen.queryByRole('button', { name: answer })).toBeNull();
				expect(screen.getByText(m.sheet_session({ number: session }))).toBeTruthy();
				expect(
					screen.getByRole('textbox', { name: m.bar_label() }).getAttribute('placeholder')
				).toBe(m.bar_placeholder({ number: session }));
				await fireEvent.click(screen.getByRole('button', { name: m.sheet_cancel() }));
				await fireEvent.click(screen.getByRole('button', { name: m.session_name({ number: 3 }) }));
				expect(screen.queryByText(m.session_takes_entries()) !== null).toBe(intoLatest);
			}
		);

		it("asks in the panel's bar, and the answer there settles the sheet too", async () => {
			asking();
			address.params = { entity: 'brackwater' };
			const takeAway = standInForDialogs();
			onTestFinished(takeAway);
			render(Page);
			const field = screen.getByRole('textbox', { name: m.bar_label() });
			expect(field.getAttribute('placeholder')).toBe(m.bar_placeholder_asking());

			await fireEvent.click(screen.getByRole('button', { name: m.session_add({ number: 3 }) }));

			expect(field.getAttribute('placeholder')).toBe(m.bar_placeholder({ number: 3 }));
			await fireEvent.click(screen.getByRole('button', { name: m.add_entity() }));
			expect(screen.queryByRole('button', { name: m.session_add({ number: 3 }) })).toBeNull();
			expect(screen.getByText(m.sheet_session({ number: 3 }))).toBeTruthy();
		});
	});
});
