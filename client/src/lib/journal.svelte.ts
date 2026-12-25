// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The journal of the entity whose panel is open, as the server last gave it, and
// the text that is written for it and not saved yet. Both are kept apart from the
// panel, which goes from the page while a save can still be under way.

import {
	addText,
	readEntity,
	type AddedText,
	type AddTextFailure,
	type Api,
	type Entry,
	type Failure,
	type SessionOfText,
	type TextToAdd
} from '#lib/api/client.ts';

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

	/** Take the entries that the answer to a write gave, which are newer than those of a read under way. */
	take(entries: readonly Entry[]): void {
		this.#asked += 1;
		this.failure = undefined;
		this.failed = false;
		this.entries = entries;
	}
}

/** Why a text is not saved: its save failed, or the user has yet to say which session it goes into. */
export type TextProblem = AddTextFailure | { reason: 'which-session' };

/** After these what was sent last is not saved, and is out of date, so it is not sent again as it was. */
const NOT_AGAIN: ReadonlySet<TextProblem['reason']> = new Set<TextProblem['reason']>([
	'saved-before',
	'session-moved-on',
	'no-such-session'
]);

/** What is typed to add to one entity's journal, and what became of saving it. */
export class UnsavedText {
	/** The text, as it is typed, also while a save is under way. */
	text: string = $state('');
	/** Whether a save is under way. */
	saving: boolean = $state(false);
	/** Why the last save saved nothing; none before one, while one is under way and after one that did. */
	problem: TextProblem | undefined = $state.raw();
	/** Where the last text went, until the user goes on typing. */
	added: { readonly session: number; readonly wasThere: boolean } | undefined = $state.raw();

	/**
	 * What the server recognises a repeat by. It stays when the text is edited,
	 * until a save is confirmed (docs/design/api.md, Adding: `request_id`).
	 */
	#requestId = crypto.randomUUID();
	/** What was sent and may have arrived, which a next try of the same text sends again, its session included. */
	#sent: TextToAdd | undefined = $state.raw();
	/** Whether an earlier try did arrive, with another text: that one is in the journal, whatever becomes of a next try. */
	#arrived = $state(false);

	/** Whether a next try sends again what was sent before, so that nobody has to say which session it is for. */
	get repeats(): boolean {
		return this.#sent?.text === this.text;
	}

	/** Which session a next try goes into when it sends again what was sent before; `undefined` for any other try. */
	get sentFor(): SessionOfText | undefined {
		return this.repeats ? this.#sent : undefined;
	}

	/** Whether a try that seemed to fail arrived or may have, so that the text may be in the journal already. */
	get mayHaveArrived(): boolean {
		return (this.#arrived || this.#sent !== undefined) && this.problem?.reason !== 'no-such-entity';
	}

	/**
	 * Save it. A failure is kept in `problem`, and what is typed stays. Once it is
	 * saved, only what was typed since is left. While one save is under way,
	 * another does nothing.
	 *
	 * @param entity - The id of the entity it is about.
	 * @param sessionOfText - Which session it goes into, asked unless this repeats a
	 *     request; `undefined` when the user has yet to say.
	 * @returns The server's answer, or `undefined` when nothing was saved.
	 */
	async save(
		api: Api,
		campaign: string,
		entity: string,
		sessionOfText: () => Promise<SessionOfText | undefined>
	): Promise<AddedText | undefined> {
		if (this.saving) return undefined;
		this.saving = true;
		this.problem = undefined;
		this.added = undefined;
		const request = await this.#request(sessionOfText);
		if (!request) {
			this.saving = false;
			this.problem = { reason: 'which-session' };
			return undefined;
		}
		this.#sent = request;
		const answer = await addText(api, campaign, entity, request);
		this.saving = false;
		if (!answer.ok) {
			this.#fail(answer);
			return undefined;
		}
		const { session, session_started } = answer.value;
		this.added = { session: session.number, wasThere: 'start' in request && !session_started };
		this.#sent = undefined;
		this.#arrived = false;
		this.#requestId = crypto.randomUUID();
		// What was added goes from the field, and what was typed after it stays. Of a
		// text changed in the middle meanwhile, everything stays: nothing typed is lost.
		if (this.text.startsWith(request.text))
			this.text = this.text.slice(request.text.length).trimStart();
		return answer.value;
	}

	/** The request to send: the last one again for the same text, and otherwise a new one. */
	async #request(
		sessionOfText: () => Promise<SessionOfText | undefined>
	): Promise<TextToAdd | undefined> {
		if (this.repeats) return this.#sent;
		const text = this.text;
		const session = await sessionOfText();
		return session && { request_id: this.#requestId, text, ...session };
	}

	#fail(problem: AddTextFailure): void {
		this.problem = problem;
		// The value belongs to what was saved then. The user is told so, and a save
		// they still ask for is of another text.
		if (problem.reason === 'saved-before') {
			this.#requestId = crypto.randomUUID();
			this.#arrived = true;
		}
		if (NOT_AGAIN.has(problem.reason)) this.#sent = undefined;
	}
}
