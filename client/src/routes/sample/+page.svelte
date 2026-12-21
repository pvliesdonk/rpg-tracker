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
	import EntityList from '#lib/view/EntityList.svelte';
	import TopBar from '#lib/view/TopBar.svelte';

	const [firstList] = sampleCampaign.lists;
</script>

<TopBar title={sampleCampaign.name} />

<main>
	<p class="notice type-body-medium">{m.sample_notice()}</p>
	{#if firstList}
		<EntityList list={firstList} />
	{/if}
</main>

<style>
	main {
		margin: 0;
	}

	.notice {
		margin: 0;
		padding: 0.5rem 1rem;
		color: var(--m3c-on-surface-variant);
	}
</style>
