// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The correction of an entity's title and summary that a user types and that is not
// saved yet. It is kept apart from the sheet it is typed in, which goes from the page
// when it closes, and in the browser until the server has it (`kept-texts.svelte.ts`).

import {
	correctEntity,
	type Answer,
	type Api,
	type CorrectEntityFailure,
	type Entity,
	type EntityFields,
	type EntityWithJournal,
	type Read
} from '#lib/api/client.ts';
import type { CampaignContent } from '#lib/campaign.svelte.ts';
import { notTheirs } from '#lib/journal.svelte.ts';

/** The title and the summary of an entity, as they are or as someone types them. */
export type EntityWords = Required<Pick<EntityFields, 'title' | 'summary'>>;

/**
 * What a user corrects: an entity's title and summary as they last read each, and the
 * `position` of the first of those reads. Of a field that was changed after that, what they
 * read is what they chose about (`choose`).
 */
export interface CorrectionStart extends EntityWords {
	readonly position: string;
}

/** Which fields were changed by someone else meanwhile, each as it is now, and up to which change that is true. */
export interface ChangedMeanwhile {
	readonly position: string;
	readonly now: EntityFields;
}

/** Two versions of each field that was changed meanwhile, for the user to choose from. */
export interface CorrectionChoice {
	/** What the entity has now. */
	readonly theirs: EntityFields;
	/** What the user typed. */
	readonly mine: EntityFields;
	/** What else they corrected, which a save sends whichever they choose. */
	readonly besides: EntityFields;
}

/** Why a correction is not saved, but for a field that was changed meanwhile, which is in `changed`. */
export type CorrectionProblem =
	Exclude<CorrectEntityFailure, { reason: 'changed-since' }> | { readonly reason: 'another-user' };

/** What a correction needs to go on after the page is gone. */
export interface CorrectionAsTyped {
	/** Both fields as they are typed, a title that is emptied too. */
	readonly words: EntityWords;
	/** What the user started from. */
	readonly start: CorrectionStart;
	/** All that was sent and may have arrived. */
	readonly sent?: readonly EntityFields[] | undefined;
	/** Whether a save was tried and no answer said what became of it. */
	readonly tried?: boolean | undefined;
	/** What the last save was refused for. */
	readonly changed?: ChangedMeanwhile | undefined;
	/** The moment of the last input, in milliseconds since 1970: what the user typed last. */
	readonly typedAt: number;
}

/** Keeps one user's correction of one entity over the end of the page (`kept-texts.svelte.ts`). */
export interface CorrectionKeeper {
	/** The id of the user who typed it. */
	readonly user: string;
	/** Keep it in place of what was kept, or nothing when it corrects nothing. Gives whether that worked; `undefined` for nothing. */
	keep: (typed: CorrectionAsTyped) => boolean | undefined;
	/** What another tab kept of it since it was last kept or read here, if anything. */
	news: () => CorrectionAsTyped | undefined;
}

/** After these the server has said that it saved nothing, so that nothing of that try can still show up. */
const SAVED_NOTHING: ReadonlySet<CorrectEntityFailure['reason']> = new Set<
	CorrectEntityFailure['reason']
>(['changed-since', 'login-ended', 'not-a-member', 'no-such-entity']);

const NOTHING: CorrectionStart = { position: '', title: '', summary: '' };
const NAMES = ['title', 'summary'] as const;

function isSame(one: EntityFields, other: EntityFields): boolean {
	return NAMES.every((name) => one[name] === other[name]);
}

function hasFields(fields: EntityFields): boolean {
	return Object.keys(fields).length > 0;
}

/** Every set of fields once. */
function withFields(
	all: readonly EntityFields[],
	more: readonly EntityFields[]
): readonly EntityFields[] {
	return more.reduce<readonly EntityFields[]>(
		(sofar, fields) => (sofar.some((each) => isSame(each, fields)) ? sofar : [...sofar, fields]),
		all
	);
}

