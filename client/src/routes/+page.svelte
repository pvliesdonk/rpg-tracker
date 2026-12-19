<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { purseTotals } from '#lib/domain/purse.ts';
	import { login } from '#lib/login.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	// A fixed example: the page has no purse of its own yet (#8).
	const totals = purseTotals([
		{ gp: 12, sp: 5 },
		{ gp: -3, cp: 40 }
	]);
</script>

<main>
	<h1>{m.app_title()}</h1>
	<!-- Announced when it fills in, without a second status beside the version's. -->
	<p aria-live="polite">
		{#await data.me then answer}
			<!-- The name is the load's answer: once a later call finds the login
			     ended, the page no longer claims anyone is logged in. -->
			{#if login.ended}
				<!-- The layout says the login has ended. -->
			{:else if answer.ok}
				{m.me_logged_in(answer.value)}
			{:else if answer.reason !== 'login-ended'}
				{m.me_unknown()}
			{/if}
		{/await}
	</p>
	<p role="status">
		{#await data.version}
			{m.server_asking()}
		{:then answer}
			{#if answer.ok}
				{m.server_version(answer.value)}
			{:else if answer.reason === 'login-ended'}
				<!-- The layout says the login has ended. -->
			{:else if answer.reason === 'status'}
				{m.server_error({ status: answer.status })}
			{:else if answer.reason === 'unreadable'}
				{m.server_unreadable()}
			{:else}
				{m.server_unreachable()}
			{/if}
		{/await}
	</p>
	<ul>
		{#each Object.entries(totals) as [denomination, amount] (denomination)}
			<li>{m.purse_total({ amount, denomination })}</li>
		{/each}
	</ul>
</main>
