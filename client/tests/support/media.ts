// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The media queries of a test's device, for window.matchMedia, which jsdom
// lacks. A test puts it in place and vi.unstubAllGlobals() takes it away:
//
//     vi.stubGlobal('matchMedia', mediaQueries({ width: 840 }));

import { REDUCED_MOTION } from '#lib/view/still.ts';

/** A device as the client's media queries ask about it. */
interface Device {
	/** The window's width in CSS pixels; a phone's unless told otherwise. */
	width?: number;
	/** Whether the device asks for reduced motion. */
	reducedMotion?: boolean;
}

/**
 * Makes a stand-in for window.matchMedia that answers for one device.
 *
 * The answers never change, so it tells no listener anything: a window that is
 * resized is a browser test's. A query it does not know throws, so that no test
 * rests on an answer nobody chose.
 */
export function mediaQueries({ width = 412, reducedMotion = false }: Device = {}) {
	const matches = (query: string): boolean => {
		if (query === REDUCED_MOTION) return reducedMotion;
		const [, minimum] = /^\(min-width: (\d+)px\)$/.exec(query) ?? [];
		if (minimum === undefined) throw new Error(`no answer for the media query ${query}`);
		return width >= Number(minimum);
	};
	return (query: string) => ({
		matches: matches(query),
		addEventListener: () => undefined,
		removeEventListener: () => undefined
	});
}
