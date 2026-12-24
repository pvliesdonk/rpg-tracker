// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// jsdom has no navigator.clipboard, as a browser has none without https
// (docs/design/reference/copying-text.md). This gives it one that takes text.

/** A clipboard for the test: what was copied to it, and whether it refuses, as a browser may. */
export class FakeClipboard {
	/** The text copied last, if any. */
	text: string | undefined;
	/** Whether it refuses what is copied from now on. */
	refuses = false;

	writeText(text: string): Promise<void> {
		if (this.refuses) return Promise.reject(new DOMException('refused', 'NotAllowedError'));
		this.text = text;
		return Promise.resolve();
	}
}

/**
 * Puts a clipboard in place for the test.
 *
 * @returns The clipboard, and a function that takes it away again.
 */
export function standInForClipboard(): { clipboard: FakeClipboard; remove: () => void } {
	const clipboard = new FakeClipboard();
	Object.defineProperty(navigator, 'clipboard', { configurable: true, value: clipboard });
	return {
		clipboard,
		remove: () => {
			Reflect.deleteProperty(navigator, 'clipboard');
		}
	};
}
