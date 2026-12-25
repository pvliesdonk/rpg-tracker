// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { render, screen } from '@testing-library/svelte';
import { createRawSnippet, flushSync } from 'svelte';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { goto } from '$app/navigation';
import { login } from '#lib/login.svelte.ts';
import { m } from '#lib/paraglide/messages.js';
import { notLoggedIn } from '../../tests/support/problems.ts';
import Layout from './+layout.svelte';

vi.mock('$app/navigation', () => ({ goto: vi.fn(() => Promise.resolve()) }));

describe('the layout', { tags: ['medium'] }, () => {
	const children = createRawSnippet(() => ({ render: () => '<p>the page</p>' }));

	afterEach(() => {
		login.ended = false;
		login.loggedOut = false;
		vi.unstubAllGlobals();
		vi.unstubAllEnvs();
		vi.restoreAllMocks();
		vi.mocked(goto).mockClear();
		sessionStorage.clear();
		location.hash = '';
	});

	it('renders the page inside it', () => {
		render(Layout, { data: {}, params: {}, children });

		expect(screen.getByText('the page')).toBeDefined();
	});

	it('titles the document from the message catalogue', () => {
		render(Layout, { data: {}, params: {}, children });

		expect(document.title).toBe('Whatshisname');
	});

	it('says nothing about the login while it lasts', () => {
		render(Layout, { data: {}, params: {}, children });

		expect(screen.queryByRole('alert')).toBeNull();
	});

	it('says the login has ended and offers a full page load to log in again', () => {
		render(Layout, { data: {}, params: {}, children });

		login.ended = true;
		flushSync();

		expect(screen.getByRole('alert').textContent).toContain(m.login_ended());
		const again = screen.getByRole('link', { name: m.login_again() });
		expect(again.getAttribute('href')).toBe('./');
		expect(again.hasAttribute('data-sveltekit-reload')).toBe(true);
	});

	it('says someone has logged out, and offers to log in again, after logging out', () => {
		render(Layout, { data: {}, params: {}, children });

		login.ended = true;
		login.loggedOut = true;
		flushSync();

		expect(screen.getByRole('alert').textContent).toContain(m.logged_out());
		expect(screen.getByRole('alert').textContent).not.toContain(m.login_ended());
		expect(screen.getByRole('link', { name: m.login_again() })).toBeTruthy();
	});

	it('asks who is logged in when the page is shown again, and says so when the login ended', async () => {
		vi.stubEnv('VITE_API_BASE_URL', 'http://api.test');
		const asked: string[] = [];
		vi.stubGlobal('fetch', (request: Request) => {
			asked.push(new URL(request.url).pathname);
			return Promise.resolve(notLoggedIn());
		});
		vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('visible');
		render(Layout, { data: {}, params: {}, children });

		document.dispatchEvent(new Event('visibilitychange'));

		expect(await screen.findByRole('alert')).toBeTruthy();
		expect(asked).toEqual(['/api/me']);
	});

	it('asks it, and offers to log in again, also in a browser that refuses to keep a place', async () => {
		vi.stubEnv('VITE_API_BASE_URL', 'http://api.test');
		vi.stubGlobal('fetch', () => Promise.resolve(notLoggedIn()));
		vi.spyOn(globalThis, 'sessionStorage', 'get').mockImplementation(() => {
			throw new DOMException('refused', 'SecurityError');
		});
		vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('visible');
		const failed = vi.fn((event: ErrorEvent) => {
			event.preventDefault();
		});
		window.addEventListener('error', failed);
		render(Layout, { data: {}, params: {}, children });

		document.dispatchEvent(new Event('visibilitychange'));
		const again = await screen.findByRole('link', { name: m.login_again() });
		// The full page load itself is the browser's; only the click's handler runs.
		again.addEventListener('click', (event) => {
			event.preventDefault();
		});
		again.click();

		expect(failed).not.toHaveBeenCalled();
		window.removeEventListener('error', failed);
	});

	it('asks nothing more once the login has ended', () => {
		const asked: string[] = [];
		vi.stubGlobal('fetch', (request: Request) => {
			asked.push(request.url);
			return Promise.resolve(notLoggedIn());
		});
		vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('visible');
		render(Layout, { data: {}, params: {}, children });
		login.ended = true;

		document.dispatchEvent(new Event('visibilitychange'));

		expect(asked).toEqual([]);
	});

	it('keeps the page’s place when someone goes to log in again', () => {
		location.hash = '#/campaigns/3';
		render(Layout, { data: {}, params: {}, children });
		login.ended = true;
		flushSync();
		const again = screen.getByRole('link', { name: m.login_again() });
		// The full page load itself is the browser's; only the click's handler runs.
		again.addEventListener('click', (event) => {
			event.preventDefault();
		});

		again.click();

		expect(sessionStorage.getItem('whatshisname.place-before-login')).toBe('#/campaigns/3');
	});

	it('goes back to the kept place after the login, replacing the front page', () => {
		sessionStorage.setItem('whatshisname.place-before-login', '#/campaigns/3');

		render(Layout, { data: {}, params: {}, children });

		expect(vi.mocked(goto).mock.calls).toEqual([['#/campaigns/3', { replace: true }]]);
	});

	it('goes nowhere when no place was kept', () => {
		render(Layout, { data: {}, params: {}, children });

		expect(vi.mocked(goto)).not.toHaveBeenCalled();
	});

	it('goes nowhere when the page is already at the kept place', () => {
		location.hash = '#/campaigns/3';
		sessionStorage.setItem('whatshisname.place-before-login', '#/campaigns/3');

		render(Layout, { data: {}, params: {}, children });

		expect(vi.mocked(goto)).not.toHaveBeenCalled();
	});
});
