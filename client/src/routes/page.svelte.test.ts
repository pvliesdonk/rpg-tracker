// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { render, screen } from '@testing-library/svelte';
import { flushSync } from 'svelte';
import { afterEach, describe, expect, it } from 'vitest';
import type { Answer, Person, VersionInfo } from '#lib/api/client.ts';
import { login } from '#lib/login.svelte.ts';
import { m } from '#lib/paraglide/messages.js';
import Page from './+page.svelte';

const zoe = Promise.resolve<Answer<Person>>({ ok: true, value: { name: 'Zoë' } });

function renderWith(version: Promise<Answer<VersionInfo>>, me: Promise<Answer<Person>> = zoe) {
	// The page reads only its own data; the rest of PageProps is SvelteKit's.
	return render(Page, { props: { data: { version, me }, params: {} } });
}

const answered = Promise.resolve<Answer<VersionInfo>>({
	ok: true,
	value: { name: 'rpg-tracker', version: '1.2.3' }
});

describe('the page', { tags: ['medium'] }, () => {
	afterEach(() => {
		login.ended = false;
	});

	it('shows its title from the message catalogue', () => {
		renderWith(answered);

		const heading = screen.getByRole('heading', { level: 1 });
		expect(heading.textContent).toBe('Party notebook');
		expect(heading.textContent).toBe(m.app_title());
	});

	it('lists the purse totals of its example', () => {
		renderWith(answered);

		const lines = screen.getAllByRole('listitem').map((item) => item.textContent);
		expect(lines).toEqual(['9 gp', '5 sp', '40 cp']);
	});

	it('says it is asking the server until the server answers', () => {
		renderWith(new Promise(() => undefined));

		expect(screen.getByRole('status').textContent.trim()).toBe(m.server_asking());
	});

	it("shows the server's name and version once it answers", async () => {
		renderWith(answered);

		expect((await screen.findByText('Server: rpg-tracker 1.2.3')).getAttribute('role')).toBe(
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

	it('shows the name the person is logged in as', async () => {
		renderWith(answered);

		expect(await screen.findByText('Logged in as Zoë')).toBeTruthy();
	});

	it('leaves an ended login to the layout, naming no error and no name', async () => {
		const ended = Promise.resolve<Answer<never>>({ ok: false, reason: 'login-ended' });
		renderWith(ended, ended);
		await ended;

		const texts = [screen.getByRole('status'), ...screen.getAllByRole('paragraph')].map((p) =>
			p.textContent.trim()
		);
		expect(texts.filter((text) => text !== '')).toEqual([]);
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
});
