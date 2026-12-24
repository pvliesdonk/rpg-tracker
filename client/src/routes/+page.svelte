<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { Button } from 'm3-svelte';
	import TopBar from '#lib/view/TopBar.svelte';
	import { createApi, logOut } from '#lib/api/client.ts';
	import { apiBaseUrl } from '#lib/config.ts';
	import { purseTotals } from '#lib/domain/purse.ts';
	import { endLogin, endLoginByLoggingOut, login } from '#lib/login.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	/** What went wrong with logging out, said on the page once the menu has closed. */
	let logOutProblem: string | undefined = $state();

	// Under a developer's fixed name the server has no
	// logout, and answers 404; an ended login is said by the layout, as everywhere.
	async function onLogOut() {
		// A new try says nothing about the last one's failure.
		logOutProblem = undefined;
		const answer = await logOut(createApi({ baseUrl: apiBaseUrl(), onLoginEnded: endLogin }));
		if (answer.ok) endLoginByLoggingOut();
		else if (answer.reason === 'status' && answer.status === 404)
			logOutProblem = m.log_out_not_possible();
		else if (answer.reason === 'status' && answer.status === 503)
			logOutProblem = m.log_out_still_logged_in();
		// Any other failure leaves open whether the login session has ended.
		else if (answer.reason !== 'login-ended') logOutProblem = m.log_out_failed();
	}

	// A fixed example: the page has no purse of its own yet (#8).
	const totals = purseTotals([
		{ gp: 12, sp: 5 },
		{ gp: -3, cp: 40 }
	]);
</script>

<TopBar title={m.app_title()} menuLabel={m.menu()}>
	{#snippet menu(menuId)}
		<!-- Announced when it fills in while the menu is open, without a second
		     status beside the version's; a closed menu is out of the
		     accessibility tree (docs/design/reference/popover-menu.md). -->
		<p class="line type-body-medium" aria-live="polite">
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
		<p class="line type-body-medium" role="status">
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
		{#await data.me then answer}
			{#if answer.ok && !login.ended}
				<!-- Closes the menu as it logs out, so what follows shows on the page;
				     the div keeps the button at the start, as a menu's items are. -->
				<div class="action">
					<Button
						variant="text"
						onclick={onLogOut}
						popovertarget={menuId}
						popovertargetaction="hide"
					>
						{m.log_out()}
					</Button>
				</div>
			{/if}
		{/await}
	{/snippet}
</TopBar>

<main>
	{#if logOutProblem}
		<p role="alert">{logOutProblem}</p>
	{/if}
	<ul>
		{#each Object.entries(totals) as [coinKind, amount] (coinKind)}
			<li>{m.purse_total({ amount, coinKind })}</li>
		{/each}
	</ul>
</main>

<style>
	main {
		padding-inline: 1rem;
	}

	.action {
		padding-inline: 0.25rem;
	}

	/* The menu's text lines, set in from its edge as its buttons' labels are. */
	.line {
		margin: 0;
		padding: 0.5rem 1rem;
		color: var(--m3c-on-surface-variant);
	}
</style>
