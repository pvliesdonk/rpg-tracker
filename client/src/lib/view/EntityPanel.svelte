<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import iconBack from '@ktibow/iconset-material-symbols/arrow-back';
	import iconEdit from '@ktibow/iconset-material-symbols/edit-outline';
	import iconMore from '@ktibow/iconset-material-symbols/more-vert';
	import { Button, Icon } from 'm3-svelte';
	import { onMount } from 'svelte';
	import type { Entity } from '#lib/api/client.ts';
	import { m } from '#lib/paraglide/messages.js';
	import EntryBar from './EntryBar.svelte';
	import { paragraphs } from './entry.ts';
	import type { EntryView, SessionView } from './types.ts';

	/**
	 * One entity full screen (capture flow, section 2), or in a pane beside the
	 * list from 840 px (the look's design page, section 9): a bar with Back, Edit
	 * and More, Back only full screen; the name of the entity's list, its title
	 * and its summary; then its journal's entries in session order, each with its
	 * session, who wrote it, its text and Correct. A mention in the text shows in the accent. At its
	 * foot, a bar adds to tonight's entry, when the campaign has a session for it
	 * or asks which session it is.
	 *
	 * What its caller cannot do yet it does not offer: without the entries there
	 * is no journal, and without a control's callback no such control.
	 */
	let {
		entity,
		entries,
		listName,
		session,
		asks,
		onanswer,
		onedit,
		onmore,
		oncorrect,
		beside,
		onback
	}: {
		/** The entity, for its title and its summary. */
		entity: Entity;
		/** Its journal's entries, in session order; without them the panel says nothing of a journal. */
		entries?: readonly EntryView[];
		/** The name of the list the entity is in. */
		listName: string;
		/** The number of the session a new entry goes into, if the campaign has one. */
		session?: number | undefined;
		/** The latest session and the next one's number, when a new entry asks which it goes into. */
		asks?: { latest: SessionView; next: number } | undefined;
		/** Called with the session new entries go into once the question is answered; without it there is no bar. */
		onanswer?: (session: number) => void;
		/** Called when Edit is chosen. */
		onedit?: () => void;
		/** Called when More is chosen. */
		onmore?: () => void;
		/** Called when an entry's Correct is chosen. */
		oncorrect?: () => void;
		/** Whether the panel stands beside the list, which is then in view, so the panel has no Back. */
		beside: boolean;
		/** Called when Back is chosen. */
		onback: () => void;
	} = $props();

	const titleId = $props.id();

	const adds = $derived(onanswer !== undefined && (session !== undefined || asks !== undefined));

	let panel: HTMLElement | undefined;

	/** Gives keyboard focus to the panel itself, as when it opens, without scrolling it. */
	export function takeFocus(): void {
		panel?.focus({ preventScroll: true });
	}
	onMount(takeFocus);
</script>

<!-- The panel takes focus when it opens, so a screen reader starts at its
     title and Tab at Back; it is no control, so it takes no ring. -->
<article
	class={{ panel: true, 'with-bar': adds, beside }}
	aria-labelledby={titleId}
	tabindex="-1"
	bind:this={panel}
