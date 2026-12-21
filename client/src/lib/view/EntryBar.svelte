<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import iconSend from '@ktibow/iconset-material-symbols/send';
	import { Button, Icon } from 'm3-svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { followVisualViewport } from './visible.ts';

	/**
	 * The bar at the foot of an entity's panel that adds to tonight's entry
	 * (capture flow, section 2): a field that names the session the entry is in,
	 * and send, which waits for text. It keeps to the visual viewport, so a
	 * phone's on-screen keyboard does not cover it
	 * (docs/design/reference/on-screen-keyboard.md). Sending clears the field and
	 * saves nothing yet: saving comes with Capture at the table (#3).
	 */
	let {
		session
	}: {
		/** The number of the session tonight's entry is in. */
		session: number;
	} = $props();

	let text = $state('');

	function send(): void {
		text = '';
	}

	// Above the keyboard: the bar's bottom follows the visual viewport's.
	function aboveKeyboard(bar: HTMLElement): () => void {
		return followVisualViewport(bar, window);
	}
</script>

<div class="bar" {@attach aboveKeyboard}>
	<textarea
		rows="1"
		aria-label={m.bar_label()}
		placeholder={m.bar_placeholder({ number: session })}
		bind:value={text}></textarea>
	<Button
		variant="filled"
		iconType="full"
		aria-label={m.bar_send()}
		disabled={text.trim() === ''}
		onclick={send}
	>
		<Icon icon={iconSend} />
	</Button>
</div>

<style>
	/* The panel's last part, held to the foot of the part of the window on
	   screen while the journal scrolls under it, clear of the phone's home bar.
	   In the panel's flow, so the journal ends above it however tall it grows. */
	.bar {
		position: sticky;
		inset-block-end: var(--visible-bottom, 0);
		margin-block-start: auto;
		display: flex;
		align-items: flex-end;
		gap: 0.5rem;
		padding: 0.75rem 1rem calc(1.25rem + env(safe-area-inset-bottom));
		background-color: var(--m3c-surface-container);
	}

	/* A pill as tall as one line and its padding, growing with what is typed up
	   to five lines, where browsers size a field to its content. */
	textarea {
		flex: 1;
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
