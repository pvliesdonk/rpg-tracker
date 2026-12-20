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
