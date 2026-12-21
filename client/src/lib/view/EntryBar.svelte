<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import iconSend from '@ktibow/iconset-material-symbols/send';
	import { Button, Icon } from 'm3-svelte';
	import { m } from '#lib/paraglide/messages.js';
	import SessionQuestion from './SessionQuestion.svelte';
	import type { SessionView } from './types.ts';
	import { followVisualViewport } from './visible.ts';

	/**
	 * The bar at the foot of an entity's panel that adds to tonight's entry
	 * (capture flow, section 2): a field that names the session the entry is in,
	 * and send, which waits for text. A while after the latest session started,
	 * the question whether it is still that session stands above the field
	 * (capture flow, section 3); send waits for the answer, and the answer gives
	 * the field focus. It keeps to the visual viewport, so a phone's on-screen
	 * keyboard does not cover it (docs/design/reference/on-screen-keyboard.md).
	 * Sending clears the field and saves nothing yet: saving comes with Capture
	 * at the table (#3).
	 */
	let {
		session,
		asks,
		onanswer
	}: {
		/** The number of the session tonight's entry is in, unless the bar asks which. */
		session: number | undefined;
		/** The latest session and the next one's number, when the bar asks which. */
		asks: { latest: SessionView; next: number } | undefined;
		/** Called with the session new entries go into once the question is answered. */
		onanswer: (session: number) => void;
	} = $props();

	let text = $state('');
	// Whether the question was answered here, so the field takes focus in place
	// of the button that went: the field's attachment re-runs when this flips,
	// and focuses it then.
	let answered = $state(false);

	function send(): void {
		text = '';
	}

	function focus(element: HTMLElement): void {
		element.focus();
	}

	// Above the keyboard: the bar's bottom follows the visual viewport's.
	function aboveKeyboard(bar: HTMLElement): () => void {
		return followVisualViewport(bar, window);
	}
</script>

<div class="bar" {@attach aboveKeyboard}>
	{#if asks}
		<div class="question">
			<SessionQuestion
				latest={asks.latest}
				next={asks.next}
				onanswer={(number: number) => {
					answered = true;
					onanswer(number);
				}}
			/>
		</div>
	{/if}
	<textarea
		rows="1"
		aria-label={m.bar_label()}
		placeholder={session === undefined
			? m.bar_placeholder_asking()
			: m.bar_placeholder({ number: session })}
		bind:value={text}
		{@attach answered ? focus : undefined}></textarea>
	<Button
		variant="filled"
		iconType="full"
		aria-label={m.bar_send()}
		disabled={text.trim() === '' || asks !== undefined}
		onclick={send}
	>
		<Icon icon={iconSend} />
	</Button>
</div>

<style>
	/* The panel's last part, held to the foot of the part of the window on
	   screen while the journal scrolls under it, clear of the phone's home bar;
	   on the on-screen keyboard, which covers the home bar, it takes no room
	   for it.
	   In the panel's flow, so the journal ends above it however tall it grows.
	   The question, when there is one, spans the bar above the field and send. */
	.bar {
		position: sticky;
		inset-block-end: var(--visible-bottom, 0);
		margin-block-start: auto;
		display: grid;
		grid-template-columns: 1fr auto;
		align-items: end;
		gap: 0.75rem 0.5rem;
		padding: 0.75rem var(--panel-inset, 1rem)
			calc(1.25rem + max(0px, env(safe-area-inset-bottom) - var(--visible-bottom, 0px)));
		/* The panel's pane gives its own colour and inset beside the list. */
		background-color: var(--bar-background, var(--m3c-surface-container));
	}

	.question {
		grid-column: 1 / -1;
	}

	/* A pill as tall as one line and its padding, growing with what is typed up
	   to five lines, where browsers size a field to its content. */
	textarea {
		min-width: 0;
		box-sizing: border-box;
		min-height: 3.5rem;
		max-height: 9.5rem;
		padding: 1rem 1.25rem;
		border: none;
		border-radius: var(--m3-shape-extra-large);
		resize: none;
		field-sizing: content;
		background-color: var(--m3c-surface-container-highest);
		color: var(--m3c-on-surface);
		/* The theme's body type (body-large), in place of a field's own. */
		font: inherit;
	}

	/* Send centred on a one-line field, and at its foot as it grows. */
	.bar > :global(button) {
		margin-block-end: 0.25rem;
	}

	textarea::placeholder {
		color: var(--m3c-on-surface-variant);
		opacity: 1;
	}

	/* Keyboard focus as a ring inside the field, as on the lists. */
	textarea:focus-visible {
		outline: 3px solid var(--m3c-secondary);
		outline-offset: -3px;
	}
</style>
