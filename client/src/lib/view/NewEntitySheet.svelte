<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { Button, Select, TextField, TextFieldMultiline } from 'm3-svelte';
	import type { List } from '#lib/api/client.ts';
	import { UnsavedEntity } from '#lib/new-entity.svelte.ts';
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
		/** The number of the session a first entry goes into, if the campaign has one. */
		session?: number | undefined;
		/** The latest session and the next one's number, when a first entry asks which it goes into. */
		asks?: { latest: SessionView; next: number } | undefined;
		/** Called with the session new entries go into once the question is answered; without it there is no first entry. */
		onanswer?: (session: number) => void;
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

	let entry = $state('');
	// Whether the question was answered here, so the first entry takes focus
	// in place of the button that went.
	let answered = $state(false);

	// A list that a read found gone is no choice: the field is then empty, and
	// the user chooses another.
	const complete = $derived(
		unsaved.title.trim() !== '' && lists.some((each) => each.id === unsaved.list)
	);

	// After these two, what is sent next is another request: another entity, or
	// one for another list.
	const retries = $derived(
		unsaved.problem !== undefined &&
			!['saved-before', 'no-such-list'].includes(unsaved.problem.reason)
	);

	function focus(element: HTMLElement): void {
		element.focus();
	}
</script>

<Sheet bind:this={sheet} heading={m.sheet_heading()} held={unsaved.saving} {onclose}>
	{#snippet children(close: () => void)}
		<!-- What is being saved cannot be changed meanwhile: the change would be lost. -->
		<TextField
			label={m.sheet_title()}
			bind:value={unsaved.title}
			readonly={unsaved.saving}
			autofocus
		/>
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
				bind:value={entry}
				{@attach answered ? focus : undefined}
			/>
			{#if asks}
				<SessionQuestion
					latest={asks.latest}
					next={asks.next}
					onanswer={(number: number) => {
						answered = true;
						onanswer(number);
					}}
				/>
			{:else if session !== undefined}
				<p class="session type-body-medium">{m.sheet_session({ number: session })}</p>
			{/if}
		{/if}
		{#if notSaved}
			<!-- A new alert for each failure, so that each is announced. -->
			<p class="not-saved type-body-medium" role="alert">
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
				disabled={!complete || (asks !== undefined && entry.trim() !== '')}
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

	.actions {
		display: flex;
		align-items: center;
		justify-content: flex-end;
		gap: 0.5rem;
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
