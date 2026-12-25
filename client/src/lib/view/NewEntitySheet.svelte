<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	// m3-svelte's state layer, the m3-layer class its own list items take.
	import 'm3-svelte/etc/layer';
	import { Button, Select, TextField, TextFieldMultiline } from 'm3-svelte';
	import { tick } from 'svelte';
	import type { Entity, List } from '#lib/api/client.ts';
	import { UnsavedEntity, type EntityProblem } from '#lib/new-entity.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import SessionQuestion from './SessionQuestion.svelte';
	import Sheet from './Sheet.svelte';
	import type { SessionView } from './types.ts';

	/**
	 * The sheet that ＋ opens to add an entity (capture flow, section 2): the
	 * entity's title and its list. It opens with the title focused, and calls
	 * onclose when it closes: by Cancel, Esc, a tap on the scrim, or its caller
	 * once the entity is saved. While it is being saved the sheet says so and
	 * stays open; when that fails it says why, and Add becomes
	 * Retry where trying again is the same request.
	 *
	 * Under the title it shows the entities whose title matches it, if its caller
	 * looks for them, each a link to that entity, with its list and its latest
	 * session, if anyone wrote about it. Following one is the caller's to close the
	 * sheet on. A match never stops Add: two entities may share a title.
	 *
	 * For a caller that takes a first entry it has a field for it too, with the
	 * session that entry goes into, or, a while after the latest session started,
	 * the question whether it is still that session: then Add waits for the
	 * answer while there is a first entry, and the answer gives it focus.
	 */
	let {
		lists,
		list,
		unsaved = new UnsavedEntity(list),
		notSaved,
		matches,
		session,
		asks,
		onanswer,
		onsave,
		oncancel,
		onclose
	}: {
		/** The lists to choose from, in the campaign's order: those the main screen is given. */
		lists: readonly List[];
		/** The id of the list a new entity starts on: the list in view. */
		list: string;
		/** What is typed, which the caller keeps when the sheet closes; without it, that goes with the sheet. */
		unsaved?: UnsavedEntity;
		/** Why the last save failed, in the user's words, if it did. */
		notSaved?: string | undefined;
		/** The entities whose title matches the one typed, the best first, and the address of an entity's panel, given its id. */
		matches?: { entities: readonly Entity[]; href: (entity: string) => string };
		/** The number of the session a first entry goes into, if that is known. */
		session?: number | undefined;
		/** The latest session and the next one's number, when a first entry asks which it goes into. */
		asks?: { latest: SessionView; next: number } | undefined;
		/** Called with the session new entries go into once the question is answered; without it there is no first entry. */
		onanswer?: ((session: number) => void) | undefined;
		/** Called to save what is typed, after which the caller closes the sheet; without it Add closes it. */
		onsave?: () => void;
		/** Called when Cancel is chosen, before the sheet closes: what is typed is to be thrown away. */
		oncancel?: () => void;
		/** Called once the sheet has closed, whichever way. */
		onclose: () => void;
	} = $props();

	let sheet: { close: () => void } | undefined;

	/** Closes the sheet, as once the entity is saved. */
	export function close(): void {
		sheet?.close();
	}

	// Whether the question was answered here, so the first entry takes focus
	// in place of the button that went.
	let answered = $state(false);

	// A list that a read found gone is no choice: the field is then empty, and
	// the user chooses another.
	const complete = $derived(
		unsaved.title.trim() !== '' && lists.some((each) => each.id === unsaved.list)
	);

	// After these, what is sent next is another request: another entity, or one for
	// another list or another session.
	const ANOTHER_REQUEST: readonly EntityProblem['reason'][] = [
		'saved-before',
		'no-such-list',
		'no-such-session',
		'session-moved-on',
		'which-session'
	];
	const retries = $derived(
		unsaved.problem !== undefined && !ANOTHER_REQUEST.includes(unsaved.problem.reason)
	);

	// Each match with its list, whose name helps to tell it from another of the same title.
	// Without one, as when the list is archived, there is no panel to open either.
	const matching = $derived(
		(matches?.entities ?? []).flatMap((entity) => {
			const its = lists.find((each) => each.id === entity.list_id);
			return its ? [{ entity, listName: its.name }] : [];
		})
	);

	const matchesId = $props.id();
	let titled: HTMLElement | undefined = $state();

	// A new answer can take away the match that has keyboard focus, or move it,
	// which loses its focus too.
	$effect.pre(() => {
		const addresses = matching.map(({ entity }) => matches?.href(entity.id));
		const focused = document.activeElement;
		if (!(focused instanceof HTMLAnchorElement) || !titled?.contains(focused)) return;
		const stays = addresses.includes(focused.getAttribute('href') ?? '');
		void tick().then(() => {
			if (document.activeElement !== document.body) return;
			(stays ? focused : titled?.querySelector('input'))?.focus();
		});
	});

	/** Whether Add waits for the answer to the question. */
	const waits = $derived(asks !== undefined && unsaved.hasEntry);

	// Above a phone's keyboard the sheet scrolls, and what comes into it can stand
	// under Cancel and Add, or push the field someone types in there: the question
	// once Add waits for it, why the save failed, and the matches.
	let question: HTMLElement | undefined = $state();
	let reason: HTMLElement | undefined = $state();
	$effect(() => {
		const comesIn = waits ? question : reason;
		// Read first, so that this runs again when they change, whatever else comes in.
		if (matching.length === 0 && !comesIn) return;
		comesIn?.scrollIntoView({ block: 'nearest' });
		const focused = document.activeElement;
		if (focused?.matches('input, textarea') && titled?.closest('dialog')?.contains(focused))
			focused.scrollIntoView({ block: 'nearest' });
	});

	function focus(element: HTMLElement): void {
		element.focus();
	}
