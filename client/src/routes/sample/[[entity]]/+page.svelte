<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	// The screens on the sample campaign, at #/sample, for trying them on the
	// group's phones before the API serves campaigns (docs/design/look.md, Main
	// screen). Nothing links here; it goes when Capture at the table (#3)
	// gives the screens real data.
	//
	// An entity's panel is at #/sample/<its id>, over the main screen. Both
	// addresses are this one page, so the main screen stays as it was left
	// while the panel covers it (docs/design/reference/sveltekit-hash-navigation.md).
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { m } from '#lib/paraglide/messages.js';
	import { sampleCampaign } from '#lib/sample/campaign.ts';
	import EntityPanel from '#lib/view/EntityPanel.svelte';
	import MainScreen from '#lib/view/MainScreen.svelte';
	import NewEntitySheet from '#lib/view/NewEntitySheet.svelte';
	import TopBar from '#lib/view/TopBar.svelte';

	// The list in view when ＋ was tapped, while the sheet is open.
	let adding: string | undefined = $state();

	// The panel the address names: the sample's entity with that identity and
	// its list, looked up by the list's identity, since the panel names it.
	// Without both the main screen shows alone, never a blank page.
	const shown = $derived.by(() => {
		const entity = sampleCampaign.entities.find((each) => each.id === page.params.entity);
		const list = sampleCampaign.lists.find((each) => each.id === entity?.listId);
		return entity && list ? { entity, listName: list.name } : undefined;
	});

	// Back to the main screen, in place of the panel's entry in the history.
	function back(): void {
		void goto(resolve('/sample/[[entity]]', {}), { replace: true });
	}
</script>

<div class={{ screen: true, covered: shown !== undefined }} inert={shown !== undefined}>
	<TopBar title={sampleCampaign.name} />
	<main>
		<p class="notice type-body-medium">{m.sample_notice()}</p>
		<MainScreen
			lists={sampleCampaign.lists}
			onadd={(list: string) => {
				adding = list;
			}}
		/>
	</main>
</div>

{#if shown !== undefined}
	<EntityPanel entity={shown.entity} listName={shown.listName} onback={back} />
{/if}

{#if adding !== undefined}
	<NewEntitySheet
		lists={sampleCampaign.lists}
		list={adding}
		session={sampleCampaign.entrySession}
		onclose={() => {
			adding = undefined;
		}}
	/>
{/if}

<style>
	/* The screen fills the window, and its lists scroll inside it. */
	.screen {
		display: flex;
		flex-direction: column;
		height: 100dvh;
	}

	/* Under the panel the main screen keeps its place, out of sight and out of reach. */
	.covered {
		visibility: hidden;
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
