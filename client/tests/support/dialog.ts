// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// jsdom has HTMLDialogElement but neither showModal() nor close(). This gives
// every dialog the two, as far as a test reads them: showModal() opens it, and
// close() shuts an open one and fires close, as a browser does. Nothing here
// makes the page behind inert or moves focus; a browser test checks those.

/**
 * Gives every dialog element showModal() and close() for the test.
 *
 * Returns:
 *     A function that takes them away again, for the test's teardown.
 */
export function standInForDialogs(): () => void {
	const prototype = HTMLDialogElement.prototype;
	const showModal = Object.getOwnPropertyDescriptor(prototype, 'showModal');
	const close = Object.getOwnPropertyDescriptor(prototype, 'close');
	Object.defineProperty(prototype, 'showModal', {
		configurable: true,
		value(this: HTMLDialogElement): void {
			this.setAttribute('open', '');
		}
	});
	Object.defineProperty(prototype, 'close', {
		configurable: true,
		value(this: HTMLDialogElement): void {
			if (!this.hasAttribute('open')) return;
			this.removeAttribute('open');
			this.dispatchEvent(new Event('close'));
		}
	});
	return () => {
		for (const [name, descriptor] of [
			['showModal', showModal],
			['close', close]
		] as const) {
			if (descriptor) Object.defineProperty(prototype, name, descriptor);
			else Reflect.deleteProperty(prototype, name);
		}
	};
}
