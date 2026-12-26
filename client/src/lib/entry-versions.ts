// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// What the sheet with both versions (`view/BothTexts.svelte`) says once a correction of an
// entry met someone else's. The heading, the line under it and the two buttons are the
// canvas's ("Two versions of an entry") as long as both versions have a text. A version
// without one is a removed entry, which has words of its own.

import type { EntryCorrectionChoice } from '#lib/entry-correction.svelte.ts';
import { m } from '#lib/paraglide/messages.js';

/** The words for two versions of an entry, one of which can be that it is removed. */
export function versionsOfEntry({ theirs, mine }: EntryCorrectionChoice) {
	const common = {
		savedLabel: m.versions_now(),
		leave: m.versions_leave(),
		// The user can empty the field here too, which makes theirs a removal.
		canBeEmpty: true
	};
	if (theirs.text === '')
		return {
			...common,
			heading: m.versions_entry_removed_heading(),
			about: m.versions_entry_removed_about(),
			saved: { text: m.versions_entry_removed() },
			add: m.versions_save()
		};
	const removes = mine.text === '';
	return {
		...common,
		heading: m.versions_entry_heading(),
		about: removes ? m.versions_entry_removing_about() : m.versions_entry_about(),
		saved: { text: theirs.text ?? '' },
		// The button is the question whether to remove it, so nothing asks that after it.
		add: removes ? m.versions_entry_remove() : m.versions_save()
	};
}
