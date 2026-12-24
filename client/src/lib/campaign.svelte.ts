// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The campaign the notebook shows, as last read from the server. Kept apart
// from the API client, which stays free of Svelte.

import {
	readCampaigns,
	readEntities,
	readLists,
	type Answer,
	type Api,
	type Campaign,
	type Entity,
	type Failure,
	type List,
	type Read
} from '#lib/api/client.ts';

/** A campaign with what is in it, each read with its own position. */
export interface CampaignContent {
	readonly campaign: Campaign;
	/** The lists in use, in the campaign's order: the archived ones are left out. */
	readonly lists: Read<readonly List[]>;
	/** The entities of all lists together, most recently changed first. */
	readonly entities: Read<readonly Entity[]>;
}

/** Reads the notebook's campaign, and holds what the last read gave. */
export class CampaignReader {
	/** What was last read; a read that fails leaves it. */
	content: CampaignContent | undefined = $state.raw();
	/** Why the last read failed; none while one is under way or after one that did not. */
	failure: Failure | undefined = $state.raw();
	/** Whether the last read to end failed, which stays so while the next one is under way. */
	failed: boolean = $state(false);

	readonly #api: Api;
	/** How many reads were asked for: the number of the latest. */
	#asked = 0;

	constructor(api: Api) {
		this.#api = api;
	}

	/**
	 * Read the campaign from the server, afresh each time. Of reads that
	 * overlap only the one asked for last counts, whichever is answered last.
	 */
	async read(): Promise<void> {
		this.failure = undefined;
		this.#asked += 1;
		const asked = this.#asked;
		const answer = await readContent(this.#api);
		if (asked !== this.#asked) return;
		this.failed = !answer.ok;
		if (answer.ok) this.content = answer.value;
		else this.failure = answer;
	}
}

async function readContent(api: Api): Promise<Answer<CampaignContent>> {
	const campaigns = await readCampaigns(api);
	if (!campaigns.ok) return campaigns;
	// The notebook has one campaign, which the server makes before it starts
	// (docs/design/storage.md, The first campaign), so an answer with none is
	// not one to show.
	const campaign = campaigns.value.data[0];
	if (!campaign) return { ok: false, reason: 'unreadable' };
	const [lists, entities] = await Promise.all([
		readLists(api, campaign.id),
		readEntities(api, campaign.id)
	]);
	if (!lists.ok) return lists;
	if (!entities.ok) return entities;
	const { position, data } = lists.value;
	const inUse = { position, data: data.filter((list) => !list.archived) };
	return { ok: true, value: { campaign, lists: inUse, entities: entities.value } };
}
