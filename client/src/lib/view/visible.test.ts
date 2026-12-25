// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { afterEach, describe, expect, it } from 'vitest';
import { FakeVisualViewport as Viewport } from '../../../tests/support/viewport.ts';
import { followVisualViewport, letKeyboardResizePage } from './visible.ts';

function sheet(): HTMLElement {
	// A plain box: jsdom does not focus a field inside a dialog that is not open.
	const element = document.createElement('div');
	element.innerHTML = '<input aria-label="Title"><textarea aria-label="First entry"></textarea>';
	document.body.append(element);
	return element;
}

function placing(element: HTMLElement): { height: string; bottom: string } {
	return {
		height: element.style.getPropertyValue('--visible-height'),
		bottom: element.style.getPropertyValue('--visible-bottom')
	};
}

describe('following the visual viewport', { tags: ['medium'] }, () => {
	afterEach(() => {
		document.body.replaceChildren();
	});

	it('places the box in the whole window while nothing covers it', () => {
		const element = sheet();

		followVisualViewport(element, { innerHeight: 839, visualViewport: new Viewport(839) });

		expect(placing(element)).toEqual({ height: '839px', bottom: '0px' });
	});

	it('lifts the box above the keyboard once it shrinks the visual viewport', () => {
		const element = sheet();
		const viewport = new Viewport(839);
		followVisualViewport(element, { innerHeight: 839, visualViewport: viewport });

		viewport.move(500, 0, 'resize');

		expect(placing(element)).toEqual({ height: '500px', bottom: '339px' });
	});

	it('follows the visual viewport as the browser pans it', () => {
		const element = sheet();
		const viewport = new Viewport(500);
		followVisualViewport(element, { innerHeight: 839, visualViewport: viewport });

		viewport.move(500, 200, 'scroll');

		expect(placing(element)).toEqual({ height: '500px', bottom: '139px' });
	});

	it('brings the focused field back into view once the box has moved', () => {
		const element = sheet();
		const viewport = new Viewport(839);
		followVisualViewport(element, { innerHeight: 839, visualViewport: viewport });
		const entry = element.querySelector('textarea');
		if (!entry) throw new Error('the sheet has no textarea');
		const brought: Element[] = [];
		entry.scrollIntoView = function (this: Element) {
			brought.push(this);
		};
		entry.focus();

		viewport.move(500, 0, 'resize');

		expect(brought).toEqual([entry]);
	});

	it('leaves the focused field where it is when the visual viewport is only panned', () => {
		const element = sheet();
		const viewport = new Viewport(500);
		followVisualViewport(element, { innerHeight: 839, visualViewport: viewport });
		const entry = element.querySelector('textarea');
		if (!entry) throw new Error('the sheet has no textarea');
		const brought: Element[] = [];
		entry.scrollIntoView = function (this: Element) {
			brought.push(this);
		};
		entry.focus();

		viewport.move(500, 200, 'scroll');

		expect(brought).toEqual([]);
	});

	it('stops following once asked', () => {
		const element = sheet();
		const viewport = new Viewport(839);
		const stop = followVisualViewport(element, { innerHeight: 839, visualViewport: viewport });

		stop();
		viewport.move(500, 0, 'resize');

		expect(placing(element)).toEqual({ height: '839px', bottom: '0px' });
	});

	it('leaves the box to its CSS where the browser has no visual viewport', () => {
		const element = sheet();

		followVisualViewport(element, { innerHeight: 839, visualViewport: null })();

		expect(placing(element)).toEqual({ height: '', bottom: '' });
	});
});

describe('what the on-screen keyboard resizes', { tags: ['medium'] }, () => {
	const asBuilt = 'width=device-width, initial-scale=1, viewport-fit=cover';

	function pageAsBuilt(): { page: Document; viewport: () => string | undefined } {
		const page = document.implementation.createHTMLDocument();
		page.head.innerHTML = `<meta name="viewport" content="${asBuilt}">`;
		return { page, viewport: () => page.querySelector('meta')?.content };
	}

	it('is the page itself in a browser built on Chromium', () => {
		const { page, viewport } = pageAsBuilt();

		letKeyboardResizePage(page, { virtualKeyboard: {} });

		expect(viewport()).toBe(`${asBuilt}, interactive-widget=resizes-content`);
	});

	it('stays what the browser makes of it in any other', () => {
		const { page, viewport } = pageAsBuilt();

		letKeyboardResizePage(page, {});

		expect(viewport()).toBe(asBuilt);
	});
});
