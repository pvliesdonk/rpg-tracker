// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// What the theme's reduced-motion rule cannot reach: an animation a library
// starts by script, as m3-svelte's VariableTabs moves its indicator
// (docs/design/look.md, Main screen).

/** The query that is true while the device asks for reduced motion. */
export const REDUCED_MOTION = '(prefers-reduced-motion: reduce)';

/**
 * An attachment that, while the device asks for reduced motion, takes every
 * animation in the element's subtree straight to its end each time a control
 * in it changes, so what the change started shows its end at once. One that
 * never ends, as a spinner's, and one held still at a playback rate of 0 are
 * left alone: neither has an end it is going to, and finish() throws on both.
 * It listens
 * for change, which follows input: Svelte runs a component's oninput at the
 * document's root, after a listener here would have run.
 *
 * Args:
 *     element: The element whose controls start the animations.
 *
 * Returns:
 *     A function that stops listening, which Svelte calls when the element goes.
 */
export function stillUnderReducedMotion(element: HTMLElement): () => void {
	const finish = () => {
		if (!matchMedia(REDUCED_MOTION).matches) return;
		for (const animation of element.getAnimations({ subtree: true }))
			if (
				animation.playbackRate !== 0 &&
				animation.effect?.getComputedTiming().endTime !== Infinity
			)
				animation.finish();
	};
	element.addEventListener('change', finish);
	return () => {
		element.removeEventListener('change', finish);
	};
}
