// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { m } from '#lib/paraglide/messages.js';
import { entry } from '../../../tests/support/campaign.ts';
import { entryView, paragraphs } from './entry.ts';

const mention = { mention: { id: 'brackwater', title: 'Brackwater' } };

describe("an entry of the API's", { tags: ['small'] }, () => {
	it('is shown with its session, its writers in their order and its text as typed', () => {
		expect(entryView(entry(3, 'One line\n  and *the next*.', ['Zoë', 'Joost']))).toEqual({
			session: 3,
			writtenBy: ['Zoë', 'Joost'],
			parts: [{ text: 'One line\n  and *the next*.' }]
		});
	});

	it('names each writer without a member as such, so that nobody is left out', () => {
		expect(entryView(entry(3, 'Gone.', [null, 'Joost', null])).writtenBy).toEqual([
			m.entry_writer_without_member(),
			'Joost',
			m.entry_writer_without_member()
		]);
	});

	it('is shown without the blanks at the ends of its text, which would be empty lines', () => {
		expect(entryView(entry(3, '\n \nGone.\n')).parts).toEqual([{ text: 'Gone.' }]);
	});
});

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
