<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { Button, Select, TextField, TextFieldMultiline } from 'm3-svelte';
	import { m } from '#lib/paraglide/messages.js';
	import Sheet from './Sheet.svelte';
	import type { ListView } from './types.ts';

	/**
	 * The sheet that ＋ opens to add an entity (capture flow, section 2): the
	 * entity's title, its list, an optional first entry and the session that
	 * entry goes into. It opens with the title focused, and calls onclose when it
	 * closes: by Add, Cancel, Esc or a tap on the scrim. Adding saves nothing yet.
	 */
	let {
		lists,
		list,
		session,
		onclose
	}: {
		/** The campaign's lists, to choose from. */
		lists: readonly ListView[];
		/** The id of the list the entity goes into until another is chosen: the list in view. */
		list: string;
		/** The number of the session a first entry goes into, if the campaign has one. */
		session: number | undefined;
		/** Called once the sheet has closed, whichever way. */
		onclose: () => void;
	} = $props();

	let title = $state('');
	// The list in view when ＋ was tapped; the sheet does not follow the screen
	// after, so only the first value of the prop is wanted.
	// svelte-ignore state_referenced_locally
	let chosen = $state(list);
	let entry = $state('');
</script>

<Sheet heading={m.sheet_heading()} {onclose}>
	{#snippet children(close)}
		<TextField label={m.sheet_title()} bind:value={title} autofocus />
		<Select
			label={m.sheet_list()}
			bind:value={chosen}
			options={lists.map((option) => ({ text: option.name, value: option.id }))}
			width="100%"
		/>
		<TextFieldMultiline label={m.sheet_first_entry()} bind:value={entry} />
		{#if session !== undefined}
			<p class="session type-body-medium">{m.sheet_session({ number: session })}</p>
		{/if}
		<div class="actions">
			<Button variant="text" onclick={close}>{m.sheet_cancel()}</Button>
			<Button variant="filled" disabled={title.trim() === ''} onclick={close}>
				{m.sheet_add()}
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
		justify-content: flex-end;
		gap: 0.5rem;
	}
</style>
