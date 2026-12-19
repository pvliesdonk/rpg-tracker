// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { afterEach, describe, expect, it } from 'vitest';
import { endLogin, login, onShownAgain } from './login.svelte.ts';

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
