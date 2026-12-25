// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The journal of the entity whose panel is open, as last read from the server.

import { readEntity, type Api, type Entry, type Failure } from '#lib/api/client.ts';

/**
 * Reads one entity's journal, and holds what the last read gave. Another entity
 * gets a reader of its own, so an answer that comes late never shows in the
 * wrong panel.
 */
export class JournalReader {
	/** The entries in the order of their sessions; none until a read has succeeded, and a read that fails leaves them. */
	entries: readonly Entry[] | undefined = $state.raw();
	/** Why the last read failed; none while one is under way or after one that did not. */
	failure: Failure | undefined = $state.raw();
	/** Whether the last read to end failed, which stays so while the next one is under way. */
	failed: boolean = $state(false);

	readonly #api: Api;
	readonly #campaign: string;
	readonly #entity: string;
	/** How many reads were asked for: the number of the latest. */
	#asked = 0;

	constructor(api: Api, campaign: string, entity: string) {
		this.#api = api;
		this.#campaign = campaign;
		this.#entity = entity;
	}

	/**
	 * Read the journal from the server, afresh each time. Of reads that overlap
	 * only the one asked for last counts, whichever is answered last.
	 */
	async read(): Promise<void> {
		this.failure = undefined;
		this.#asked += 1;
		const asked = this.#asked;
		const answer = await readEntity(this.#api, this.#campaign, this.#entity);
		if (asked !== this.#asked) return;
		this.failed = !answer.ok;
		if (answer.ok) this.entries = answer.value.data.journal;
		else this.failure = answer;
	}
}