>
	{#if !beside || onedit !== undefined || onmore !== undefined}
		<header>
			{#if !beside}
				<Button
					variant="text"
					iconType="full"
					aria-label={m.panel_back({ list: listName })}
					onclick={onback}
				>
					<Icon icon={iconBack} />
				</Button>
			{/if}
			<span class="spacer"></span>
			{#if onedit}
				<Button variant="text" iconType="full" aria-label={m.panel_edit()} onclick={onedit}>
					<Icon icon={iconEdit} />
				</Button>
			{/if}
			{#if onmore}
				<Button variant="text" iconType="full" aria-label={m.panel_more()} onclick={onmore}>
					<Icon icon={iconMore} />
				</Button>
			{/if}
		</header>
	{/if}

	<div class="about">
		<p class="list type-label-large">{listName}</p>
		<h1 id={titleId} class="type-headline-medium">{entity.title}</h1>
		{#if entity.summary}
			<p class="summary type-body-large">{entity.summary}</p>
		{/if}
	</div>

	{#if entries}
		<section class="journal" aria-label={m.panel_journal()}>
			<h2 class="type-title-small">{m.panel_journal()}</h2>
			{#each entries as entry (entry.session)}
				<div class="entry">
					<h3 class="type-title-small">
						{m.entry_session({ number: entry.session })}
						<span class="writers">· {entry.writtenBy.join(', ')}</span>
					</h3>
					{#each paragraphs(entry.parts) as paragraph, index (index)}
						<p class="type-body-large">
							{#each paragraph as part, at (at)}
								{#if 'mention' in part}
									<span class="mention">{part.mention.title}</span>
								{:else}
									{part.text}
								{/if}
							{/each}
						</p>
					{/each}
					{#if oncorrect}
						<div class="correct">
							<Button
								variant="text"
								aria-label={m.entry_correct_session({ number: entry.session })}
								onclick={oncorrect}
							>
								{m.entry_correct()}
							</Button>
						</div>
					{/if}
				</div>
			{:else}
				<p class="empty type-body-large">{m.panel_no_entries()}</p>
			{/each}
		</section>
	{/if}
	{#if adds && onanswer}
		<EntryBar {session} {asks} {onanswer} />
	{/if}
</article>

<style>
	/* Over the page, scrolling on its own, below the status bar (#296), where the
	   top bar's padding shows, so what scrolls never passes under it; the body's
	   padding keeps it clear of a notch. Clear of the home bar. */
	.panel {
		position: absolute;
		inset: env(safe-area-inset-top) 0 0;
		overflow-y: auto;
		overscroll-behavior: contain;
		padding-block-end: calc(1rem + env(safe-area-inset-bottom));
		background-color: var(--m3c-surface);
		color: var(--m3c-on-surface);
	}

	/* No ring: the panel takes focus as it opens, for a screen reader, and is no
	   control. Beside the list, m3-svelte's focus animation would ring the pane. */
	.panel:focus {
		outline: none;
		animation: none;
	}

	/* Beside the list, from 840 px: a pane in the rest of the window, rounded,
	   in the colour the canvas gives it, its text further in from its edges,
	   and its bar on the pane's colour. */
	.beside {
		--panel-inset: 2rem;
		--bar-background: var(--m3c-surface-container-low);
		position: static;
		min-height: 0;
		margin: 0 1.5rem 1.5rem 0;
		border-radius: 1.5rem;
		background-color: var(--m3c-surface-container-low);
	}

	/* With the bar, the panel is a column the bar ends: at the window's foot
	   when the journal is short, and held there when it is long. The bar keeps
	   clear of the home bar itself. */
	.with-bar {
		display: flex;
		flex-direction: column;
		padding-block-end: 0;
	}

	/* Back at the leading edge, Edit and More at the trailing edge. */
	header {
		display: flex;
		align-items: center;
		min-height: 4rem;
		padding-inline: 0.25rem;
	}

	.spacer {
		flex: 1;
	}

	.about {
		padding-inline: var(--panel-inset, 1rem);
	}

	/* Beside the list with no action to offer there is no bar above it. */
	.about:first-child {
		padding-block-start: 1rem;
	}

	.list,
	h1,
	.summary,
	h2,
	h3 {
		margin: 0;
	}

	.list,
	.summary,
	.writers,
	.empty {
		color: var(--m3c-on-surface-variant);
	}

	/* A long title wraps, and a word too long for the window breaks. */
	h1 {
		margin-block: 0.25rem 0.5rem;
		overflow-wrap: anywhere;
	}

	/* A divider inset from both edges, as on the canvas. */
	.journal {
		margin-block-start: 1.25rem;
	}

	.journal::before {
		content: '';
		display: block;
		height: 1px;
		margin: 0 var(--panel-inset, 1rem) 0.25rem;
		background-color: var(--m3c-outline-variant);
	}

	h2 {
		padding: 0.5rem var(--panel-inset, 1rem) 0;
		color: var(--m3c-on-surface-variant);
	}

	.entry {
		display: flex;
		flex-direction: column;
		gap: 0.25rem;
		padding: 0.75rem var(--panel-inset, 1rem) 0;
	}

	.writers {
		font-weight: normal;
	}

	/* A line break the writer typed stays; a word too long for the window breaks. */
	.entry p {
		margin: 0;
		white-space: pre-line;
		overflow-wrap: anywhere;
	}

	/* A mention shows in the accent: the tint behind, its text on it (design page, section 6). */
	.mention {
		padding-inline: 0.25rem;
		border-radius: var(--m3-shape-extra-small);
		background-color: var(--m3c-primary-container);
		color: var(--m3c-on-primary-container);
		font-weight: 500;
		box-decoration-break: clone;
	}

	.correct {
		display: flex;
		justify-content: flex-end;
	}

	.empty {
		margin: 0;
		padding: 0.75rem var(--panel-inset, 1rem);
	}
</style>
