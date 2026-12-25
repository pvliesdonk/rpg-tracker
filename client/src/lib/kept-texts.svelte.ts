// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The texts for entities' journals that are typed and not saved, kept in the
// browser until the server has them. What a browser keeps, when, and how it
// refuses: docs/design/reference/kept-text.md. What is kept, for how long, and who
// can read it: docs/design/threat-model.md, Assets, On the phone.

import { SvelteMap } from 'svelte/reactivity';
import type { TextToAdd } from '#lib/api/client.ts';
import { UnsavedText, type TextAsTyped, type TextKeeper } from '#lib/journal.svelte.ts';

/**
 * What each key starts with; the user's id, a dot and the entity's id follow. It is
 * this module's alone: `refresh` removes whatever else it finds under it.
 */
const PREFIX = 'whatshisname.text.';

/** What is kept of one text, under one key, so that no crash can part it. */
interface KeptText extends TextAsTyped {
	/** The entity's title, to name it by when the entity is gone. */
	readonly title: string;
}

/** A text that is not saved, and what it is about. */
export interface WaitingText {
	/** The id of the user who typed it. */
	readonly user: string;
	/** The id of the entity. */
	readonly entity: string;
	/** The entity's title as it was when the text was typed. */
	readonly title: string;
	readonly text: UnsavedText;
}

/** The place of a text: whose it is, and which entity it is about. */
type Place = Omit<WaitingText, 'text'>;

/**
 * Gives the text a user is typing about an entity, the same one each time while it
 * is not saved, also to a page loaded later. Each user has their own, which stay
 * when the login ends and show to nobody else.
 *
 * With one text open in two tabs the last input wins, and the other tab follows it,
 * but not under the hands of someone who types: while the page has the focus, a field
 * with text in it changes only by a save of its own.
 */
export class KeptTexts {
	readonly #storage: () => Storage;
	/** By key, the text of each place that was opened, an empty one too. */
	// eslint-disable-next-line svelte/prefer-svelte-reactivity -- nothing on the screen follows it, and `of` fills it while a value is derived
	readonly #texts = new Map<string, UnsavedText>();
	/** By key, what this page last wrote or read there: anything else was written by another tab since. */
	// eslint-disable-next-line svelte/prefer-svelte-reactivity -- nothing on the screen follows it, and `of` fills it while a value is derived
	readonly #known = new Map<string, string>();
	/** By key, the texts that are not empty. */
	readonly #waiting = new SvelteMap<string, WaitingText>();
	/** The page's window, once it follows other tabs. */
	#window: Window | undefined;

	/**
	 * @param storage - Gives the browser's storage. It may throw, as may the
	 *     storage: then a text lasts as long as the page, and says so (`kept`).
	 */
	constructor(storage: () => Storage) {
		this.#storage = storage;
	}

	/** The text a user is typing about an entity. */
	of(place: Place): UnsavedText {
		const key = keyOf(place);
		const open = this.#texts.get(key);
		// One that is emptied after a try that may have arrived still has its request: typed
		// again in this page, the same text goes as the same.
		if (open && (open.saving || !open.isBlank || open.mayHaveArrived)) return open;
		return this.#open(key, place, this.#read(key));
	}

	/** The texts of a user that are not saved, as far as this page knows of them. */
	waitingOf(user: string): WaitingText[] {
		return [...this.#waiting.values()].filter((each) => each.user === user);
	}

	/**
	 * Take up what the browser keeps of a user, by this page or another tab. To be
	 * called once the campaign was read, which says that this user is logged in and
	 * which entities are gone.
	 */
	refresh(user: string): void {
		for (const key of this.#keysOf(user))
			if (!isKey(key)) this.#remove(key);
			else if (!this.#isTypedIn(key)) this.#takeUp(key);
		for (const { text } of this.waitingOf(user))
			if (text.problem?.reason === 'another-user') text.problem = undefined;
	}

	/**
	 * Take up what another tab wrote while this page was out of sight. To be called as
	 * the page is shown again, before anyone can type in it: a page that was frozen
	 * heard of nothing, and its next input would go over what was typed there. At any
	 * other moment `refresh` is the one to call: this changes a field also under the
	 * hands of someone who types in it.
	 *
	 * A text whose key is gone stays: whether it was saved there or the browser deleted
	 * it does not show. Sent again, its `request_id` keeps it from being added twice.
	 */
	showAgain(user: string): void {
		for (const key of this.#keysOf(user).filter(isKey)) this.#takeUp(key);
	}

	/**
	 * Follow what other tabs write, but for a field that someone types in here: the
	 * tab they type in has the focus, and only the others follow.
	 *
	 * @returns A function that stops following.
	 */
	followTabs(window: Window): () => void {
		this.#window = window;
		const listener = ({ key, newValue }: StorageEvent) => {
			// No key means that everything was cleared, which says nothing of a text.
			const text = key === null ? undefined : this.#texts.get(key);
			if (key === null || !text || text.kept === false) return;
			if (this.#isTypedIn(key)) return;
			if (this.#item(key) !== null) this.#takeUp(key);
			else if (newValue === null) {
				// Saved there, or emptied.
				this.#forget(key);
				text.drop();
			}
		};
		window.addEventListener('storage', listener);
		return () => {
			window.removeEventListener('storage', listener);
		};
	}

	/** Whether someone may be typing on in the text of a key. */
	#isTypedIn(key: string): boolean {
		const text = this.#texts.get(key);
		return !!text && !text.isBlank && (this.#window?.document.hasFocus() ?? false);
	}

	/** Has the text of a key be what the browser keeps there, unless it refused what is typed here. */
	#takeUp(key: string): void {
		const isNews = this.#item(key) !== this.#known.get(key);
		const kept = this.#read(key);
		if (!kept) return;
		const place = { ...placeOf(key), title: kept.title };
		const open = this.#texts.get(key);
		if (open && isNews && open.kept !== false) open.take(kept);
		const text = open ?? this.#open(key, place, kept);
		if (!text.isBlank) this.#wait(key, place, text);
	}

	/** Makes the text of a place, with what is kept of it. */
	#open(key: string, place: Place, kept: KeptText | undefined): UnsavedText {
		const keeper: TextKeeper = {
			user: place.user,
			keep: (typed) => this.#keep(key, place, typed),
			news: () => this.#news(key)
		};
		const text = new UnsavedText(keeper, kept);
		this.#texts.set(key, text);
		return text;
	}

	#wait(key: string, place: Place, text: UnsavedText): void {
		if (!this.#waiting.has(key)) this.#waiting.set(key, { ...place, text });
	}

	#forget(key: string): void {
		this.#waiting.delete(key);
		this.#known.delete(key);
	}

	/** Keeps a text, or nothing of an empty one. Gives whether the browser took it; `undefined` for an empty one. */
	#keep(key: string, place: Place, typed: TextAsTyped): boolean | undefined {
		if (typed.text.trim() === '') {
			this.#forget(key);
			this.#remove(key);
			return undefined;
		}
		const text = this.#texts.get(key);
		if (text) this.#wait(key, place, text);
		const kept: KeptText = { ...typed, title: place.title };
		const value = JSON.stringify(kept);
		const took = this.#try((storage) => {
			storage.setItem(key, value);
			return true;
		});
		if (took) this.#known.set(key, value);
		return took ?? false;
	}

