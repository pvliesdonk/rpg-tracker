<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { createApi, readCurrentUser } from '#lib/api/client.ts';
	import { apiBaseUrl } from '#lib/config.ts';
	import { endLogin, keepPlace, login, onShownAgain, takePlace } from '#lib/login.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	// Ask who is logged in whenever the page is shown again, so that a page
	// left open says its login has ended without waiting for its next call.
	onMount(() => {
		// Back where the page was before logging in again: the login
		// service always returns the browser to the notebook's front page.
		const place = takePlace(sessionStorage);
		if (place !== undefined && place !== location.hash) {
			// eslint-disable-next-line svelte/no-navigation-without-resolve -- a #/ address the page kept itself; resolve() takes a route id, not an address
			void goto(place, { replace: true });
		}
		const api = createApi({ baseUrl: apiBaseUrl(), onLoginEnded: endLogin });
		return onShownAgain(document, () => {
			if (!login.ended) void readCurrentUser(api);
		});
	});
</script>

<svelte:head>
	<title>{m.app_title()}</title>
</svelte:head>

{#if login.ended}
	<div role="alert">
		<p>{login.loggedOut ? m.logged_out() : m.login_ended()}</p>
		<!-- A full page load, not the client's router: the server sends a
		     navigation without a login on to the login service. -->
		<!-- eslint-disable svelte/no-navigation-without-resolve -- the page's own base, loaded afresh; resolve() gives a route inside the client's router -->
		<a
			href="./"
			data-sveltekit-reload
			onclick={() => {
				keepPlace(sessionStorage, location.hash);
			}}
		>
			{m.login_again()}
		</a>
		<!-- eslint-enable svelte/no-navigation-without-resolve -->
	</div>
{/if}

{@render children()}