</script>

<Sheet bind:this={sheet} heading={m.sheet_heading()} held={unsaved.saving} {onclose}>
	{#snippet children(close: () => void)}
		<!-- What is being saved cannot be changed meanwhile: the change would be lost. -->
		<div class={{ titled: true, 'with-entry': onanswer !== undefined }} bind:this={titled}>
			<TextField
				label={m.sheet_title()}
				bind:value={unsaved.title}
				readonly={unsaved.saving}
				autofocus
			/>
			{#if matches}
				<!-- Kept while it is empty, so that it is announced when the first matches
				     come, and not again at each letter. -->
				<p id={matchesId} class="type-label-medium" aria-live="polite">
					{#if matching.length > 0}{m.sheet_matches()}{/if}
				</p>
				{#if matching.length > 0}
					<ul aria-labelledby={matchesId}>
						{#each matching as { entity, listName } (entity.id)}
							<li>
								<!-- eslint-disable svelte/no-navigation-without-resolve -- href is the caller's, which passes an address from resolve() -->
								<a class="m3-layer" href={matches.href(entity.id)}>
									<!-- eslint-enable svelte/no-navigation-without-resolve -->
									<span class="title">{entity.title}</span>
									<span class="about type-body-medium">
										{listName}
										{#if entity.latest_session_number !== null}
											<span class="latest">
												· {m.row_latest_session({ number: entity.latest_session_number })}
											</span>
										{/if}
									</span>
								</a>
							</li>
						{/each}
					</ul>
				{/if}
			{/if}
		</div>
		<Select
			label={m.sheet_list()}
			bind:value={unsaved.list}
			disabled={unsaved.saving}
			options={lists.map((option) => ({ text: option.name, value: option.id }))}
			width="100%"
		/>
		{#if onanswer}
			<TextFieldMultiline
				label={m.sheet_first_entry()}
				bind:value={unsaved.entry}
				readonly={unsaved.saving}
				{@attach answered ? focus : undefined}
			/>
			{#if asks}
				<div bind:this={question}>
					<SessionQuestion
						latest={asks.latest}
						next={asks.next}
						onanswer={(number: number) => {
							answered = true;
							onanswer(number);
						}}
					/>
				</div>
			{:else if session !== undefined}
				<p class="session type-body-medium">{m.sheet_session({ number: session })}</p>
			{/if}
		{/if}
		{#if notSaved}
			<!-- A new alert for each failure, so that each is announced. -->
			<p class="not-saved type-body-medium" role="alert" bind:this={reason}>
				<strong>{m.sheet_not_saved()}</strong>
				{notSaved}
			</p>
		{/if}
		<div class="actions">
			<!-- Kept while it is empty, so that what it says is announced. -->
			<p class="saving type-body-medium" role="status">
				{#if unsaved.saving}{m.sheet_saving()}{/if}
			</p>
			<!-- What is on its way to the server cannot be called back. -->
			<Button
				variant="text"
				disabled={unsaved.saving}
				onclick={() => {
					oncancel?.();
					close();
				}}
			>
				{m.sheet_cancel()}
			</Button>
			<!-- Not disabled while it saves, which would take its focus; saving again
			     does nothing then. -->
			<Button
				variant="filled"
				disabled={!complete || waits}
				aria-disabled={unsaved.saving}
				onclick={onsave ?? close}
			>
				{retries ? m.sheet_retry() : m.sheet_add()}
			</Button>
		</div>
	{/snippet}
</Sheet>

<style>
	.session {
		margin: 0;
		color: var(--m3c-on-surface-variant);
	}

	/* --rest is what the sheet's other parts take of its height: the heading, the
	   title, the list, the buttons and the space between them, and with a first
	   entry that field in its least height and the session's line. */
	.titled {
		--rest: 20rem;

		display: flex;
		flex-direction: column;
	}

	.titled.with-entry {
		--rest: 28.25rem;
	}

	/* The entities that match, as the canvas draws them under the title. */
	.titled p {
		margin: 0;
		padding-inline: 0.25rem;
		color: var(--m3c-on-surface-variant);
	}

	.titled p:has(+ ul) {
		margin-block: calc(0.75rem - min(0.5rem, var(--sheet-tight))) 0.25rem;
	}

	/* What the rest of the sheet leaves of the height it may have, but one row and a
	   half at least and three and a half at most: half a row says that there are
	   more, which scroll in here. Where the sheet is tight the rest takes 3.5rem
	   less, and a row and a bit is the least. */
	ul {
		display: flex;
		flex-direction: column;
		gap: 0.25rem;
		max-height: clamp(
			5.5rem - min(1.25rem, var(--sheet-tight)),
			var(--sheet-room) - var(--rest) + min(3.5rem, var(--sheet-tight)),
			13rem
		);
		margin: 0;
		padding: 0;
		overflow-y: auto;
		list-style: none;
	}

	a {
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		justify-content: center;
		min-height: 3.5rem;
		padding: 0.375rem 1rem;
		border-radius: var(--m3-shape-medium);
		background-color: var(--m3c-surface-container-high);
		color: var(--m3c-on-surface);
		text-decoration: none;
		overflow-wrap: anywhere;
	}

	/* Inside the row, whose list would clip a ring around it. */
	a:focus-visible {
		outline: 3px solid var(--m3c-secondary);
		outline-offset: -3px;
	}

	.about {
		color: var(--m3c-on-surface-variant);
	}

	/* On the list's line, or whole on the next one after a long name. */
	.latest {
		white-space: nowrap;
	}

	/* Add stays in reach at the foot of the sheet when what is above scrolls, and
	   where the sheet is higher than what it holds. */
	.actions {
		/* No more than the gap above it, so that its ground covers nothing at rest. */
		--head: calc(0.75rem - min(0.25rem, var(--sheet-tight)));
		--foot: max(0.75rem, env(safe-area-inset-bottom) - var(--visible-bottom, 0px));

		position: sticky;
		bottom: 0;
		display: flex;
		flex-grow: 1;
		flex-wrap: wrap;
		align-content: end;
		align-items: center;
		justify-content: flex-end;
		gap: 0.5rem;
		margin-block: calc(-1 * var(--head)) calc(-1 * var(--foot) - min(0.75rem, var(--sheet-tight)));
		padding-block: var(--head) var(--foot);
		background-color: var(--m3c-surface-container-low);
	}

	/* A field is as wide as the sheet, and no wider with large text on a narrow
	   phone: m3-svelte gives it 15rem at least. */
	:global(dialog):has(.actions) :global(.m3-container:has(> :is(input, textarea))) {
		min-width: 0;
	}

	/* A field scrolled into view stops above it. */
	:global(dialog):has(.actions) {
		scroll-padding-bottom: 5rem;
	}

	/* As the canvas draws it: "New entity, not saved". */
	.not-saved {
		margin: 0;
		padding: 0.75rem 1rem;
		border-radius: var(--m3-shape-medium);
		background-color: var(--m3c-surface-container-highest);
		/* A long title of an entity saved before breaks. */
		overflow-wrap: anywhere;
	}

	.saving {
		flex: 1;
		margin: 0;
		color: var(--m3c-on-surface-variant);
	}
</style>
