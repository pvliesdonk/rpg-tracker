<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { ListView } from './types.ts';

	/**
	 * A list's rows, as the main screen shows them: each entity's title, its
	 * summary on one line and its latest session. The rows come in the order the
	 * list gives them; nothing here sorts them.
	 */
	let {
		list
	}: {
		/** The list to show, with its name and its rows. */
		list: ListView;
	} = $props();
</script>

{#if list.rows.length === 0}
	<p class="empty type-body-medium">{m.list_empty({ list: list.name })}</p>
{:else}
	<ul aria-label={list.name}>
		{#each list.rows as row (row.id)}
			<li>
				<span class="title">{row.title}</span>
				{#if row.latestSession !== undefined}
					<span class="session type-label-medium">
						{m.row_latest_session({ number: row.latestSession })}
					</span>
				{/if}
				{#if row.summary}
					<span class="summary type-body-medium">{row.summary}</span>
				{/if}
			</li>
		{/each}
	</ul>
{/if}

<style>
	ul {
		margin: 0;
		padding: 0;
		list-style: none;
	}

	/* The title and the session on the first line, the summary under them. */
	li {
		display: grid;
		grid-template-columns: 1fr auto;
		column-gap: 1rem;
		align-items: baseline;
		padding: 0.75rem 1rem;
	}

	/* A long title wraps, and a word too long for the row breaks. */
	.title {
		min-width: 0;
		overflow-wrap: anywhere;
		color: var(--m3c-on-surface);
	}

	.session {
		color: var(--m3c-on-surface-variant);
		white-space: nowrap;
	}

	/* The summary keeps to one line. */
	.summary {
		grid-column: 1 / -1;
		overflow: hidden;
		white-space: nowrap;
		text-overflow: ellipsis;
		color: var(--m3c-on-surface-variant);
	}

	.empty {
		margin: 0;
		padding: 1.5rem 1rem;
		color: var(--m3c-on-surface-variant);
	}
</style>
