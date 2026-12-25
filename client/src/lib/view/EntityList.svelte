<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	// m3-svelte's state layer, the m3-layer class its own list items take.
	import 'm3-svelte/etc/layer';
	import type { Entity, List } from '#lib/api/client.ts';
	import { m } from '#lib/paraglide/messages.js';

	/**
	 * A list's rows, as the main screen shows them: each entity's title, its
	 * summary on one line and its latest session. The rows are in the order the
	 * entities are given; nothing here sorts them. Each row is a link to its
	 * entity's panel, at the address `href` gives it, and plain text without
	 * `href`. The row of the entity in view, if it is in this list, is marked,
	 * and so is the row of an entity just added, in another way while an entity
	 * is in view.
	 */
	let {
		list,
		entities,
		latestSessions,
		href,
		current,
		added
	}: {
		/** The list to show, for its name. */
		list: List;
		/** The entities in this list and no others, in the order to show them. */
		entities: readonly Entity[];
		/** By an entity's id, the number of its latest session; none where there is none to show. */
		latestSessions: Readonly<Record<string, number>>;
		/** The address of an entity's panel, given the entity's id; none while there is no panel to open. */
		href?: ((entity: string) => string) | undefined;
		/** The id of the entity whose panel is in view, if any. */
		current: string | undefined;
		/** The id of the entity to highlight as just added, if any. */
		added?: string | undefined;
	} = $props();
</script>

{#if entities.length === 0}
	<p class="empty type-body-medium">{m.list_empty({ list: list.name })}</p>
{:else}
	<ul aria-label={list.name}>
		{#each entities as entity (entity.id)}
			{const latestSession = $derived(latestSessions[entity.id])}
			<li>
				{#snippet row()}
					<span class="title">{entity.title}</span>
					{#if latestSession !== undefined}
						<span class="session type-label-medium">
							{m.row_latest_session({ number: latestSession })}
						</span>
					{/if}
					{#if entity.summary}
						<span class="summary type-body-medium">{entity.summary}</span>
					{/if}
				{/snippet}
				{#if href}
					<!-- eslint-disable svelte/no-navigation-without-resolve -- href is the caller's, which passes an address from resolve() -->
					<a
						class={{ 'entity m3-layer': true, 'beside-panel': current !== undefined }}
						href={href(entity.id)}
						data-entity={entity.id}
						data-added={entity.id === added ? '' : undefined}
						aria-current={entity.id === current ? 'page' : undefined}
					>
						<!-- eslint-enable svelte/no-navigation-without-resolve -->
						{@render row()}
					</a>
				{:else}
					<div class="entity">{@render row()}</div>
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

	/* Full width on a phone; inset and rounded where the page sets these, beside a panel. */
	li {
		margin-inline: var(--row-inset, 0);
	}

	/* The whole row is the link, if it is one: the title and the session on the
	   first line, the summary under them. m3-svelte's state layer tints it under a pointer
	   and a press. */
	.entity {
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

	/* The row of the entity in view, and the one of an entity just added, in the
	   colour the canvas gives a marked row. */
	a:is([aria-current='page'], [data-added]) {
		background-color: var(--m3c-secondary-container);
	}

	a:is([aria-current='page'], [data-added]) > * {
		color: var(--m3c-on-secondary-container);
	}

	/* Beside a panel both can show at once: a bar tells the one just added from
	   the one whose panel is open. */
	.beside-panel[data-added] {
		box-shadow: inset 0.375rem 0 0 var(--m3c-primary);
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
