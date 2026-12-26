// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Moving an entity to another list. Apart from a correction of its title or summary
// (`correction.svelte.ts`): a tap moves it at once, so there is nothing typed to keep.

import {
	correctEntity,
	type Api,
	type CorrectEntityFailure,
	type Entity,
	type EntityWithJournal,
	type Read
} from '#lib/api/client.ts';
import type { CampaignContent } from '#lib/campaign.svelte.ts';
import { notTheirs } from '#lib/journal.svelte.ts';

/** The list an entity is in, and up to which change that is true. */
export interface EntityPlace {
	readonly list: string;
	readonly position: string;
	/** The read of the campaign this is from, or came after. */
	readonly content: CampaignContent | undefined;
}

/** Why an entity is not moved, unless it was moved by someone else meanwhile, which is in `met`. */
export type MoveProblem =
	Exclude<CorrectEntityFailure, { reason: 'changed-since' }> | { readonly reason: 'another-user' };

/** One user's move of one entity, and what became of trying it. */
export class EntityMove {
	/** Whether a try is under way. */
	saving: boolean = $state(false);
	/** Why the last try failed, unless that is in `met`; none before one, while one is under way and after one that did not. */
	problem: MoveProblem | undefined = $state.raw();
	/** The list it was moved to; none until then. */
	movedTo: string | undefined = $state();

	/** Where the last try found it, when it was moved meanwhile. */
	#met: EntityPlace | undefined = $state.raw();
	/** The id of the user who moves it. */
	readonly user: string;
	/** The entity, as it was when they chose to. */
	readonly entity: Pick<Entity, 'id' | 'title'>;
	readonly #shown: () => EntityPlace;

	/**
	 * @param user - The id of the user who moves it.
	 * @param entity - The entity, as it was when they chose to.
	 * @param shown - Gives the place the page shows for it, and stays true as that changes.
	 */
	constructor(user: string, entity: Pick<Entity, 'id' | 'title'>, shown: () => EntityPlace) {
		this.user = user;
		this.entity = entity;
		this.#shown = shown;
	}

	/** Whether the last try found the entity moved meanwhile, so that nothing was changed. */
	get met(): boolean {
		return this.#met !== undefined;
	}

	/** Where it is as far as this page knows: by the last try, until the campaign is read again after it. */
	get place(): EntityPlace {
		const shown = this.#shown();
		return this.#met && this.#met.content === shown.content ? this.#met : shown;
	}

	/**
	 * Whether a tap on a list leaves it where it is. Not after a try that failed: that may
	 * have arrived, and then the tap moves the entity back.
	 */
	isIn(list: string): boolean {
		return !this.problem && this.place.list === list;
	}

	/**
	 * Move it. While one try is under way, another does nothing. The server is asked first
	 * who is logged in, as for a text (`UnsavedText`).
	 *
	 * @returns The entity in its new list, or `undefined` when it was not moved.
	 */
	async to(api: Api, campaign: string, list: string): Promise<Read<EntityWithJournal> | undefined> {
		if (this.saving) return undefined;
		// What the user sees as they tap is what the move may replace.
		const { position } = this.place;
		this.saving = true;
		this.problem = undefined;
		this.#met = undefined;
		const answer =
			(await notTheirs(api, this.user)) ??
			(await correctEntity(api, campaign, this.entity.id, { based_on: position, list_id: list }));
		this.saving = false;
		if (answer.ok) {
			this.movedTo = answer.value.data.list_id;
			return answer.value;
		}
		if (answer.reason === 'changed-since') this.#meet(answer.position, answer.now.list_id);
		else this.problem = answer;
		return undefined;
	}

	#meet(position: string, list: string | undefined): void {
		const { list: before, content } = this.#shown();
		this.#met = { position, list: list ?? before, content };
	}
}
