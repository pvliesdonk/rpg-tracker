<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { Button } from 'm3-svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { shownDate } from './dates.ts';
	import Sheet from './Sheet.svelte';
	import type { SessionView } from './types.ts';

	/**
	 * The sheet that the top bar's session button opens (capture flow, section
	 * 3): the latest session's number, its title if it has one, and its date,
	 * with "today" beside the phone's today, and whether new entries go into it.
	 * It calls onclose when it closes: by Close, Esc or a tap on the scrim.
	 */
	let {
		session,
		today,
		takesEntries,
		onclose
	}: {
		/** The campaign's latest session. */
		session: SessionView;
		/** The phone's date, as YYYY-MM-DD. */
		today: string;
		/** Whether a new entry goes into this session, as the server says. */
		takesEntries: boolean;
		/** Called once the sheet has closed, whichever way. */
		onclose: () => void;
	} = $props();

	const date = $derived(shownDate(session.date));
</script>

<Sheet heading={m.session_name({ number: session.number })} {onclose}>
	{#snippet children(close)}
		{#if session.title !== undefined}
			<p class="title type-body-large">{session.title}</p>
		{/if}
		<p class="type-body-large">
			{session.date === today ? m.session_date_today({ date }) : date}
		</p>
		{#if takesEntries}
			<p class="quiet type-body-medium">{m.session_takes_entries()}</p>
		{/if}
		<div class="actions">
			<Button variant="text" onclick={close}>{m.session_close()}</Button>
		</div>
	{/snippet}
</Sheet>

<style>
	p {
		margin: 0;
		color: var(--m3c-on-surface-variant);
	}

	.title {
		color: var(--m3c-on-surface);
	}

	.actions {
		display: flex;
		justify-content: flex-end;
		gap: 0.5rem;
	}
</style>
