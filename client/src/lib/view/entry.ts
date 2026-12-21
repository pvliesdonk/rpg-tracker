// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// An entry's text as the panel lays it out. The text comes as parts, plain
// text and mentions; a blank line in a text part ends a paragraph (types.ts).

import type { EntryPart } from './types.ts';

/**
 * Splits an entry's parts into its paragraphs, at each blank line.
 *
 * A text part that holds a blank line is cut there, so a paragraph can end in
 * the middle of a part and a mention stays in the paragraph it was written in.
 * A single line break stays inside its paragraph. A paragraph left empty, by a
 * blank line at the start or end or two in a row, is left out.
 *
 * Args:
 *     parts: The entry's text, as the server gives it.
 *
 * Returns:
 *     The paragraphs in order, each a run of parts.
 */
export function paragraphs(parts: readonly EntryPart[]): EntryPart[][] {
	const result: EntryPart[][] = [];
	let current: EntryPart[] = [];
	for (const part of parts) {
		if ('mention' in part) {
			current.push(part);
			continue;
		}
		const [first = '', ...rest] = part.text.split(/\n\s*\n/);
		if (first !== '') current.push({ text: first });
		for (const piece of rest) {
			result.push(current);
			current = piece === '' ? [] : [{ text: piece }];
		}
	}
	result.push(current);
	return result.filter((paragraph) => paragraph.length > 0);
}
