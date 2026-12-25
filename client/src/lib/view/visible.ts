// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Keeps a box at the bottom of the window inside the visual viewport, the part
// of the page on screen. By default a phone's on-screen keyboard shrinks only the
// visual viewport, so a box fixed to the bottom of the layout viewport ends up
// behind the keyboard. Chrome for Android can then report a wrong height for it,
// so there the page asks for the keyboard to shrink both
// (docs/design/reference/on-screen-keyboard.md).

/** What following the visual viewport reads of the window. */
export interface ViewportWindow {
	/** The layout viewport's height, which the keyboard leaves alone. */
	readonly innerHeight: number;
	/** The part of the page on screen, if the browser has the API. */
	readonly visualViewport:
		| (Pick<VisualViewport, 'height' | 'offsetTop'> &
				Pick<EventTarget, 'addEventListener' | 'removeEventListener'>)
		| null;
}

/**
 * Tells an element where the visual viewport is, now and on each resize and pan.
 *
 * Sets `--visible-height`, the visual viewport's height, and `--visible-bottom`,
 * how far its bottom edge lies above the layout viewport's, for the element's CSS
 * to place itself with. Once the visual viewport is resized, as the keyboard
 * does, a focused field inside the element is brought back into view; a pan
 * only moves the element, so it does not pull someone back who pans away. Without
 * the API the properties stay unset, and the element's CSS falls back to the whole
 * window.
 *
 * Args:
 *     element: The box to place, such as the sheet that adds an entity.
 *     view: The window, or a stand-in for it.
 *
 * Returns:
 *     A function that stops following.
 */
export function followVisualViewport(element: HTMLElement, view: ViewportWindow): () => void {
	const viewport = view.visualViewport;
	if (!viewport) return () => undefined;
	const place = (): void => {
		const bottom = Math.max(0, view.innerHeight - (viewport.offsetTop + viewport.height));
		element.style.setProperty('--visible-height', `${String(viewport.height)}px`);
		element.style.setProperty('--visible-bottom', `${String(bottom)}px`);
	};
	const follow = (): void => {
		place();
		bringFocusedIntoView();
	};
	const bringFocusedIntoView = (): void => {
		const focused = element.ownerDocument.activeElement;
		if (focused !== element && focused instanceof HTMLElement && element.contains(focused)) {
			focused.scrollIntoView({ block: 'nearest' });
		}
	};
	place();
	viewport.addEventListener('resize', follow);
	viewport.addEventListener('scroll', place);
	return () => {
		viewport.removeEventListener('resize', follow);
		viewport.removeEventListener('scroll', place);
	};
}

/**
 * Has the on-screen keyboard shrink the page itself in a browser built on Chromium.
 *
 * Chrome for Android, from version 149, can report a visual viewport that ends
 * above or below the keyboard's top (crbug.com/565837684). By its source it does
 * not compute that height with `interactive-widget=resizes-content`; on the
 * phone that showed a strip of page below the sheet, the strip is gone with it.
 * Only Chromium has `navigator.virtualKeyboard`. Safari knows the key too, but
 * open reports say that it then misplaces a page, so it stays as it is; this is
 * why the key is not in `app.html`
 * (docs/design/reference/on-screen-keyboard.md).
 *
 * Args:
 *     page: The document, whose viewport `meta` gets the key.
 *     browser: The browser's `navigator`, or a stand-in for it.
 */
export function letKeyboardResizePage(page: Document, browser: object): void {
	if (!('virtualKeyboard' in browser)) return;
	const viewport = page.querySelector<HTMLMetaElement>('meta[name="viewport"]');
	if (viewport) viewport.content += ', interactive-widget=resizes-content';
}
