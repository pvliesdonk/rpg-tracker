<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { Button } from 'm3-svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { shownDate } from './dates.ts';
	import type { SessionView } from './types.ts';

	/**
	 * The question a new entry asks a while after the latest session started
	 * (capture flow, section 3): whether it is still that session. It names the
	 * session's date, never the hours since it, and offers two buttons, "Add to
	 * session N" and "Start session N+1"; the caller hears which.
	 */
	let {
		latest,
		next,
		onanswer
	}: {
		/** The campaign's latest session, which the question asks about. */
		latest: SessionView;
		/** The number a session started now takes, as the server says. */
		next: number;
		/** Called with the number of the session new entries go into: the latest's, or the next. */
		onanswer: (session: number) => void;
	} = $props();
</script>

<div class="question">
	<p class="type-body-medium">
		{m.session_question({ number: latest.number, date: shownDate(latest.date) })}
	</p>
	<div class="answers">
		<Button
			variant="outlined"
			onclick={() => {
				onanswer(latest.number);
			}}
		>
			{m.session_add({ number: latest.number })}
		</Button>
		<Button
			variant="tonal"
			onclick={() => {
				onanswer(next);
			}}
		>
			{m.session_start({ number: next })}
		</Button>
	</div>
</div>

<style>
	.question {
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
	}

	p {
		margin: 0;
		color: var(--m3c-on-surface);
	}

	.answers {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
</style>
