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
	 * with "today" beside the phone's today, whether new entries go into it, and,
	 * if the caller can start one, one action, "Start session N+1". Start asks
	 * once, in the same sheet, since a session started by mistake cannot be
	 * removed; confirming calls onstart and closes the sheet, and saves nothing
	 * yet. It calls onclose when it closes: by Close, the confirmed Start, Esc or
	 * a tap on the scrim.
	 */
	let {
		session,
		next,
		today,
		takesEntries,
		onstart,
		onclose
	}: {
		/** The campaign's latest session. */
		session: SessionView;
		/** The number a session started now takes, as the server says. */
		next: number;
		/** The phone's date, as YYYY-MM-DD. */
		today: string;
		/** Whether a new entry goes into this session, as the server says. */
		takesEntries: boolean;
		/** Called when the start is confirmed, before the sheet closes; without it there is no Start. */
		onstart?: () => void;
		/** Called once the sheet has closed, whichever way. */
		onclose: () => void;
	} = $props();

	const date = $derived(shownDate(session.date));
	// Whether Start has been chosen and waits to be confirmed; and whether that
	// was cancelled, so Start takes focus again in place of the button that went.
	let confirming = $state(false);
	let cancelled = $state(false);

	function focus(element: HTMLElement): void {
		element.focus();
	}
</script>

<Sheet
	heading={confirming
		? m.session_start_question({ number: next })
		: m.session_name({ number: session.number })}
	{onclose}
>
	{#snippet children(close: () => void)}
		{#if confirming}
			<p class="type-body-large">{m.session_start_warning({ number: next })}</p>
			<div class="actions">
				<Button
					variant="text"
					{@attach focus}
					onclick={() => {
						confirming = false;
						cancelled = true;
					}}
				>
					{m.session_start_cancel()}
				</Button>
				<Button
					variant="filled"
					onclick={() => {
						onstart?.();
						close();
					}}
				>
					{m.session_start({ number: next })}
				</Button>
			</div>
		{:else}
			{#if session.title}
				<p class="title type-body-large">{session.title}</p>
			{/if}
			<p class="type-body-large">
				{session.date === today ? m.session_date_today({ date }) : date}
			</p>
			{#if takesEntries}
				<p class="type-body-medium">{m.session_takes_entries()}</p>
			{/if}
			<div class="actions">
				<Button variant="text" onclick={close}>{m.session_close()}</Button>
				{#if onstart}
					<Button
						variant="tonal"
						{@attach cancelled ? focus : undefined}
						onclick={() => {
							confirming = true;
						}}
					>
						{m.session_start({ number: next })}
					</Button>
				{/if}
			</div>
		{/if}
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
		flex-wrap: wrap;
		justify-content: flex-end;
		gap: 0.5rem;
	}
</style>
