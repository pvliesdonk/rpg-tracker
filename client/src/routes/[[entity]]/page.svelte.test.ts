// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { cleanup, fireEvent, render, screen, within } from '@testing-library/svelte';
import { flushSync } from 'svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { Answer, User, VersionInfo } from '#lib/api/client.ts';
import { login } from '#lib/login.svelte.ts';
import { m } from '#lib/paraglide/messages.js';
import { saltRoad, serving } from '../../../tests/support/campaign.ts';
import { arrive, navigation, resetNavigation, state } from '../../../tests/support/navigation.ts';
import { notLoggedIn } from '../../../tests/support/problems.ts';
import Page from './+page.svelte';

const zoe = Promise.resolve<Answer<User>>({ ok: true, value: { name: 'Zoë' } });

function renderWith(
	version: Promise<Answer<VersionInfo>>,
	me: Promise<Answer<User>> = zoe,
	params: { entity?: string } = {}
) {
	// The page reads only its own data; the rest of PageProps is SvelteKit's.
	return render(Page, { props: { data: { version, me }, params } });
}

/** The page at an entity's address, #/<its id>. */
function renderAt(entity: string) {
	return renderWith(answered, zoe, { entity });
}

// The name, the version and Log out are in the top bar's menu, which is
// closed: jsdom implements no popover, so it cannot open it, and a role query
// has to include what is hidden.
const inMenu = { hidden: true };

const answered = Promise.resolve<Answer<VersionInfo>>({
	ok: true,
	value: { name: 'Whatshisname', version: '1.2.3' }
});

vi.mock(
	'$app/navigation',
	async () => (await import('../../../tests/support/navigation.ts')).navigation
);
vi.mock('$app/state', async () => (await import('../../../tests/support/navigation.ts')).state);

