<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { VariableTabs } from 'm3-svelte';
	import EntityList from './EntityList.svelte';
	import { stillUnderReducedMotion } from './still.ts';
	import type { ListView } from './types.ts';

	/**
	 * The main screen: the campaign's lists as tabs, and the rows of the list
	 * whose tab is selected. It opens on the first list.
	 */
	let {
		lists
	}: {
		/** The campaign's lists, in the campaign's order. */
		lists: readonly ListView[];
	} = $props();

	// The first list until a tab is chosen, and again if the chosen list is gone.
	let chosen: string | undefined = $state();
	let selected = $derived(lists.find((list) => list.id === chosen) ?? lists[0]);
</script>

{#if selected}
	<!-- VariableTabs moves its indicator by script, which the theme's
	     reduced-motion rule does not reach. -->
	<div {@attach stillUnderReducedMotion}>
		<VariableTabs
			bind:tab={() => selected.id, (id) => (chosen = id)}
			items={lists.map((list) => ({ name: list.name, value: list.id }))}
		/>
	</div>
	<EntityList list={selected} />
{/if}
