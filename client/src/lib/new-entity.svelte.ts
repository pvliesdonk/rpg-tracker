// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// An entity that is being added and is not saved yet. It is kept apart from the
// sheet it is typed in, which goes from the page when it closes.

import { addEntity, type AddEntityFailure, type Api, type Entity } from '#lib/api/client.ts';

/** What is typed of an entity to add, and what became of saving it. */
export class UnsavedEntity {
	/** The title, as it is typed. */
	title: string = $state('');
	/** The id of the list it goes into. */
	list: string;
	/** Whether a save is under way. */
	saving: boolean = $state(false);
	/** Why the last save failed; none before one, while one is under way and after one that did not. */
	problem: AddEntityFailure | undefined = $state.raw();

	/**
	 * What the server recognises a repeat by, so that a second try after a lost
	 * answer adds nothing twice. It stays when the text is edited
	 * (docs/design/api.md, Adding: `request_id`).
	 */
	#requestId = crypto.randomUUID();

	/** @param list - The id of the list to start on. */
	constructor(list: string) {
		this.list = $state(list);
	}

	/**
	 * Save it. A failure is kept in `problem`, and the same text can then be
	 * saved again. While one save is under way, another does nothing.
	 *
	 * @returns The entity as the server has it, or `undefined` when none was saved.
	 */
	async save(api: Api, campaign: string): Promise<Entity | undefined> {
		if (this.saving) return undefined;
		this.saving = true;
		this.problem = undefined;
		const answer = await addEntity(api, campaign, {
			request_id: this.#requestId,
			list_id: this.list,
			title: this.title,
			summary: ''
		});
		this.saving = false;
		if (answer.ok) return answer.value.data;
		// The value belongs to what was saved then. The user is told so, and a
		// save they still ask for is of another entity.
		if (answer.reason === 'saved-before') this.#requestId = crypto.randomUUID();
		this.problem = answer;
		return undefined;
	}
}
