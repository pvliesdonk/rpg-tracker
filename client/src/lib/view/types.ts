// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The shapes the screens take as input. What they carry that is worked out,
// such as a session's number or who wrote an entry, the server works out;
// the client works out nothing from them, so a second interface built beside
// this one can rely on the same answers (the look's design page, section 10).

/** A session as a screen names it: its number, its date and its title if it has one. */
export interface SessionView {
	readonly number: number;
	/**
	 * The date as YYYY-MM-DD: a calendar date, the starting phone's, with no time
	 * and no time zone. A screen shows it in the phone's own format, never through
	 * `new Date(date)`, which reads it as midnight UTC.
	 */
	readonly date: string;
	readonly title?: string;
}

/** One entity as a list's row shows it. */
export interface EntityRow {
	readonly id: string;
	readonly title: string;
	/** What the group wrote as its summary; empty when they wrote none. */
	readonly summary: string;
	/** The number of the latest session with an entry; absent when the entity has none. */
	readonly latestSession?: number;
}

/** A list as the main screen shows it: its name, its checkbox and its rows. */
export interface ListView {
	readonly id: string;
	readonly name: string;
	readonly hasCheckbox: boolean;
	/** In the list's order, as the server gives it; a screen does not sort them. */
	readonly rows: readonly EntityRow[];
}

/**
 * A piece of an entry's text: plain text, or a mention of an entity by identity,
 * shown with its current title. A text part may hold line breaks; a blank line
 * (`\n\n`) separates paragraphs.
 */
export type EntryPart =
	{ readonly text: string } | { readonly mention: { readonly id: string; readonly title: string } };

/** One entry as the panel shows it: its session, the members who wrote it, and its text. */
export interface EntryView {
	readonly session: number;
	readonly writtenBy: readonly string[];
	readonly parts: readonly EntryPart[];
}

/** One entity as its panel shows it, with its journal's entries in session order. */
export interface EntityPanel {
	readonly id: string;
	readonly listId: string;
	readonly title: string;
	/** What the group wrote as its summary; empty when they wrote none. */
	readonly summary: string;
	readonly entries: readonly EntryView[];
}

/** A campaign as the screens show it: its sessions, its lists and its entities. */
export interface CampaignView {
	readonly name: string;
	readonly sessions: readonly SessionView[];
	/**
	 * The number of the session a new entry goes into, as the server works it out
	 * (capture flow, section 3): the latest session's, less than 20 hours after it
	 * started; absent when a new entry would start a session.
	 */
	readonly entrySession?: number;
	/**
	 * The number of the latest session when a new entry asks whether it still
	 * goes into it: from 20 hours after that session started, as the server works
	 * it out (capture flow, section 3). Absent otherwise, and always when
	 * entrySession is present.
	 */
	readonly askSession?: number;
	/**
	 * The number a session started now takes, as the server works it out: the
	 * one after the latest, or 1 for a campaign with none.
	 */
	readonly nextSession: number;
	readonly lists: readonly ListView[];
	readonly entities: readonly EntityPanel[];
}
