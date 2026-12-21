<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { Button, Select, TextField, TextFieldMultiline } from 'm3-svelte';
	import { m } from '#lib/paraglide/messages.js';
	import type { ListView } from './types.ts';
	import { followVisualViewport } from './visible.ts';

	/**
	 * The sheet that ＋ opens to add an entity (capture flow, section 2): a modal
	 * dialog at the bottom of the window with the entity's title, its list, an
	 * optional first entry and the session that entry goes into. It opens once it
	 * is in the page, with the title focused, and calls onclose when it closes:
	 * by Add, Cancel, Esc or a tap on the scrim. Adding saves nothing yet.
	 *
	 * The project's own dialog, not m3-svelte's BottomSheet, which cuts off what
	 * does not fit in 480 px and shrinks under a drag that starts on a field. It
	 * keeps to the visual viewport, so a phone's on-screen keyboard does not cover
	 * it (docs/design/reference/on-screen-keyboard.md).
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

	const headingId = $props.id();
	let title = $state('');
	// The list in view when ＋ was tapped; the sheet does not follow the screen
	// after, so only the first value of the prop is wanted.
	// svelte-ignore state_referenced_locally
	let chosen = $state(list);
	let entry = $state('');
	let dialog: HTMLDialogElement | undefined;

	// Opens the dialog as modal, so the page behind it is inert and Esc closes it,
	// and closes it on a tap on the scrim: a press outside the dialog's box and a
	// click, both with the dialog itself as their target. A press that starts in a
	// field and ends on the scrim, as when text is selected, leaves it open, and so
	// does a press on the dialog's own scrollbar, which is inside its box.
	function show(element: HTMLDialogElement): () => void {
		dialog = element;
		element.showModal();
		let pressedOnScrim = false;
		const pressed = (event: PointerEvent) => {
			const box = element.getBoundingClientRect();
			const outside =
				event.clientX < box.left ||
				event.clientX > box.right ||
				event.clientY < box.top ||
				event.clientY > box.bottom;
			pressedOnScrim = event.target === element && outside;
		};
		const tapped = (event: MouseEvent) => {
			if (pressedOnScrim && event.target === element) element.close();
		};
		element.addEventListener('pointerdown', pressed);
		element.addEventListener('click', tapped);
		const stopFollowing = followVisualViewport(element, window);
		return () => {
			element.removeEventListener('pointerdown', pressed);
			element.removeEventListener('click', tapped);
			stopFollowing();
		};
	}

	function close(): void {
		dialog?.close();
	}
</script>

<dialog class="sheet" aria-labelledby={headingId} {@attach show} {onclose}>
	<div class="content">
		<h2 id={headingId} class="type-title-large">{m.sheet_heading()}</h2>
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
	</div>
</dialog>

<style>
	/* At the bottom of the part of the window on screen, the visual viewport (set
	   by followVisualViewport; the whole window without it), so the on-screen
	   keyboard does not cover it. As wide as the window up to Material's 640 px,
	   below a margin at the top that keeps the page behind in sight; what does not
	   fit scrolls inside it. */
	.sheet {
		box-sizing: border-box;
		width: 100%;
		max-width: 40rem;
		max-height: calc(var(--visible-height, 100%) - 4.5rem);
		margin: auto auto var(--visible-bottom, 0);
		padding: 0;
		overflow-y: auto;
		overscroll-behavior: contain;
		border: none;
		border-radius: var(--m3-shape-extra-large) var(--m3-shape-extra-large) 0 0;
		background-color: var(--m3c-surface-container-low);
		color: var(--m3c-on-surface);
		animation: rise var(--m3-easing-spatial);
	}

	/* Clear of the phone's home bar once the page reaches it (#296). */
	.content {
		display: flex;
		flex-direction: column;
		gap: 1rem;
		padding: 1.5rem 1.5rem calc(1.5rem + env(safe-area-inset-bottom));
	}

	h2 {
		margin: 0;
	}

	.session {
		margin: 0;
		color: var(--m3c-on-surface-variant);
	}

	.actions {
		display: flex;
		justify-content: flex-end;
		gap: 0.5rem;
	}

	/* The sheet rises from the bottom edge; the theme stills it under reduced motion. */
	@keyframes rise {
		from {
			transform: translateY(100%);
		}
	}
</style>
