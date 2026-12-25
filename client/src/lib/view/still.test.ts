// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { afterEach, describe, expect, it, vi } from 'vitest';
import { mediaQueries } from '../../../tests/support/media.ts';
import { stillUnderReducedMotion } from './still.ts';

/** An element with one animation in its subtree, standing in for the browser's; it plays to an end unless told otherwise. */
function animated(endTime = 350, playbackRate = 1) {
	const animation = {
		playbackRate,
		effect: { getComputedTiming: () => ({ endTime }) },
		finish: vi.fn<() => void>()
	};
	const element = Object.assign(new EventTarget(), {
		getAnimations: vi.fn((options?: GetAnimationsOptions) => {
			expect(options).toEqual({ subtree: true });
			return [animation];
		})
	});
	return { element: element as unknown as HTMLElement, animation };
}

/** A device that asks for reduced motion, or does not. */
function deviceAsks(reducedMotion: boolean) {
	vi.stubGlobal('matchMedia', mediaQueries({ reducedMotion }));
}

describe('stillUnderReducedMotion', { tags: ['small'] }, () => {
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it('takes every animation in the subtree to its end when a control changes, under reduced motion', () => {
		deviceAsks(true);
		const { element, animation } = animated();
		stillUnderReducedMotion(element);

		element.dispatchEvent(new Event('change'));

		expect(animation.finish).toHaveBeenCalledOnce();
	});

	it('leaves the animations to run when the device does not ask for reduced motion', () => {
		deviceAsks(false);
		const { element, animation } = animated();
		stillUnderReducedMotion(element);

		element.dispatchEvent(new Event('change'));

		expect(animation.finish).not.toHaveBeenCalled();
	});

	it('leaves an animation that never ends, which has no end to go to', () => {
		deviceAsks(true);
		const { element, animation } = animated(Infinity);
		stillUnderReducedMotion(element);

		element.dispatchEvent(new Event('change'));

		expect(animation.finish).not.toHaveBeenCalled();
	});

	it('leaves an animation held still at a playback rate of 0, which is going nowhere', () => {
		deviceAsks(true);
		const { element, animation } = animated(350, 0);
		stillUnderReducedMotion(element);

		element.dispatchEvent(new Event('change'));

		expect(animation.finish).not.toHaveBeenCalled();
	});

	it('stops listening once the element goes', () => {
		deviceAsks(true);
		const { element, animation } = animated();
		const stop = stillUnderReducedMotion(element);

		stop();
		element.dispatchEvent(new Event('change'));

		expect(animation.finish).not.toHaveBeenCalled();
	});
});