describe('the page', { tags: ['medium'] }, () => {
	beforeEach(() => {
		resetNavigation('/[[entity]]');
		// m3-svelte's tabs move their indicator with element.animate, which jsdom has not got.
		Element.prototype.animate = vi.fn();
		// Nor does it scroll, or have media queries: the window is a phone's.
		Element.prototype.scrollTo = vi.fn();
		vi.stubGlobal('matchMedia', () => ({
			matches: false,
			addEventListener: vi.fn(),
			removeEventListener: vi.fn()
		}));
		vi.stubEnv('VITE_API_BASE_URL', 'http://api.test');
		vi.stubGlobal('fetch', serving(saltRoad()));
	});
	afterEach(() => {
		// First, so that no page left on the screen follows what is taken away below.
		cleanup();
		// @ts-expect-error -- jsdom's Element has no animate of its own; the stub goes with the test.
		delete Element.prototype.animate;
		// @ts-expect-error -- nor a scrollTo that scrolls; the stub goes with the test.
		delete Element.prototype.scrollTo;
		login.ended = false;
		login.loggedOut = false;
		vi.unstubAllGlobals();
		vi.unstubAllEnvs();
	});

	it("is headed by the notebook's name until the campaign is read, and then by the campaign's", async () => {
		renderWith(answered);

		const heading = screen.getByRole('heading', { level: 1 });
		expect(heading.textContent).toBe('Whatshisname');
		await vi.waitFor(() => {
			expect(heading.textContent).toBe('The Salt Road');
		});
	});

	it("opens on the campaign's first list, with its lists in use as tabs", async () => {
		renderWith(answered);

		const tabs = await screen.findAllByRole('radio');
		expect(tabs.map((tab) => tab.getAttribute('value'))).toEqual(['quests', 'places']);
		expect(screen.getByRole('radio', { name: 'Quests' })).toHaveProperty('checked', true);
		const quests = within(screen.getByRole('list', { name: 'Quests' }));
		expect(quests.getAllByRole('listitem').map((row) => row.textContent.trim())).toEqual([
			'Find the ferryman'
		]);
	});

	it("links each row to its entity's address, and offers no ＋", async () => {
		renderWith(answered);

		const row = await screen.findByRole('link', { name: 'Find the ferryman' });
		expect(row.getAttribute('href')).toBe('#/ferryman');
		expect(screen.queryByRole('button', { name: m.add_entity() })).toBeNull();
	});

	it("shows the entity its address names in a panel: its list's name, title and summary", async () => {
		renderAt('inn');

		const panel = within(await screen.findByRole('article', { name: 'The Bitter Cup' }));
		expect(panel.getByText('Places')).toBeTruthy();
		expect(panel.getByText('The only inn.')).toBeTruthy();
		// Its row is marked, in the list that came into view with it.
		expect(document.querySelector('a[aria-current="page"]')?.getAttribute('href')).toBe('#/inn');
	});

	it('offers nothing in the panel that it cannot do yet, and says nothing of a journal', async () => {
		renderAt('inn');

		const panel = within(await screen.findByRole('article'));
		expect(panel.getAllByRole('button').map((each) => each.getAttribute('aria-label'))).toEqual([
			m.panel_back({ list: 'Places' })
		]);
		expect(panel.queryByRole('textbox')).toBeNull();
		expect(panel.queryByText(m.panel_no_entries())).toBeNull();
	});

	it("goes from the panel's Back to the campaign's lists", async () => {
		renderAt('inn');

		await fireEvent.click(
			await screen.findByRole('button', { name: m.panel_back({ list: 'Places' }) })
		);

		expect(navigation.goto).toHaveBeenCalledExactlyOnceWith('#/', { replace: true });
	});

	it('gives focus back to the row of the panel it leaves', async () => {
		renderWith(answered);
		const row = await screen.findByRole('link', { name: 'Find the ferryman' });

		arrive({ from: { ...state.page, params: { entity: 'ferryman' } }, type: 'popstate' });

		expect(document.activeElement).toBe(row);
	});

	it.each([
		['no entity', 'nobody'],
		['an entity in an archived list', 'well']
	])('says so over the lists when its address names %s', async (_, entity) => {
		renderAt(entity);

		expect(await screen.findByText(m.entity_not_there())).toBeTruthy();
		expect(screen.getByRole('link', { name: 'Find the ferryman' })).toBeTruthy();
		expect(screen.queryByRole('article')).toBeNull();
	});

	it('says it is reading the campaign until the server answers, and not that an entity is not there', () => {
		vi.stubGlobal('fetch', () => new Promise(() => undefined));
		renderAt('inn');

		expect(screen.getByText(m.campaign_reading())).toBeTruthy();
		expect(screen.queryByText(m.entity_not_there())).toBeNull();
		expect(screen.queryByRole('alert')).toBeNull();
	});

	// Each reason has its words where the menu says why there is no version.
	it('says the campaign could not be read, and why, and not that an entity is not there', async () => {
		vi.stubGlobal('fetch', () => Promise.reject(new TypeError('refused')));
		renderAt('inn');

		const alert = await screen.findByRole('alert');
		expect(alert.textContent).toContain(`${m.campaign_not_read()} ${m.server_unreachable()}`);
		expect(screen.queryByText(m.entity_not_there())).toBeNull();
		expect(screen.queryByText(m.campaign_reading())).toBeNull();
	});

	it('reads the campaign again when asked to try again, and puts focus where it then shows', async () => {
		let down = true;
		vi.stubGlobal(
			'fetch',
			serving(saltRoad(), () => (down ? new Response(null, { status: 503 }) : undefined))
		);
		renderWith(answered);
		const again = await screen.findByRole('button', { name: m.campaign_try_again() });
		down = false;
		again.focus();

		await fireEvent.click(again);

		expect(await screen.findByText('Find the ferryman')).toBeTruthy();
		expect(screen.queryByRole('alert')).toBeNull();
		await vi.waitFor(() => {
			expect(document.activeElement).toBe(screen.getByRole('main'));
		});
	});

	it('keeps Try again and its focus while it reads and when that fails too, which it says anew', async () => {
		vi.stubGlobal('fetch', () => Promise.reject(new TypeError('refused')));
		renderWith(answered);
		const again = await screen.findByRole('button', { name: m.campaign_try_again() });
		const firstAlert = screen.getByRole('alert');
		again.focus();

		await fireEvent.click(again);

		expect(screen.getByText(m.campaign_reading())).toBeTruthy();
		expect(screen.queryByRole('alert')).toBeNull();
		expect(document.activeElement).toBe(again);
		// A new alert, not the old one: that is what a screen reader announces.
		expect(await screen.findByRole('alert')).not.toBe(firstAlert);
		expect(document.activeElement).toBe(again);
	});

	it('says it is asking the server until the server answers', () => {
		renderWith(new Promise(() => undefined));

		expect(screen.getByRole('status', inMenu).textContent.trim()).toBe(m.server_asking());
	});

	it("shows the server's name and version once it answers", async () => {
		renderWith(answered);

		expect((await screen.findByText('Server: Whatshisname 1.2.3')).getAttribute('role')).toBe(
			'status'
		);
	});

	it('says so when the server could not be reached', async () => {
		renderWith(Promise.resolve({ ok: false, reason: 'unreachable' }));

		expect(await screen.findByText('The server did not answer.')).toBeTruthy();
	});

	it('names the error status the server answered with', async () => {
		renderWith(Promise.resolve({ ok: false, reason: 'status', status: 503 }));

		expect(await screen.findByText('The server answered with error 503.')).toBeTruthy();
	});

	it('says so when the answer could not be read', async () => {
		renderWith(Promise.resolve({ ok: false, reason: 'unreadable' }));

		expect(await screen.findByText(m.server_unreadable())).toBeTruthy();
	});

	it('shows the name the user is logged in as', async () => {
		renderWith(answered);

		expect(await screen.findByText('Logged in as Zoë')).toBeTruthy();
	});

	it('leaves an ended login to the layout, naming no error and no name', async () => {
		vi.stubGlobal('fetch', () => Promise.resolve(notLoggedIn()));
		const ended = Promise.resolve<Answer<never>>({ ok: false, reason: 'login-ended' });
		renderWith(ended, ended);
		await vi.waitFor(() => {
			expect(login.ended).toBe(true);
		});
		flushSync();

		const texts = [
			screen.getByRole('status', inMenu),
			...screen.getAllByRole('paragraph', inMenu)
		].map((p) => p.textContent.trim());
		expect(texts.filter((text) => text !== '')).toEqual([]);
		expect(screen.queryByRole('alert')).toBeNull();
		expect(screen.queryByRole('button', { name: m.campaign_try_again() })).toBeNull();
	});

	it('stops naming who is logged in once a later call finds the login ended', async () => {
		renderWith(answered);
		await screen.findByText('Logged in as Zoë');

		login.ended = true;
		flushSync();

		expect(screen.queryByText('Logged in as Zoë')).toBeNull();
	});

	it('says it could not learn who is logged in on any other failure', async () => {
		renderWith(answered, Promise.resolve({ ok: false, reason: 'unreachable' }));

		expect(await screen.findByText(m.me_unknown())).toBeTruthy();
	});

	it('offers to log out while someone is logged in', async () => {
		renderWith(answered);

		expect(await screen.findByRole('button', { name: m.log_out(), ...inMenu })).toBeTruthy();
	});

	it('offers no logout once the login has ended', async () => {
		renderWith(answered);
		await screen.findByRole('button', { name: m.log_out(), ...inMenu });

		login.ended = true;
		flushSync();

		expect(screen.queryByRole('button', { name: m.log_out(), ...inMenu })).toBeNull();
	});

	it('offers no logout when it does not know who is logged in', async () => {
		renderWith(answered, Promise.resolve({ ok: false, reason: 'unreachable' }));
		await screen.findByText(m.me_unknown());

		expect(screen.queryByRole('button', { name: m.log_out(), ...inMenu })).toBeNull();
	});

	it('logs out when asked, and then names nobody', async () => {
		const asked = answerLogOut(() => new Response(null, { status: 204 }));
		renderWith(answered);

		await fireEvent.click(await screen.findByRole('button', { name: m.log_out(), ...inMenu }));

		await vi.waitFor(() => {
			expect(login.loggedOut).toBe(true);
		});
		expect(asked).toEqual([['POST', '/api/logout']]);
		expect(screen.queryByText('Logged in as Zoë')).toBeNull();
	});

	it('takes the campaign off the screen once someone has logged out', async () => {
		renderWith(answered);
		await screen.findByText('Find the ferryman');

		login.ended = true;
		login.loggedOut = true;
		flushSync();

		expect(screen.queryByText('Find the ferryman')).toBeNull();
		expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(m.app_title());
	});

	it('takes the panel off the screen once someone has logged out, and does not call it missing', async () => {
		renderAt('inn');
		await screen.findByRole('article');

		login.ended = true;
		login.loggedOut = true;
		flushSync();

		expect(screen.queryByText('The Bitter Cup')).toBeNull();
		expect(screen.queryByText(m.entity_not_there())).toBeNull();
	});

	it('keeps the campaign on the screen when the login ends on its own', async () => {
		renderWith(answered);
		await screen.findByText('Find the ferryman');

		login.ended = true;
		flushSync();

		expect(screen.getByText('Find the ferryman')).toBeTruthy();
	});

	it('says logging out is not possible when this login has no logout', async () => {
		answerLogOut(() => new Response(null, { status: 404 }));
		renderWith(answered);

		await fireEvent.click(await screen.findByRole('button', { name: m.log_out(), ...inMenu }));

		expect((await screen.findByRole('alert')).textContent).toBe(m.log_out_not_possible());
		expect(login.ended).toBe(false);
	});

	it('says the user is still logged in when the server could not end the login session', async () => {
		answerLogOut(() => new Response(null, { status: 503 }));
		renderWith(answered);

		await fireEvent.click(await screen.findByRole('button', { name: m.log_out(), ...inMenu }));

		expect((await screen.findByRole('alert')).textContent).toBe(
			'Logging out failed. You are still logged in.'
		);
		expect(login.ended).toBe(false);
	});

	it('says logging out failed on any other failure', async () => {
		answerLogOut(() => new Response(null, { status: 500 }));
		renderWith(answered);

		await fireEvent.click(await screen.findByRole('button', { name: m.log_out(), ...inMenu }));

		expect((await screen.findByRole('alert')).textContent).toBe(m.log_out_failed());
	});

	it('clears what a failed logout said when someone tries again', async () => {
		answerLogOut(() => new Response(null, { status: 500 }));
		renderWith(answered);
		const logOutButton = await screen.findByRole('button', { name: m.log_out(), ...inMenu });
		await fireEvent.click(logOutButton);
		await screen.findByRole('alert');
		vi.stubGlobal('fetch', () => new Promise(() => undefined));

		await fireEvent.click(logOutButton);

		expect(screen.queryByRole('alert')).toBeNull();
	});

	it('leaves an ended login to the layout when logging out finds it ended', async () => {
		answerLogOut(notLoggedIn);
		renderWith(answered);

		await fireEvent.click(await screen.findByRole('button', { name: m.log_out(), ...inMenu }));

		await vi.waitFor(() => {
			expect(login.ended).toBe(true);
		});
		expect(login.loggedOut).toBe(false);
		expect(screen.queryByRole('alert')).toBeNull();
	});
});

/** Answer the logout with what `answer` makes, keeping each call's method and path. */
function answerLogOut(answer: () => Response): string[][] {
	const asked: string[][] = [];
	const campaign = serving(saltRoad());
	vi.stubGlobal('fetch', (request: Request) => {
		const { pathname } = new URL(request.url);
		if (pathname !== '/api/logout') return campaign(request);
		asked.push([request.method, pathname]);
		return Promise.resolve(answer());
	});
	return asked;
}
