// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { afterEach, describe, expect, it } from 'vitest';
import { endLogin, keepPlace, login, onShownAgain, takePlace } from './login.svelte.ts';

/** A stand-in document: an event target whose visibility the test sets. */
function documentShowing(state: DocumentVisibilityState) {
	const target = new EventTarget() as EventTarget & { visibilityState: DocumentVisibilityState };
	target.visibilityState = state;
	return target;
}

function becomes(document: ReturnType<typeof documentShowing>, state: DocumentVisibilityState) {
	document.visibilityState = state;
	document.dispatchEvent(new Event('visibilitychange'));
}

describe('endLogin', { tags: ['small'] }, () => {
	afterEach(() => {
		login.ended = false;
	});

	it('marks the login as ended', () => {
		endLogin();

		expect(login.ended).toBe(true);
	});
});

describe('onShownAgain', { tags: ['small'] }, () => {
	it('checks each time the document is shown again, and not when it is hidden', () => {
		const document = documentShowing('visible');
		let checks = 0;
		onShownAgain(document as unknown as Document, () => (checks += 1));

		becomes(document, 'hidden');
		becomes(document, 'visible');
		becomes(document, 'hidden');
		becomes(document, 'visible');

		expect(checks).toBe(2);
	});

	it('stops checking once stopped', () => {
		const document = documentShowing('hidden');
		let checks = 0;
		const stop = onShownAgain(document as unknown as Document, () => (checks += 1));

		stop();
		becomes(document, 'visible');

		expect(checks).toBe(0);
	});
});

describe('keepPlace and takePlace', { tags: ['small'] }, () => {
	// Node's own in-memory sessionStorage, the browser's interface.
	afterEach(() => {
		sessionStorage.clear();
	});

	it('give back the place kept before the login, once', () => {
		keepPlace(sessionStorage, '#/campaigns/3');

		expect(takePlace(sessionStorage)).toBe('#/campaigns/3');
		expect(takePlace(sessionStorage)).toBeUndefined();
	});

	it('keep no place for a page outside the client’s router, and forget an older one', () => {
		keepPlace(sessionStorage, '#/campaigns/3');
		keepPlace(sessionStorage, '');

		expect(takePlace(sessionStorage)).toBeUndefined();
	});

	it('give back nothing but a #/ address, whatever the tab holds', () => {
		sessionStorage.setItem('whatshisname.place-before-login', 'https://elsewhere.example/');

		expect(takePlace(sessionStorage)).toBeUndefined();
		expect(sessionStorage.length).toBe(0);
	});
});
