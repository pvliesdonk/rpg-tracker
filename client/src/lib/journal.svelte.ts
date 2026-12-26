// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The journal of the entity whose panel is open, as the server last gave it, and
// the text that is written for it and not saved yet. Both are kept apart from the
// panel, which goes from the page while a save can still be under way.

import {
	addText,
	readCurrentUser,
	readEntity,
	SAVE_TIMEOUT,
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

/**
 * Why a text is not saved: its save failed, the user has yet to say which session it
 * goes into, or someone else than who typed it is logged in now.
 */
export type TextProblem = AddTextFailure | { reason: 'which-session' } | { reason: 'another-user' };

/** After these what was sent last is not saved, and is out of date, so it is not sent again as it was. */
const NOT_AGAIN: ReadonlySet<TextProblem['reason']> = new Set<TextProblem['reason']>([
	'saved-before',
	'session-moved-on',
	'no-such-session'
]);

/** After these what is sent next is another request: one for another session or user. */
const ANOTHER_REQUEST: ReadonlySet<TextProblem['reason']> = new Set<TextProblem['reason']>([
	...NOT_AGAIN,
	'which-session',
	'another-user'
]);

/** What a text needs to go on after the page is gone, without being saved twice. */
export interface TextAsTyped {
	readonly text: string;
	/** What the server recognises a repeat by. */
	readonly requestId: string;
	/** What was sent and may have arrived, if anything was. */
	readonly sent?: TextToAdd | undefined;
	/** The text of the last try, while no answer said that it was saved. A value kept before this was has only `sent`. */
	readonly tried?: string | undefined;
	/** Whether an earlier try did arrive, with another text. */
	readonly arrived: boolean;
	/** The moment of the last input, in milliseconds since 1970: which text the user typed last. */
	readonly typedAt: number;
}

/** Keeps one user's text about one entity over the end of the page (`kept-texts.svelte.ts`). */
export interface TextKeeper {
	/** The id of the user whose text it is. */
	readonly user: string;
	/** Keep it in place of what was kept, or nothing when it is empty. Gives whether that worked; `undefined` when empty. */
	keep: (typed: TextAsTyped) => boolean | undefined;
	/** What another tab kept of it since it was last kept or read here, if anything. */
	news: () => TextAsTyped | undefined;
}

/** Why what a user typed cannot go as theirs: the server says someone else is logged in, or does not say who. */
export async function notTheirs(
	api: Api,
	user: string
): Promise<({ ok: false } & (Failure | { reason: 'another-user' })) | undefined> {
	const answer = await readCurrentUser(api, AbortSignal.timeout(SAVE_TIMEOUT));
	if (!answer.ok) return answer;
	return answer.value.id === user ? undefined : { ok: false, reason: 'another-user' };
}

/** What is typed to add to one entity's journal, and what became of saving it. */
export class UnsavedText {
	/** Whether a save is under way. */
	saving: boolean = $state(false);
	/** Why the last save saved nothing; none before one, while one is under way and after one that did. */
	problem: TextProblem | undefined = $state.raw();
	/** Whether the browser keeps the text as it is now, or refused to; `undefined` without a text or a keeper. */
	kept: boolean | undefined = $state();
	/** Where the last text went, until the user goes on typing. */
	added: { readonly session: number; readonly wasThere: boolean } | undefined = $state.raw();

	/**
	 * What the server recognises a repeat by. It stays when the text is edited,
	 * until a save is confirmed (docs/design/api.md, Adding: `request_id`).
	 */
	#requestId: string = crypto.randomUUID();
	/** What was sent and may have arrived, which a next try of the same text sends again, its session included. */
	#sent: TextToAdd | undefined = $state.raw();
	/** Whether an earlier try did arrive, with another text: that one is in the journal, whatever becomes of a next try. */
	#arrived = $state(false);
	#text = $state('');
	#typedAt = 0;
	/** The text of the last try, while no answer said that it was saved, also when it never left the page. */
	#tried: string | undefined = $state();
	readonly #keeper: TextKeeper | undefined;

	/**
	 * @param keeper - Keeps what is typed, at each input; without one it goes with the page.
	 * @param typed - What was kept, to go on from.
	 */
	constructor(keeper?: TextKeeper, typed?: TextAsTyped) {
		this.#keeper = keeper;
		if (typed) this.take(typed);
	}

	/** The text, as it is typed, also while a save is under way. */
	get text(): string {
		return this.#text;
	}

	set text(text: string) {
		this.#text = text;
		this.#typedAt = Date.now();
		this.#keep();
	}

	/** The moment of the last input, in milliseconds since 1970: which text the user typed last. */
	get typedAt(): number {
		return this.#typedAt;
	}

	/** Whether there is nothing to save: blanks are nothing. */
	get isBlank(): boolean {
		return this.#text.trim() === '';
	}

	/** Go on from what was kept, by an earlier page or another tab. */
	take({ text, requestId, sent, tried, arrived, typedAt }: TextAsTyped): void {
		const isSame = requestId === this.#requestId;
		// Why the text before this one was not saved says nothing of the next.
		if (!isSame) this.problem = undefined;
		// The other tab may not have heard yet that this one tried.
		this.#tried = tried ?? sent?.text ?? (isSame ? this.#tried : undefined);
		this.#text = text;
		this.#requestId = requestId;
		this.#sent = sent;
		this.#arrived = arrived;
		this.#typedAt = typedAt;
		this.kept = true;
		this.added = undefined;
		this.#settleEmptied();
	}

	/** Start afresh, as when another tab saved the text or emptied it. */
	drop(): void {
		// With nothing here to drop, what is said is of a text this page saved itself.
		if (!this.isBlank) this.added = undefined;
		this.#text = '';
		this.#requestId = crypto.randomUUID();
		this.#sent = undefined;
		this.#arrived = false;
		this.#tried = undefined;
		this.kept = undefined;
		this.problem = undefined;
	}

	/**
	 * Forgets that a try of a text failed once that is emptied and none of it was sent:
	 * nothing of it can still arrive, so it says nothing of what is typed next.
	 */
	#settleEmptied(): void {
		if (!this.isBlank || this.#sent || this.#arrived) return;
		this.#tried = undefined;
		this.problem = undefined;
	}

	#keep(): void {
		this.#settleEmptied();
		this.kept = this.#keeper?.keep({
			text: this.#text,
			requestId: this.#requestId,
			sent: this.#sent,
			tried: this.#tried,
			arrived: this.#arrived,
			typedAt: this.#typedAt
		});
	}

	/** Whether an earlier try did arrive, with another text, which the field may still hold too. */
	get arrivedBefore(): boolean {
		return this.#arrived;
	}

	/**
	 * Whether a save was tried and no answer said that it was done, also in an earlier
	 * page: it failed, or the page went before the answer came.
	 */
	get tried(): boolean {
		return this.#tried !== undefined;
	}

	/** Whether a next try sends again what was sent before, so that nobody has to say which session it is for. */
	get repeats(): boolean {
		return this.#sent?.text === this.#text;
	}

	/** Whether a next try is of the same text as a try that failed, also one that never left the page. */
	get retries(): boolean {
		if (this.repeats) return true;
		// Without a reason, as in a page loaded since, by what was tried.
		const isAnother = this.problem !== undefined && ANOTHER_REQUEST.has(this.problem.reason);
		return this.#tried === this.#text && !isAnother;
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
	 * another does nothing. A text that is kept for a user goes only as theirs: another
	 * tab can have logged in as someone else, so the server is asked first. Each of the
	 * two requests has `SAVE_TIMEOUT`, so without any answer it takes twice that at most,
	 * after what `sessionOfText` takes.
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
		const id = this.#requestId;
		const request = await this.#request(sessionOfText);
		if (!request) {
			this.saving = false;
			if (id === this.#requestId) this.problem = { reason: 'which-session' };
			return undefined;
		}
		const answer = await this.#send(api, campaign, entity, request);
		this.saving = false;
		this.#catchUp();
		if (!answer?.ok) {
			this.#fail(answer, request);
			return undefined;
		}
		const { session, session_started } = answer.value;
		this.added = { session: session.number, wasThere: 'start' in request && !session_started };
		this.#confirm(request);
		return answer.value;
	}

	/** Sends a request, unless it cannot go as the user's whose text it is. */
	async #send(api: Api, campaign: string, entity: string, request: TextToAdd) {
		this.#catchUp();
		if (request.request_id !== this.#requestId) return undefined;
		// Kept from here on, so that a page loaded before the answer says that it was not saved.
		this.#tried = request.text;
		this.#keep();
		const refused = this.#keeper && (await notTheirs(api, this.#keeper.user));
		// Nothing went, so nothing counts as sent: a next try works out its session again.
		if (refused) return refused;
		this.#catchUp();
		return this.#keepSent(request) ? addText(api, campaign, entity, request) : undefined;
	}

	/**
	 * Takes what another tab wrote while this one waited, before this one writes over
	 * it: that is newer than what is here, unless the browser refused that.
	 */
	#catchUp(): void {
		const news = this.kept === false ? undefined : this.#keeper?.news();
		if (news) this.take(news);
	}

	/**
	 * Keeps a request before it goes, so that a page loaded before the answer sends the same again.
	 *
	 * @returns Whether it is to go: not once another tab saved it or threw it away.
	 */
	#keepSent(request: TextToAdd): boolean {
		if (request.request_id !== this.#requestId) return false;
		this.#sent = request;
		this.#keep();
		return true;
	}

	/** Takes what was saved from the field, unless another tab has gone on to a next text already. */
	#confirm(request: TextToAdd): void {
		if (request.request_id !== this.#requestId) return;
		this.#sent = undefined;
		this.#tried = undefined;
		this.#arrived = false;
		this.#requestId = crypto.randomUUID();
		// What was added goes from the field, and what was typed after it stays. Of a
		// text changed in the middle meanwhile, everything stays: nothing typed is lost.
		if (this.#text.startsWith(request.text))
			this.#text = this.#text.slice(request.text.length).trimStart();
		this.#keep();
	}

	/** The request to send: the last one again for the same text, and otherwise a new one. */
	async #request(
		sessionOfText: () => Promise<SessionOfText | undefined>
	): Promise<TextToAdd | undefined> {
		if (this.repeats) return this.#sent;
		// Both as they are now: another tab can save this text meanwhile and begin a next one.
		const asked = { request_id: this.#requestId, text: this.#text };
		const session = await sessionOfText();
		return session && { ...asked, ...session };
	}

	#fail(problem: TextProblem | undefined, request: TextToAdd): void {
		if (!problem || request.request_id !== this.#requestId) return;
		this.problem = problem;
		this.#tried = request.text;
		// The value belongs to what was saved then. The user is told so, and a save
		// they still ask for is of another text.
		if (problem.reason === 'saved-before') {
			this.#requestId = crypto.randomUUID();
			this.#arrived = true;
			this.#tried = undefined;
		}
		if (NOT_AGAIN.has(problem.reason)) this.#sent = undefined;
		this.#keep();
	}
}
