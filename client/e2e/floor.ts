// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The quality floor of A look of its own, as checks a browser test runs on
// whatever the page shows at the time (docs/design/look.md, The quality
// floor). Each returns what falls below the floor, named so a failure reads on
// its own, and an empty list when nothing does. Only what is visible counts: a
// closed menu has no box and takes no focus. The checks reach the browser's
// own behaviour as recorded in docs/design/reference/quality-floor-checks.md.

import AxeBuilder from '@axe-core/playwright';
import type { Page } from '@playwright/test';

/** What axe holds the page to: WCAG 2.2 at levels A and AA, and the earlier versions' rules it still counts. */
export const WCAG_AA = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];

/** The smallest a touch target may measure, either way, in CSS pixels (the milestone's acceptance). */
export const TOUCH_TARGET = 44;

/** The smallest font size a field may have, in CSS pixels (the milestone's acceptance). */
export const FIELD_FONT = 16;

/** The thinnest ring that counts as visible keyboard focus, in CSS pixels. */
export const FOCUS_RING = 2;

// What a finger or a keyboard can act on.
const CONTROLS =
	'a[href], button, input:not([type="hidden"]), select, textarea, summary, [tabindex]:not([tabindex="-1"]), ' +
	'[role="button"], [role="link"], [role="tab"], [role="checkbox"], [role="radio"], [role="switch"], [role="menuitem"], [role="option"]';

// What someone types into: not an input that is a button, a box to tick, a slider or a picker.
const FIELDS =
	'input:not([type="hidden"], [type="radio"], [type="checkbox"], [type="range"], [type="color"], [type="file"], ' +
	'[type="button"], [type="submit"], [type="reset"], [type="image"]), ' +
	'select, textarea, [contenteditable=""], [contenteditable="true"]';

/**
 * Every visible control smaller than a touch target, with its size. A control drawn transparent
 * behind its label is measured by its label, which is what a finger taps.
 */
export async function smallTargets(page: Page): Promise<string[]> {
	return page.evaluate(
		([selector, least]) => {
			// A radio button or checkbox drawn transparent behind its label, as m3-svelte's tabs
			// draw theirs, is seen and tapped as its label. Written out in each check that needs it:
			// Playwright sends each function given to page.evaluate to the page on its own.
			const standsFor = (element: Element): Element =>
				element instanceof HTMLInputElement &&
				!element.checkVisibility({ opacityProperty: true }) &&
				element.labels?.[0]
					? element.labels[0]
					: element;
			const name = (element: Element) =>
				element.tagName.toLowerCase() +
				' "' +
				(element.getAttribute('aria-label') ?? element.textContent).trim() +
				'"';
			return [...document.querySelectorAll(selector)]
				.filter((element) => element.checkVisibility())
				.map((control) => standsFor(control))
				.map((element) => ({ element, box: element.getBoundingClientRect() }))
				.filter(({ box }) => Math.min(box.width, box.height) < least)
				.map(({ element, box }) => `${name(element)} ${String(box.width)}×${String(box.height)}`);
		},
		[CONTROLS, TOUCH_TARGET] as const
	);
}

/** Every visible field whose text is smaller than the floor, with its size. */
export async function smallFields(page: Page): Promise<string[]> {
	return page.evaluate(
		([selector, least]) =>
			[...document.querySelectorAll(selector)]
				.filter((element) => element.checkVisibility())
				.map((element) => ({ element, size: parseFloat(getComputedStyle(element).fontSize) }))
				.filter(({ size }) => size < least)
				.map(({ element, size }) => `${element.tagName.toLowerCase()} ${String(size)}px`),
		[FIELDS, FIELD_FONT] as const
	);
}

/**
 * Waits until every animation on the page that is playing towards an end has reached it, so what
 * is drawn is its end state. One that repeats for ever, as a spinner does, and one that is paused
 * would never end, and are not waited for.
 */
export async function settled(page: Page): Promise<void> {
	await page.evaluate(() =>
		Promise.all(
			document
				.getAnimations()
				.filter(
					// A pending play reads as running too; a pending pause would wait for ever.
					(animation) =>
						animation.playState === 'running' &&
						animation.effect?.getComputedTiming().endTime !== Infinity
				)
				.map((animation) => animation.finished.catch(() => undefined))
		)
	);
}

/**
 * Every visible control that keyboard Tab should reach and does not, or that, once reached, does
 * not match :focus-visible or draws no ring of its own: an outline, or a box shadow's spread, of
 * at least FOCUS_RING that the control does not show while unfocused. A control drawn transparent
 * behind its label shows its ring on the label, so the label's ring is the one read. Tab passes over a disabled
 * control, one inside an inert subtree, and every radio button of a group but one (the checked
 * one, or the first), so those are not expected.
 */