	/** What another tab wrote since this page last read or wrote there, which counts as read then. */
	#news(key: string): KeptText | undefined {
		const value = this.#item(key);
		return value === null || value === this.#known.get(key) ? undefined : this.#read(key);
	}

	/** What the browser keeps under a key, unless there is nothing to trust, which is then removed. */
	#read(key: string): KeptText | undefined {
		const value = this.#item(key);
		if (value === null) return undefined;
		const kept = parsed(value);
		if (kept) this.#known.set(key, value);
		else this.#remove(key);
		return kept;
	}

	#item(key: string): string | null {
		return this.#try((storage) => storage.getItem(key)) ?? null;
	}

	#remove(key: string): void {
		this.#try((storage) => {
			storage.removeItem(key);
		});
	}

	/** Every key for a user's texts. The storage has those of other applications on this host too. */
	#keysOf(user: string): string[] {
		const start = keyOf({ user, entity: '' });
		const keys = this.#try((storage) =>
			Array.from({ length: storage.length }, (_, at) => storage.key(at) ?? '')
		);
		return (keys ?? []).filter((key) => key.startsWith(start));
	}

	/** Does something with the storage; `undefined` from a browser that refuses. */
	#try<Result>(use: (storage: Storage) => Result): Result | undefined {
		try {
			return use(this.#storage());
		} catch {
			return undefined;
		}
	}
}

function keyOf({ user, entity }: Pick<Place, 'user' | 'entity'>): string {
	return `${PREFIX}${user}.${entity}`;
}

/** Whose text a key is for, and about which entity: neither id has a dot in it. */
function placeOf(key: string): Pick<Place, 'user' | 'entity'> {
	const [user = '', entity = ''] = key.slice(PREFIX.length).split('.');
	return { user, entity };
}

/** Whether a key is one this module makes, so that no two stand for one place. */
function isKey(key: string): boolean {
	const place = placeOf(key);
	return place.entity !== '' && keyOf(place) === key;
}

/** The text a value from the storage holds, or `undefined` when it holds something else. */
function parsed(value: string): KeptText | undefined {
	let kept: unknown;
	try {
		kept = JSON.parse(value);
	} catch {
		return undefined;
	}
	return isKeptText(kept) ? kept : undefined;
}

const UUID = /^[\da-f]{8}(-[\da-f]{4}){3}-[\da-f]{12}$/i;

function isKeptText(value: unknown): value is KeptText {
	if (!isRecord(value)) return false;
	const { title, text, requestId, sent, arrived, typedAt } = value;
	return (
		typeof title === 'string' &&
		typeof text === 'string' &&
		text.trim() !== '' &&
		typeof requestId === 'string' &&
		// The server refuses any other, and would for good.
		UUID.test(requestId) &&
		(sent === undefined || isSent(sent, requestId)) &&
		typeof arrived === 'boolean' &&
		Number.isSafeInteger(typedAt)
	);
}

/** Whether a value is a request to add a text, of the text it is kept with. */
function isSent(value: unknown, requestId: string): value is TextToAdd {
	if (!isRecord(value)) return false;
	const { request_id, text, session_id, start } = value;
	if (request_id !== requestId || typeof text !== 'string') return false;
	if (start === undefined) return typeof session_id === 'string';
	return (
		session_id === undefined &&
		isRecord(start) &&
		(start['follows'] === null || typeof start['follows'] === 'string') &&
		typeof start['date'] === 'string'
	);
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null;
}
