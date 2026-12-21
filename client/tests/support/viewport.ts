// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A visual viewport as a test sets it: the part of the page on screen, with
// the height and offset a browser gives window.visualViewport, and its resize
// and scroll events. jsdom has no visualViewport.

/** A stand-in for window.visualViewport that a test moves. */
export class FakeVisualViewport extends EventTarget {
	/** The visual viewport's height, in CSS pixels. */
	height: number;
	/** How far its top edge lies below the layout viewport's. */
	offsetTop: number;

	/**
	 * Makes a visual viewport.
	 *
	 * Args:
	 *     height: Its height, in CSS pixels.
	 *     offsetTop: How far its top edge lies below the layout viewport's.
	 */
	constructor(height: number, offsetTop = 0) {
		super();
		this.height = height;
		this.offsetTop = offsetTop;
	}

	/**
	 * Moves it as the keyboard (a resize) or a pan (a scroll) does, and says so.
	 *
	 * Args:
	 *     height: Its new height.
	 *     offsetTop: Its new offset from the layout viewport's top.
	 *     event: Which event a browser fires for the move.
	 */
	move(height: number, offsetTop: number, event: 'resize' | 'scroll'): void {
		this.height = height;
		this.offsetTop = offsetTop;
		this.dispatchEvent(new Event(event));
	}
}
