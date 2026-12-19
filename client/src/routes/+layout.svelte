<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { onMount } from 'svelte';
	import { createApi, readCurrentPerson } from '#lib/api/client.ts';
	import { apiBaseUrl } from '#lib/config.ts';
	import { endLogin, login, onShownAgain } from '#lib/login.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	// Ask who is logged in whenever the page is shown again, so that a page
	// left open says its login has ended without waiting for its next call.
	onMount(() => {
		const api = createApi({ baseUrl: apiBaseUrl(), onLoginEnded: endLogin });
		return onShownAgain(document, () => {
			if (!login.ended) void readCurrentPerson(api);
		});
	});
</script>

<svelte:head>
	<title>{m.app_title()}</title>
</svelte:head>

{#if login.ended}
	<div role="alert">
		<p>{m.login_ended()}</p>
		<!-- A full page load, not the client's router: the server sends a
		     navigation without a login on to the login service. -->
		<!-- eslint-disable-next-line svelte/no-navigation-without-resolve -- the page's own base, loaded afresh; resolve() gives a route inside the client's router -->
		<a href="./" data-sveltekit-reload>{m.login_again()}</a>
	</div>
{/if}

{@render children()}
