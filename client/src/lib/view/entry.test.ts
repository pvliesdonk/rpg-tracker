// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { paragraphs } from './entry.ts';

const mention = { mention: { id: 'brackwater', title: 'Brackwater' } };

describe("an entry's paragraphs", { tags: ['small'] }, () => {
	it('keeps text and mentions without a blank line in one paragraph', () => {
		expect(paragraphs([{ text: 'Tied up at ' }, mention, { text: ', oars gone.' }])).toEqual([
			[{ text: 'Tied up at ' }, mention, { text: ', oars gone.' }]
		]);
	});

	it('starts a paragraph at each blank line, inside a text part too', () => {
		expect(
			paragraphs([{ text: 'First.\n\nSecond, near ' }, mention, { text: '.\n\nThird.' }])
		).toEqual([
			[{ text: 'First.' }],
			[{ text: 'Second, near ' }, mention, { text: '.' }],
			[{ text: 'Third.' }]
		]);
	});

	it('keeps a single line break inside its paragraph', () => {
		expect(paragraphs([{ text: 'One line\nand the next' }])).toEqual([
			[{ text: 'One line\nand the next' }]
		]);
	});

	it('leaves out a paragraph a blank line leaves empty', () => {
		expect(paragraphs([{ text: '\n\nAfter.\n\n\n\n' }, mention])).toEqual([
			[{ text: 'After.' }],
			[mention]
		]);
	});
});