/** The fields for which `is` holds. */
function fieldsWhere(
	fields: EntityFields,
	is: (name: (typeof NAMES)[number]) => boolean
): EntityFields {
	const { title, summary } = fields;
	return {
		...(title !== undefined && is('title') && { title }),
		...(summary !== undefined && is('summary') && { summary })
	};
}

/** What a user types to correct an entity, and what became of saving it. */
export class UnsavedCorrection {
	/** Whether a save is under way. */
	saving: boolean = $state(false);
	/** Why the last save saved nothing, unless that is in `changed`; none before one, while one is under way and after one that did. */
	problem: CorrectionProblem | undefined = $state.raw();
	/** Whether the browser keeps it as it is now, or refused to; `undefined` with nothing corrected or without a keeper. */
	kept: boolean | undefined = $state();

	#title = $state('');
	#summary = $state('');
	#start: CorrectionStart = $state.raw(NOTHING);
	/** All that was sent and may have arrived, since nobody can tell a try whose answer is lost from one that never came. */
	#sent: readonly EntityFields[] = $state.raw([]);
	#tried = $state(false);
	#changed: ChangedMeanwhile | undefined = $state.raw();
	#typedAt = 0;
	readonly #keeper: CorrectionKeeper | undefined;

	/**
	 * @param keeper - Keeps what is typed, at each input; without one it goes with the page.
	 * @param typed - What was kept, to go on from.
	 */
	constructor(keeper?: CorrectionKeeper, typed?: CorrectionAsTyped) {
		this.#keeper = keeper;
		if (typed) this.take(typed);
	}

	/** The title, as it is typed. */
	get title(): string {
		return this.#title;
	}

	set title(title: string) {
		this.#title = title;
		this.#keepInput();
	}

	/** The summary, as it is typed. It is one line: a line break in it, as one that is pasted, becomes a space. */
	get summary(): string {
		return this.#summary;
	}

	set summary(summary: string) {
		this.#summary = summary.replace(/\r\n|[\r\n]/g, ' ');
		this.#keepInput();
	}

	/** The moment of the last input, in milliseconds since 1970. */
	get typedAt(): number {
		return this.#typedAt;
	}

