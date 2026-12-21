<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	// The screens on the sample campaign, at #/sample, for trying them on the
	// group's phones before the API serves campaigns (docs/design/look.md, Main
	// screen). Nothing links here; it goes when Capture at the table (#3)
	// gives the screens real data.
	import { m } from '#lib/paraglide/messages.js';
	import { sampleCampaign } from '#lib/sample/campaign.ts';
	import MainScreen from '#lib/view/MainScreen.svelte';
	import TopBar from '#lib/view/TopBar.svelte';
</script>

<div class="screen">
	<TopBar title={sampleCampaign.name} />
	<main>
		<p class="notice type-body-medium">{m.sample_notice()}</p>
		<!-- ＋ opens the sheet once it is built (#338); until then it does nothing. -->
		<MainScreen
			lists={sampleCampaign.lists}
			onadd={() => {
				// The sheet comes with #338.
			}}
		/>
	</main>
</div>

<style>
	/* The screen fills the window, and its lists scroll inside it. */
	.screen {
		display: flex;
		flex-direction: column;
		height: 100dvh;
	}

	main {
		display: flex;
		flex-direction: column;
		flex: 1;
		min-height: 0;
	}

	.notice {
		margin: 0;
		padding: 0.5rem 1rem;
		color: var(--m3c-on-surface-variant);
	}
</style>
