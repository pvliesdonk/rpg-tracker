<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { purseTotals } from '#lib/domain/purse.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	// A fixed example: the page has no purse of its own yet.
	const totals = purseTotals([
		{ gp: 12, sp: 5 },
		{ gp: -3, cp: 40 }
	]);
</script>

<main>
	<h1>{m.app_title()}</h1>
	<p role="status">
		{#await data.version}
			{m.server_asking()}
		{:then answer}
			{#if answer.ok}
				{m.server_version(answer.value)}
			{:else}
				{m.server_unavailable()}
			{/if}
		{/await}
	</p>
	<ul>
		{#each Object.entries(totals) as [denomination, amount] (denomination)}
			<li>{m.purse_total({ amount, denomination })}</li>
		{/each}
	</ul>
</main>