	/**
	 * What a save sends: each field that differs from what the user started from. Also one
	 * that is as it was then, once a try with another value may have arrived.
	 */
	get #fields(): EntityFields {
		return fieldsWhere(
			this.#words,
			(name) =>
				this.#words[name] !== this.#start[name] ||
				this.#sent.some((each) => each[name] !== undefined)
		);
	}

	get #words(): EntityWords {
		return { title: this.#title, summary: this.#summary };
	}

	/** Whether there is nothing to save. An emptied title is something, though it cannot be saved. */
	get isBlank(): boolean {
		return !hasFields(this.#fields);
	}

	/** Whether it can be saved: an entity has a title. */
	get isComplete(): boolean {
		return this.#title.trim() !== '';
	}

	/** Whether a try that seemed to fail may have arrived. */
	get mayHaveArrived(): boolean {
		return this.#sent.length > 0;
	}

	/** Whether a save was tried and no answer said what became of it, also in an earlier page. */
	get tried(): boolean {
		return this.#tried;
	}

	/** Which fields the last save was refused for, also in an earlier page: they were changed by someone else meanwhile. */
	get changed(): ChangedMeanwhile | undefined {
		return this.#changed;
	}

	/**
	 * What the user has to choose about before a save can go through: what is typed for each
	 * field that was changed meanwhile, or what the entity has there now. None while it is
	 * being saved or has no title, nor of a field that is typed as it is now or taken back.
	 */
	get choice(): CorrectionChoice | undefined {
		const now = this.#changed?.now;
		if (!now || this.saving || !this.isComplete) return undefined;
		const fields = this.#fields;
		const theirs = fieldsWhere(
			now,
			(name) => fields[name] !== undefined && fields[name] !== now[name]
		);
		if (!hasFields(theirs)) return undefined;
		return {
			theirs,
			mine: fieldsWhere(fields, (name) => theirs[name] !== undefined),
			besides: fieldsWhere(fields, (name) => now[name] === undefined)
		};
	}

	/**
	 * Choose one version of the fields in `choice`, which a save then goes on with: with the
	 * user's own it replaces what they saw there, and nothing that came after that.
	 *
	 * The start keeps its `position`: a refusal names only what was sent, so of another field
	 * nobody knows yet whether it was changed as well.
	 *
	 * @returns Whether that holds: not when another tab has made something else of it, which then shows here.
	 */
	choose(version: 'mine' | 'theirs'): boolean {
		if (this.#catchUp()) return false;
		const theirs = this.choice?.theirs;
		if (!theirs) return false;
		this.#start = { ...this.#start, ...theirs };
		if (version === 'theirs') {
			this.#title = theirs.title ?? this.#title;
			this.#summary = theirs.summary ?? this.#summary;
		}
		this.#changed = undefined;
		this.#keep();
		return true;
	}

	/** Whether a next save tries the same again, as the same user. */
	get retries(): boolean {
		return this.#tried && !this.saving && this.problem?.reason !== 'another-user';
	}

	/** Correct what the user reads now. What is typed already goes on from what it started from. */
	begin(start: CorrectionStart): void {
		if (this.isBlank && !this.saving) this.#restart(start);
	}

	/** Go on from what was kept, by an earlier page or another tab. */
	take({ words, start, sent = [], tried, changed, typedAt }: CorrectionAsTyped): void {
		// Of the same correction the other tab may not have heard yet what this one sent. Before
		// anything was, what is typed there was never tried, whatever was tried here.
		const goesOn = start.position === this.#start.position;
		if (!goesOn) this.problem = undefined;
		this.#title = words.title;
		this.#summary = words.summary;
		this.#start = start;
		this.#sent = goesOn ? withFields(this.#sent, sent) : sent;
		this.#tried = tried ?? (goesOn && this.#tried && this.mayHaveArrived);
		this.#changed = changed;
		this.#typedAt = typedAt;
		this.kept = true;
	}

	/** Correct nothing any more, as when another tab saved it or threw it away. */
	drop(): void {
		this.#restart(this.#start);
	}

	/** Throw away what is typed. */
	discard(): void {
		this.drop();
		this.#keep();
	}

	#restart(start: CorrectionStart): void {
		this.#start = start;
		this.#title = start.title;
		this.#summary = start.summary;
		this.#sent = [];
		this.kept = undefined;
		this.#settle();
	}

	/** Says nothing any more of earlier saves. */
	#settle(): void {
		this.#tried = false;
		this.#changed = undefined;
		this.problem = undefined;
	}

	#keepInput(): void {
		this.#typedAt = Date.now();
		this.#keep();
	}

	#keep(): void {
		if (this.isBlank) this.#settle();
		this.kept = this.#keeper?.keep({
			words: this.#words,
			start: this.#start,
			sent: this.#sent.length > 0 ? this.#sent : undefined,
			tried: this.#tried || undefined,
			changed: this.#changed,
			typedAt: this.#typedAt
		});
	}

	/**
	 * Save it. A failure is kept in `problem`, or in `changed`, and what is typed stays.
	 * While one save is under way, another does nothing. The server is asked first who is
	 * logged in, as for a text (`UnsavedText`). Nothing is sent when another tab has
	 * typed something else, which then shows here.
	 *
	 * @returns The entity as the server has it now, or `undefined` when nothing was saved.
	 */
	async save(
		api: Api,
		campaign: string,
		entity: string
	): Promise<Read<EntityWithJournal> | undefined> {
		if (this.saving || !this.#canGo()) return undefined;
		this.saving = true;
		this.problem = undefined;
		this.#changed = undefined;
		// Kept from here on, so that a page loaded before the answer says that it was not saved.
		this.#tried = true;
		this.#keep();
		const [{ position }, words] = [this.#start, this.#words];
		const answer = await this.#send(api, campaign, entity, words);
		this.#catchUp();
		this.saving = false;
		// Unless another tab has saved this one and begun another.
		if (answer && this.#start.position === position) this.#settleWith(answer, words);
		return answer?.ok ? answer.value : undefined;
	}

	/** Whether there is something to send that no other tab has made something else of. */
	#canGo(): boolean {
		return !this.#isChangedElsewhere() && !this.isBlank && this.isComplete;
	}

	/** Sends it, unless it cannot go as the user's who typed it, or is not what is typed any more. */
	async #send(
		api: Api,
		campaign: string,
		entity: string,
		words: EntityWords
	): Promise<
		Answer<Read<EntityWithJournal>, CorrectEntityFailure | CorrectionProblem> | undefined
	> {
		const refused = this.#keeper && (await notTheirs(api, this.#keeper.user));
		// Nothing went, so nothing counts as sent.
		if (refused) return refused;
		if (!this.#canGo() || !isSame(words, this.#words)) return undefined;
		const [fields, before] = [this.#fields, this.#sent];
		// Kept before it goes, so that a page loaded before the answer knows it for the user's own.
		this.#sent = withFields(before, [fields]);
		this.#keep();
		const answer = await this.#replacingKnown((position) =>
			correctEntity(api, campaign, entity, { based_on: position, ...fields })
		);
		const wasSent = before.some((each) => isSame(each, fields));
		if (!answer.ok && SAVED_NOTHING.has(answer.reason) && !wasSent)
			this.#sent = this.#sent.filter((each) => !isSame(each, fields));
		return answer;
	}

	/**
	 * Sends a correction, and once more when the user knows what it was refused for: it is
	 * what they started from or chose to replace, or their own, of an earlier try that did
	 * arrive, its answer lost, after which they typed on. The second is based on what the
	 * refusal gave, so that it overwrites nobody who changed the field after that.
	 */
	async #replacingKnown(
		correct: (position: string) => ReturnType<typeof correctEntity>
	): ReturnType<typeof correctEntity> {
		const answer = await correct(this.#start.position);
		const isKnown =
			!answer.ok && answer.reason === 'changed-since' && !hasFields(this.#news(answer.now));
		return isKnown ? correct(answer.position) : answer;
	}

	/** Those that are neither what the user read there last nor sent from here. */
	#news(now: EntityFields): EntityFields {
		return fieldsWhere(
			now,
			(name) =>
				now[name] !== this.#start[name] && !this.#sent.some((each) => each[name] === now[name])
		);
	}

	#settleWith(
		answer: Answer<Read<EntityWithJournal>, CorrectEntityFailure | CorrectionProblem>,
		words: EntityWords
	): void {
		if (answer.ok) this.#confirm(answer.value, words);
		// Nothing is left of it when another tab saved the same or threw it away.
		else if (!this.isBlank) this.#fail(answer);
	}

	#fail(failure: CorrectEntityFailure | CorrectionProblem): void {
		if (failure.reason === 'changed-since') {
			const news = this.#news(failure.now);
			const now = hasFields(news) ? news : failure.now;
			this.#changed = { position: failure.position, now };
			this.#tried = false;
			// What came of earlier tries of these is known now: it is not what the entity has.
			this.#sent = this.#sent
				.map((each) => fieldsWhere(each, (name) => now[name] === undefined))
				.filter(hasFields);
		} else this.problem = failure;
		this.#keep();
	}

	/**
	 * Goes on from what the server has now.
	 *
	 * @param words - Both fields when it was sent: what another tab typed since stays.
	 */
	#confirm({ position, data }: Read<EntityWithJournal>, words: EntityWords): void {
		const typed = this.#words;
		this.#restart({ position, title: data.title, summary: data.summary });
		if (typed.title !== words.title) this.#title = typed.title;
		if (typed.summary !== words.summary) this.#summary = typed.summary;
		this.#keep();
	}

	/** Takes what another tab wrote, before this one writes over it. Gives whether there was anything. */
	#catchUp(): boolean {
		// What the browser refused is newer than what it has.
		const news = this.kept === false ? undefined : this.#keeper?.news();
		if (news) this.take(news);
		return news !== undefined;
	}

	/** Takes what another tab wrote, and gives whether that is another text. */
	#isChangedElsewhere(): boolean {
		const words = this.#words;
		this.#catchUp();
		return !isSame(words, this.#words);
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
