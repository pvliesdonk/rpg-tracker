// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// An entity that is being added and is not saved yet, with its first entry. It
// is kept apart from the sheet it is typed in, which goes from the page when it
// closes.

import {
	addEntity,
	type AddEntityFailure,
	type Api,
	type Entity,
	type EntityToAdd,
	type Session,
	type SessionOfText
} from '#lib/api/client.ts';

/** Why an entity is not saved: its save failed, or the user has yet to say which session its first entry goes into. */
export type EntityProblem = AddEntityFailure | { reason: 'which-session' };

/** An entity the server has now. */
export interface SavedEntity {
	readonly entity: Entity;
	/** The session its first entry went into; null when it has none. */
	readonly session: Session | null;
	/** Whether that session was to be started and had been already. */
	readonly wasThere: boolean;
}

/** After these what was sent last is not saved, and is out of date, so it is not sent again as it was. */
const NOT_AGAIN: readonly EntityProblem['reason'][] = [
	'saved-before',
	'session-moved-on',
	'no-such-session'
];

/** What is typed of an entity to add, and what became of saving it. */
export class UnsavedEntity {
	/** The title, as it is typed. */
	title: string = $state('');
	/** The id of the list it goes into. */
	list: string;
	/** The first entry, as it is typed; blank for none. */
	entry: string = $state('');
	/** Whether a save is under way. */
	saving: boolean = $state(false);
	/** Why the last save failed; none before one, while one is under way and after one that did not. */
	problem: EntityProblem | undefined = $state.raw();

	/**
	 * What the server recognises a repeat by, so that a second try after a lost
	 * answer adds nothing twice. It stays when the text is edited
	 * (docs/design/api.md, Adding: `request_id`).
	 */
	#requestId = crypto.randomUUID();
	/** What was sent and may have arrived, which a next try of the same text sends again, its session included. */
	#sent: EntityToAdd | undefined = $state.raw();

	/** @param list - The id of the list to start on. */
	constructor(list: string) {
		this.list = $state(list);
	}

	/** Whether there is a first entry, so that a session is needed. */
	get hasEntry(): boolean {
		return this.entry.trim() !== '';
	}

	/**
	 * Which session the first entry goes into when a next try sends again what was
	 * sent before, so that nobody has to say it; `undefined` for any other try.
	 */
	get sentFor(): SessionOfText | undefined {
		return this.#repeats ? this.#sent?.first_entry : undefined;
	}

	/** Whether what is typed is what was sent before. */
	get #repeats(): boolean {
		const sent = this.#sent;
		return (
			sent?.title === this.title &&
			sent.list_id === this.list &&
			(sent.first_entry?.text ?? '') === (this.hasEntry ? this.entry : '')
		);
	}

	/**
	 * Save it. A failure is kept in `problem`, and the same text can then be
	 * saved again. While one save is under way, another does nothing.
	 *
	 * @param sessionOfText - Which session the first entry goes into, asked only when
	 *     there is one and this repeats no request; `undefined` when the user has
	 *     yet to say.
	 * @returns What the server has now, or `undefined` when nothing was saved.
	 */
	async save(
		api: Api,
		campaign: string,
		sessionOfText: () => Promise<SessionOfText | undefined>
	): Promise<SavedEntity | undefined> {
		if (this.saving) return undefined;
		this.saving = true;
		this.problem = undefined;
		const request = await this.#request(sessionOfText);
		if (!request) {
			this.saving = false;
			this.problem = { reason: 'which-session' };
			return undefined;
		}
		this.#sent = request;
		const answer = await addEntity(api, campaign, request);
		this.saving = false;
		if (!answer.ok) {
			this.#fail(answer);
			return undefined;
		}
		const { data, session, session_started } = answer.value;
		const starts = request.first_entry !== undefined && 'start' in request.first_entry;
		return { entity: data, session, wasThere: starts && !session_started };
	}

	/** The request to send: the last one again for the same text, and otherwise a new one. */
	async #request(
		sessionOfText: () => Promise<SessionOfText | undefined>
	): Promise<EntityToAdd | undefined> {
		if (this.#repeats) return this.#sent;
		const entity = {
			request_id: this.#requestId,
			list_id: this.list,
			title: this.title,
			summary: ''
		};
		if (!this.hasEntry) return entity;
		const text = this.entry;
		const session = await sessionOfText();
		return session && { ...entity, first_entry: { text, ...session } };
	}

	#fail(problem: AddEntityFailure): void {
		this.problem = problem;
		// The value belongs to what was saved then. The user is told so, and a
		// save they still ask for is of another entity.
		if (problem.reason === 'saved-before') this.#requestId = crypto.randomUUID();
		if (NOT_AGAIN.includes(problem.reason)) this.#sent = undefined;
	}
}
