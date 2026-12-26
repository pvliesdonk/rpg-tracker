// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The correction of an entity's title and summary that a user types and that is not
// saved yet. It is kept apart from the sheet it is typed in, which goes from the page
// when it closes, and in the browser until the server has it (`kept-texts.svelte.ts`).
// What it has in common with every correction is in `unsaved-fields.svelte.ts`.

import {
	correctEntity,
	type Api,
	type Entity,
	type EntityWithJournal,
	type Read
} from '#lib/api/client.ts';
import type { CampaignContent } from '#lib/campaign.svelte.ts';
import {
	UnsavedFields,
	type FieldsAsTyped,
	type FieldsChoice,
	type FieldsKeeper,
	type Start
} from '#lib/unsaved-fields.svelte.ts';

/** What can be typed to correct an entity. */
export const ENTITY_FIELDS = ['title', 'summary'] as const;

type EntityField = (typeof ENTITY_FIELDS)[number];

/** The title and the summary that a user corrects, as they read them. */
export type CorrectionStart = Start<EntityField>;

/** Two versions of the title, the summary or both, for the user to choose from. */
export type CorrectionChoice = FieldsChoice<EntityField>;

/** What the correction of an entity needs to go on after the page is gone. */
export type CorrectionAsTyped = FieldsAsTyped<EntityField>;

/** What a user types to correct an entity, and what became of saving it. */
export class UnsavedCorrection extends UnsavedFields<EntityField, 'no-such-entity'> {
	/**
	 * @param keeper - Keeps what is typed, at each input; without one it goes with the page.
	 * @param typed - What was kept, to go on from.
	 */
	constructor(keeper?: FieldsKeeper<EntityField>, typed?: CorrectionAsTyped) {
		super(ENTITY_FIELDS, keeper, typed);
	}

	/** The title, as it is typed. */
	get title(): string {
		return this.words.title;
	}

	set title(title: string) {
		this.type('title', title);
	}

	/** The summary, as it is typed. It is one line: a line break in it, as one that is pasted, becomes a space. */
	get summary(): string {
		return this.words.summary;
	}

	set summary(summary: string) {
		this.type('summary', summary.replace(/\r\n|[\r\n]/g, ' '));
	}

	/** Whether it can be saved: an entity has a title. */
	get isComplete(): boolean {
		return this.title.trim() !== '';
	}

	/**
	 * Save it (`saveAs`).
	 *
	 * @returns The entity as the server has it now, or `undefined` when nothing was saved.
	 */
	save(api: Api, campaign: string, entity: string): Promise<Read<EntityWithJournal> | undefined> {
		return this.saveAs(api, {
			correct: (position, fields) =>
				correctEntity(api, campaign, entity, { based_on: position, ...fields }),
			wordsIn: ({ title, summary }) => ({ title, summary })
		});
	}
}

/** What the answers to corrections gave, newer than what `content` has. */
export interface CorrectedSince {
	/** The campaign as it was read before those answers. */
	readonly content: CampaignContent;
	/** Each corrected entity once, by its last answer, the last one first. */
	readonly entities: readonly Read<Entity>[];
}

/** What was corrected since a read, with one more answer. */
export function alsoCorrected(
	content: CampaignContent,
	since: CorrectedSince | undefined,
	{ position, data }: Read<EntityWithJournal>
): CorrectedSince {
	const before = since?.content === content ? since.entities : [];
	const others = before.filter((each) => each.data.id !== data.id);
	return { content, entities: [{ position, data }, ...others] };
}

/**
 * A campaign as it was read, with each entity that was corrected since as it is now. Those
 * come first, as in the next read: most recently changed first (docs/design/api.md, Resources).
 */
export function withCorrected(content: CampaignContent, since?: CorrectedSince): CampaignContent {
	if (since?.content !== content) return content;
	const read = content.entities.data;
	const corrected = since.entities
		.map(({ data }) => data)
		.filter(({ id }) => read.some((each) => each.id === id));
	const others = read.filter(({ id }) => !corrected.some((each) => each.id === id));
	return { ...content, entities: { ...content.entities, data: [...corrected, ...others] } };
}

/** What a user starts from who corrects an entity as `withCorrected` shows it. */
export function startOf(
	{ id, title, summary }: Entity,
	content: CampaignContent,
	since?: CorrectedSince
): CorrectionStart {
	const corrected =
		since?.content === content ? since.entities.find(({ data }) => data.id === id) : undefined;
	return { position: (corrected ?? content.entities).position, title, summary };
}
