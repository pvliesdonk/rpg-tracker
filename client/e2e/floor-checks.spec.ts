// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Each check of e2e/floor.ts names what falls below the floor, on a page
// written to fall below it, so that its silence on the client means something.
// Plain markup without the theme: the browser's own styles are the offender.

import { expect, test } from '@playwright/test';
import {
	accessibilityProblems,
	focusWithoutRing,
	movingUnderReducedMotion,
	smallFields,
	smallTargets
} from './floor.ts';

// A ring on keyboard focus only, as a component draws it; the classes below take it away or move it.
const FOCUS_STYLE =
	':focus-visible { outline: 3px solid; } ' +
	'.bare:focus-visible { outline: none; } ' +
	'.shadow:focus-visible { outline: none; box-shadow: 0 0 0 3px black; }';

const PAGE = (body: string) =>
	`<!doctype html><html lang="en"><head><title>Floor</title><style>${FOCUS_STYLE}</style></head><body><main>${body}</main></body></html>`;

test('the target check names a control smaller than 44 px', { tag: '@large' }, async ({ page }) => {
	await page.setContent(
		PAGE(
			'<button style="width: 120px; height: 44px">Big</button><button style="width: 120px; height: 30px">Small</button>'
		)
	);

	expect(await smallTargets(page)).toEqual(['button "Small" 120×30']);
});

test(
	'the field check names a field whose text is under 16 px',
	{ tag: '@large' },
	async ({ page }) => {
		await page.setContent(
			PAGE(
				'<label>Big <input style="font-size: 16px"></label><label>Small <input style="font-size: 14px"></label>'
			)
		);

		expect(await smallFields(page)).toEqual(['input 14px']);
	}
);

test('the focus check names a control that shows no ring', { tag: '@large' }, async ({ page }) => {
	await page.setContent(PAGE('<button>Ring</button><button class="bare">Bare</button>'));

	expect(await focusWithoutRing(page)).toEqual(['button "Bare" shows a ring of 0px']);
});

test('the focus check takes a box shadow as a ring', { tag: '@large' }, async ({ page }) => {
	await page.setContent(PAGE('<button class="shadow">Ring</button>'));

	expect(await focusWithoutRing(page)).toEqual([]);
});

test('the focus check names a control Tab does not reach', { tag: '@large' }, async ({ page }) => {
	// A control that lets go of focus as soon as it gets it; a hidden link, which does not count.
	await page.setContent(
		PAGE(
			'<button>Ring</button>' +
				'<a href="#x" style="display: none">Hidden</a>' +
				'<button onfocus="this.blur()">Slips</button>'
		)
	);

	expect(await focusWithoutRing(page)).toEqual(['button "Slips" is not reached with Tab']);
});

test(
	'the focus check names a control whose ring is there unfocused too',
	{ tag: '@large' },
	async ({ page }) => {
		await page.setContent(
			PAGE('<button style="outline: none; box-shadow: 0 0 0 3px black">Always</button>')
		);

		expect(await focusWithoutRing(page)).toEqual([
			'button "Always" looks the same focused as unfocused'
		]);
	}
);

test(
	'the focus check expects no stop Tab passes over: a disabled control, an inert one, a second radio button',
	{ tag: '@large' },
	async ({ page }) => {
		await page.setContent(
			PAGE(
				'<button>Ring</button>' +
					'<button disabled>Off</button>' +
					'<div inert><button>Inert</button></div>' +
					'<label>One <input type="radio" name="pick"></label>' +
					'<label>Two <input type="radio" name="pick"></label>'
			)
		);

		expect(await focusWithoutRing(page)).toEqual([]);
	}
);

test(
	'the focus check does not wait for an animation that never ends',
	{ tag: '@large' },
	async ({ page }) => {
		// Well inside the test's own bound, so a check that waits fails here rather than hangs.
		test.setTimeout(20_000);
		await page.setContent(PAGE('<button>Ring</button><p id="spins">Spins</p>'));
		await page.evaluate(() => {
			document.querySelector('#spins')?.animate([{ rotate: '0turn' }, { rotate: '1turn' }], {
				duration: 1000,
				iterations: Infinity
			});
		});

		expect(await focusWithoutRing(page)).toEqual([]);
	}
);

test(
	'the focus check does not wait for a paused animation',
	{ tag: '@large' },
	async ({ page }) => {
		// Well inside the test's own bound, so a check that waits fails here rather than hangs.
		test.setTimeout(20_000);
		await page.setContent(PAGE('<button>Ring</button><p id="still">Still</p>'));
		await page.evaluate(() => {
			document
				.querySelector('#still')
				?.animate([{ rotate: '0turn' }, { rotate: '1turn' }], { duration: 1000 })
				.pause();
		});

		expect(await focusWithoutRing(page)).toEqual([]);
	}
);

test('the motion check names smooth scrolling', { tag: '@large' }, async ({ page }) => {
	await page.emulateMedia({ reducedMotion: 'reduce' });
	await page.setContent(PAGE('<div class="glides" style="scroll-behavior: smooth">Glides</div>'));

	expect(await movingUnderReducedMotion(page)).toEqual(['div.glides']);
});

test(
	'the motion check names a transition and an animation started by script',
	{ tag: '@large' },
	async ({ page }) => {
		await page.emulateMedia({ reducedMotion: 'reduce' });
		await page.setContent(
			PAGE('<p class="fades" style="transition: opacity 1s">Fades</p><p id="spins">Spins</p>')
		);
		await page.evaluate(() => {
			document
				.querySelector('#spins')
				?.animate([{ rotate: '0turn' }, { rotate: '1turn' }], { duration: 60_000 });
		});

		expect(await movingUnderReducedMotion(page)).toEqual(['p.fades', 'a running Animation']);
	}
);

test(
	'the accessibility check names text below AA contrast',
	{ tag: '@large' },
	async ({ page }) => {
		await page.setContent(PAGE('<p style="color: #999; background: #fff">Faint</p>'));

		expect(await accessibilityProblems(page)).toEqual([
			'color-contrast (Elements must meet minimum color contrast ratio thresholds): p'
		]);
	}
);