export async function focusWithoutRing(page: Page): Promise<string[]> {
	await page.evaluate(() => {
		(document.activeElement as HTMLElement | null)?.blur();
	});
	await settled(page);
	const controls = await page.evaluate((selector) => {
		// A radio button or checkbox drawn transparent behind its label, as m3-svelte's tabs
		// draw theirs, is seen and tapped as its label.
		const standsFor = (element: Element): Element =>
			element instanceof HTMLInputElement &&
			!element.checkVisibility({ opacityProperty: true }) &&
			element.labels?.[0]
				? element.labels[0]
				: element;
		// Marks from an earlier call, on what may since have been hidden.
		for (const marked of document.querySelectorAll<HTMLElement>('[data-floor-index]')) {
			delete marked.dataset['floorIndex'];
			delete marked.dataset['floorUnfocused'];
		}
		const ring = (element: Element) => {
			const style = getComputedStyle(element);
			return `${style.outlineStyle} ${style.outlineWidth} ${style.outlineColor} | ${style.boxShadow}`;
		};
		// The one radio button of a group Tab stops at: the checked one, or else the first.
		const radioStop = (radio: HTMLInputElement) => {
			if (!radio.name) return true;
			const group = [
				...(radio.form ?? document).querySelectorAll<HTMLInputElement>(
					`input[type="radio"][name="${CSS.escape(radio.name)}"]`
				)
			];
			return radio === (group.find((other) => other.checked) ?? group[0]);
		};
		return [...document.querySelectorAll<HTMLElement>(selector)]
			.filter(
				(element) =>
					element.checkVisibility() &&
					element.tabIndex >= 0 &&
					!element.matches(':disabled') &&
					!element.closest('[inert]') &&
					!(element instanceof HTMLInputElement && element.type === 'radio' && !radioStop(element))
			)
			.map((element, index) => {
				const shown = standsFor(element);
				element.dataset['floorIndex'] = String(index);
				element.dataset['floorUnfocused'] = ring(shown);
				return (
					shown.tagName.toLowerCase() +
					' "' +
					(shown.getAttribute('aria-label') ?? shown.textContent).trim() +
					'"'
				);
			});
	}, CONTROLS);
	const shown = new Map<number, string | null>();
	// Twice round, and two more: past the end, focus leaves the page before it comes back.
	for (let press = 0; press < 2 * controls.length + 2 && shown.size < controls.length; press++) {
		await page.keyboard.press('Tab');
		await settled(page);
		const reached = await page.evaluate((thinnest) => {
			// A radio button or checkbox drawn transparent behind its label, as m3-svelte's tabs
			// draw theirs, is seen and tapped as its label.
			const standsFor = (element: Element): Element =>
				element instanceof HTMLInputElement &&
				!element.checkVisibility({ opacityProperty: true }) &&
				element.labels?.[0]
					? element.labels[0]
					: element;
			const element = document.activeElement as HTMLElement | null;
			const index = element?.dataset['floorIndex'];
			if (index === undefined || !element) return null;
			const style = getComputedStyle(standsFor(element));
			const outline = style.outlineStyle !== 'none' ? parseFloat(style.outlineWidth) : 0;
			// The widest spread among the element's shadows: m3-svelte draws its ring as one.
			const spreads = [
				...style.boxShadow.matchAll(/(-?[\d.]+)px\s+(-?[\d.]+)px\s+(-?[\d.]+)px\s+(-?[\d.]+)px/g)
			].map((shadow) => parseFloat(shadow[4] ?? '0'));
			const ring = Math.max(outline, ...spreads, 0);
			const drawn = `${style.outlineStyle} ${style.outlineWidth} ${style.outlineColor} | ${style.boxShadow}`;
			const problem = !element.matches(':focus-visible')
				? 'does not match :focus-visible'
				: ring < thinnest
					? `shows a ring of ${String(ring)}px`
					: drawn === element.dataset['floorUnfocused']
						? 'looks the same focused as unfocused'
						: null;
			return { index: Number(index), problem };
		}, FOCUS_RING);
		if (reached) shown.set(reached.index, reached.problem);
	}
	return controls.flatMap((control, index) => {
		if (!shown.has(index)) return [`${control} is not reached with Tab`];
		const problem = shown.get(index);
		return problem ? [`${control} ${problem}`] : [];
	});
}

/**
 * Every element that would still move under reduced motion: a CSS transition or animation that
 * takes time, on the element or the boxes CSS draws before and after it, smooth scrolling, and any
 * animation running, a Web Animation started by script included (one about to play reads as
 * running already). Call it with reduced motion emulated.
 */
export async function movingUnderReducedMotion(page: Page): Promise<string[]> {
	return page.evaluate(() => {
		const takesTime = (times: string) => times.split(',').some((time) => parseFloat(time) > 0);
		const styled = [...document.querySelectorAll('*')].flatMap((element) =>
			[undefined, '::before', '::after'].flatMap((pseudo) => {
				const style = getComputedStyle(element, pseudo);
				const moves =
					takesTime(style.transitionDuration) ||
					(style.animationName !== 'none' && takesTime(style.animationDuration)) ||
					style.scrollBehavior === 'smooth';
				return moves
					? [
							element.tagName.toLowerCase() +
								(pseudo ?? '') +
								'.' +
								[...element.classList].join('.')
						]
					: [];
			})
		);
		const running = document
			.getAnimations()
			.filter((animation) => animation.playState === 'running')
			.map((animation) => `a running ${animation.constructor.name}`);
		return [...styled, ...running];
	});
}

/**
 * What axe finds against WCAG AA, and every contrast it could not decide: a colour pair axe
 * cannot read, as in a scheme it does not resolve, would otherwise pass unchecked.
 */
export async function accessibilityProblems(page: Page): Promise<string[]> {
	const { violations, incomplete } = await new AxeBuilder({ page }).withTags(WCAG_AA).analyze();
	return [
		...violations.map(
			({ id, help, nodes }) =>
				`${id} (${help}): ${nodes.map((node) => node.target.join(' ')).join(', ')}`
		),
		...incomplete
			.filter(({ id }) => id === 'color-contrast')
			.map(
				({ nodes }) =>
					`color-contrast undecided: ${nodes.map((node) => node.target.join(' ')).join(', ')}`
			)
	];
}
