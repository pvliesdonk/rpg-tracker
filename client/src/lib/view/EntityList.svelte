<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	// m3-svelte's state layer, the m3-layer class its own list items take.
	import 'm3-svelte/etc/layer';
	import { m } from '#lib/paraglide/messages.js';
	import type { ListView } from './types.ts';

	/**
	 * A list's rows, as the main screen shows them: each entity's title, its
	 * summary on one line and its latest session. The rows come in the order the
	 * list gives them; nothing here sorts them. Each row is a link to its
	 * entity's panel, at the address `href` gives it. The row of the entity in
	 * view, if it is in this list, is marked.
	 */
	let {
		list,
		href,
		current
	}: {
		/** The list to show, with its name and its rows. */
		list: ListView;
		/** The address of an entity's panel, given the entity's id. */
		href: (entity: string) => string;
		/** The id of the entity whose panel is in view, if any. */
		current: string | undefined;
	} = $props();
</script>

{#if list.rows.length === 0}
	<p class="empty type-body-medium">{m.list_empty({ list: list.name })}</p>
{:else}
	<ul aria-label={list.name}>
		{#each list.rows as row (row.id)}
			<li>
				<!-- eslint-disable svelte/no-navigation-without-resolve -- href is the caller's, which passes an address from resolve() -->
				<a
					class="m3-layer"
					href={href(row.id)}
					data-entity={row.id}
					aria-current={row.id === current ? 'page' : undefined}
				>
					<!-- eslint-enable svelte/no-navigation-without-resolve -->
					<span class="title">{row.title}</span>
					{#if row.latestSession !== undefined}
						<span class="session type-label-medium">
							{m.row_latest_session({ number: row.latestSession })}
						</span>
					{/if}
					{#if row.summary}
						<span class="summary type-body-medium">{row.summary}</span>
					{/if}
				</a>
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

	/* Full width on a phone; inset and rounded where the page sets these, beside a panel. */
	li {
		margin-inline: var(--row-inset, 0);
	}

	/* The whole row is the link: the title and the session on the first line,
	   the summary under them. m3-svelte's state layer tints it under a pointer
	   and a press. */
	a {
		display: grid;
		grid-template-columns: 1fr auto;
		column-gap: 1rem;
		align-items: baseline;
		padding: 0.75rem 1rem;
		border-radius: var(--row-corner, 0);
		color: inherit;
		text-decoration: none;
	}

	/* Keyboard focus as a ring inside the row, as on the list around it. */
	a:focus-visible {
		outline: 3px solid var(--m3c-secondary);
		outline-offset: -3px;
	}

	/* The row of the entity in view, in the colour the canvas gives a marked row. */
	a[aria-current='page'] {
		background-color: var(--m3c-secondary-container);
	}

	a[aria-current='page'] > * {
		color: var(--m3c-on-secondary-container);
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
