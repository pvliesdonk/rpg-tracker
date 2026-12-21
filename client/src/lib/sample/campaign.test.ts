// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import type { EntityPanel, EntryView } from '#lib/view/types.ts';
import { sampleCampaign } from './campaign.ts';

const { sessions, lists, entities } = sampleCampaign;

/** Every entry of the sample, with the entity whose journal holds it. */
const allEntries: readonly (readonly [EntityPanel, EntryView])[] = entities.flatMap((entity) =>
	entity.entries.map((entry) => [entity, entry] as const)
);

describe('sampleCampaign', { tags: ['small'] }, () => {
	it("holds the five lists in the flow's order", () => {
		expect(lists.map((list) => list.name)).toEqual([
			'Quests',
			'Places',
			'People & things',
			'Lore & rumours',
			'Loot'
		]);
		expect(lists.filter((list) => list.hasCheckbox).map((list) => list.name)).toEqual([
			'Quests',
			'Loot'
		]);
	});

	it('gives every row a panel in the same list with the same title and summary', () => {
		for (const list of lists) {
			for (const row of list.rows) {
				const panels = entities.filter((entity) => entity.id === row.id);
				expect(panels).toHaveLength(1);
				expect(panels[0]).toMatchObject({
					listId: list.id,
					title: row.title,
					summary: row.summary
				});
			}
		}
		const rowIds = lists.flatMap((list) => list.rows.map((row) => row.id));
		expect(rowIds.toSorted()).toEqual(entities.map((entity) => entity.id).toSorted());
	});

	it("gives each row the session of its panel's last entry, or none", () => {
		for (const row of lists.flatMap((list) => list.rows)) {
			const panel = entities.find((entity) => entity.id === row.id);
			expect(row.latestSession).toBe(panel?.entries.at(-1)?.session);
		}
	});

	it("keeps each journal's entries in session order, at most one per session", () => {
		for (const entity of entities) {
			const order = entity.entries.map((entry) => entry.session);
			expect(order).toEqual(order.toSorted((a, b) => a - b));
			expect(new Set(order).size).toBe(order.length);
		}
	});

	it('names only sessions the campaign has, each dated YYYY-MM-DD', () => {
		const numbers = sessions.map((session) => session.number);
		expect(numbers).toEqual(numbers.toSorted((a, b) => a - b));
		expect(new Set(numbers).size).toBe(numbers.length);
		for (const session of sessions) expect(session.date).toMatch(/^\d{4}-\d{2}-\d{2}$/);
		for (const [, entry] of allEntries) expect(numbers).toContain(entry.session);
	});

	it('asks about its latest session, weeks old, and gives no session for a new entry', () => {
		expect(sampleCampaign.askSession).toBe(sessions.at(-1)?.number);
		expect(sampleCampaign.entrySession).toBeUndefined();
	});

	it('numbers a session started now after the latest, as the server would', () => {
		expect(sampleCampaign.nextSession).toBe((sessions.at(-1)?.number ?? 0) + 1);
	});

	it('names in every mention an entity that exists, by its title', () => {
		const mentions = allEntries.flatMap(([, entry]) =>
			entry.parts.flatMap((part) => ('mention' in part ? [part.mention] : []))
		);
		expect(mentions.length).toBeGreaterThan(0);
		for (const mention of mentions) {
			expect(entities.find((entity) => entity.id === mention.id)?.title).toBe(mention.title);
		}
	});

	it('gives every entry at least one writer and parts of one kind each', () => {
		for (const [, entry] of allEntries) {
			expect(entry.writtenBy.length).toBeGreaterThan(0);
			expect(entry.parts.length).toBeGreaterThan(0);
			for (const part of entry.parts) {
				const keys = Object.keys(part);
				expect(keys.length === 1 && (keys[0] === 'text' || keys[0] === 'mention')).toBe(true);
				if ('text' in part) expect(part.text).not.toBe('');
			}
		}
	});
});

/** The text of an entry, its mentions shown by their titles. */
function entryText(entry: EntryView): string {
	return entry.parts.map((part) => ('text' in part ? part.text : part.mention.title)).join('');
}

const listOf = new Map(entities.map((entity) => [entity.id, entity.listId]));

// The cases a real campaign produces and a screen must survive (design, "The awkward cases").
const awkwardCases: readonly (readonly [string, () => boolean])[] = [
	['a title of at least 60 characters', () => entities.some((e) => e.title.length >= 60)],
	[
		'a title with a word of at least 30 letters',
		() => entities.some((e) => e.title.split(/\s+/).some((word) => word.length >= 30))
	],
	['a title with an accented letter', () => entities.some((e) => /[À-ÿ]/.test(e.title))],
	['a summary of at least 120 characters', () => entities.some((e) => e.summary.length >= 120)],
	['an entity with an empty summary', () => entities.some((e) => e.summary === '')],
	[
		'an entry of at least three paragraphs',
		() => allEntries.some(([, entry]) => entryText(entry).split('\n\n').length >= 3)
	],
	[
		'a text with an ampersand',
		() => allEntries.some(([, entry]) => entryText(entry).includes('&'))
	],
	['a list with no entities', () => lists.some((list) => list.rows.length === 0)],
	['an entity with no entry', () => entities.some((e) => e.entries.length === 0)],
	[
		'an entry written by two members',
		() => allEntries.some(([, entry]) => entry.writtenBy.length >= 2)
	],
	[
		'a mention of an entity in another list',
		() =>
			allEntries.some(([entity, entry]) =>
				entry.parts.some(
					(part) => 'mention' in part && listOf.get(part.mention.id) !== entity.listId
				)
			)
	],
	[
		'a session with a title and one without',
		() => sessions.some((s) => s.title !== undefined) && sessions.some((s) => s.title === undefined)
	],
	[
		'two entities sharing a title',
		() => new Set(entities.map((e) => e.title)).size < entities.length
	],
	[
		'three sessions and at least twelve entities',
		() => sessions.length >= 3 && entities.length >= 12
	]
];

describe('sampleCampaign, the awkward cases', { tags: ['small'] }, () => {
	it.each(awkwardCases)('holds %s', (_name, holds) => {
		expect(holds()).toBe(true);
	});
});
