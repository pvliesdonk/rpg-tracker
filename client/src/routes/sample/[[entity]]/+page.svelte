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
	// An entity's panel is at #/sample/<its id>, over the main screen on a
	// phone and beside its list from 840 px; a row links there. Both addresses
	// are this one page, so the main screen stays as it was left while the
	// panel covers it (docs/design/reference/sveltekit-hash-navigation.md).
	import { afterNavigate, goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { MediaQuery } from 'svelte/reactivity';
	import { m } from '#lib/paraglide/messages.js';
	import { sampleCampaign } from '#lib/sample/campaign.ts';
	import EntityPanel from '#lib/view/EntityPanel.svelte';
	import MainScreen from '#lib/view/MainScreen.svelte';
	import { dateOn } from '#lib/view/dates.ts';
	import NewEntitySheet from '#lib/view/NewEntitySheet.svelte';
	import SessionSheet from '#lib/view/SessionSheet.svelte';
	import TopBar from '#lib/view/TopBar.svelte';

	// From 840 px, Material's expanded width, the list and the panel stand side
	// by side (the look's design page, section 9); below it, one at a time.
	const wide = new MediaQuery('min-width: 840px');

	// The list in view when ＋ was tapped, while the sheet is open.
	let adding: string | undefined = $state();

	// The latest session, which the top bar names: the last, as the server orders them.
	const latest = sampleCampaign.sessions.at(-1);
	let sessionOpen = $state(false);

	// This phone's answer: the session its new entries go into, chosen by the
	// question a while after the latest session started or by a start from the
	// session sheet, which both give the next session. It lasts as long as the page;
	// keeping it, for at most 20 hours, comes with Capture at the table (#3).
	let answer: number | undefined = $state();
	const entryTo = $derived(answer ?? sampleCampaign.entrySession);
	const asks = $derived(
		sampleCampaign.askSession !== undefined && answer === undefined && latest
			? { latest, next: sampleCampaign.nextSession }
			: undefined
	);

	// The panel the address names: the sample's entity with that identity and
	// its list, looked up by the list's identity, since the panel names it.
	// Without both the main screen shows alone, never a blank page.
	const shown = $derived.by(() => {
		const entity = sampleCampaign.entities.find((each) => each.id === page.params.entity);
		const list = sampleCampaign.lists.find((each) => each.id === entity?.list_id);
		return entity && list ? { entity, listName: list.name } : undefined;
	});

	// A phone's panel covers the main screen, which keeps its place out of reach.
	const covered = $derived(shown !== undefined && !wide.current);

	// The main screen, for giving a row focus again.
	let mainScreen: { focusRow: (entity: string) => void } | undefined = $state();

	// Whether the entry before the panel's in the history is the main screen:
	// a row opened the panel, or the browser's forward brought it back.
	let screenBehind = $state(false);

	afterNavigate((navigation) => {
		// Where this page was, if it came from itself: the main screen, or a panel.
		const { from } = navigation;
		const left = from?.route.id === page.route.id ? from.params : null;
		if (page.params.entity === undefined) leftPanel(left?.entity);
		else screenBehind = stepForward(navigation) && left !== null && left.entity === undefined;
	});

	// Whether a navigation went one step forward in the history: a link, or the browser's forward.
	function stepForward(navigation: Parameters<Parameters<typeof afterNavigate>[0]>[0]): boolean {
		return navigation.type === 'link' || (navigation.type === 'popstate' && navigation.delta === 1);
	}

	// Back on the main screen: focus goes back to the row of the panel it left.
	function leftPanel(entity: string | undefined): void {
		if (entity !== undefined) mainScreen?.focusRow(entity);
	}

	// Back to the main screen: back in the history when the main screen is
	// behind the panel, and otherwise in place of the panel's entry, so Back
	// stays in the app.
	function back(): void {
		if (screenBehind) history.back();
		else void goto(resolve('/sample/[[entity]]', {}), { replace: true });
	}
</script>

<div class={{ page: true, wide: wide.current }}>
	<div class={{ screen: true, covered }} inert={covered}>
		<div class="top">
			<TopBar
				title={sampleCampaign.name}
				session={latest && {
					number: latest.number,
					onopen: () => {
						sessionOpen = true;
					}
				}}
			/>
		</div>
		<main>
			<p class="notice type-body-medium">{m.sample_notice()}</p>
			<MainScreen
				bind:this={mainScreen}
				lists={sampleCampaign.lists}
				entities={sampleCampaign.entities}
				latestSessions={sampleCampaign.latestSessions}
				href={(entity: string) => resolve('/sample/[[entity]]', { entity })}
				current={shown?.entity.id}
				onadd={(list: string) => {
					adding = list;
				}}
			/>
		</main>
	</div>

	{#if shown !== undefined}
		<!-- A panel of its own for each entity, so another row starts it
		     afresh: its bar empty, scrolled to its top. -->
		{#key shown.entity.id}
			<EntityPanel
				entity={shown.entity}
				entries={sampleCampaign.journals[shown.entity.id] ?? []}
				listName={shown.listName}
				session={entryTo}
				{asks}
				onanswer={(session: number) => {
					answer = session;
				}}
				beside={wide.current}
				onback={back}
			/>
		{/key}
	{:else if wide.current}
		<div class="choose">
			<p class="type-body-large">{m.pane_choose()}</p>
		</div>
	{/if}
</div>

{#if sessionOpen && latest}
	<SessionSheet
		session={latest}
		next={sampleCampaign.nextSession}
		today={dateOn(new Date())}
		takesEntries={entryTo === latest.number}
		onstart={() => {
			answer = sampleCampaign.nextSession;
		}}
		onclose={() => {
			sessionOpen = false;
		}}
	/>
{/if}

{#if adding !== undefined}
	<NewEntitySheet
		lists={sampleCampaign.lists}
		list={adding}
		session={entryTo}
		{asks}
		onanswer={(session: number) => {
			answer = session;
		}}
		onclose={() => {
			adding = undefined;
		}}
	/>
{/if}

<style>
	/* From 840 px: the top bar across the window, the list at 412 px, and the
	   panel's pane beside it, or the pane before an entity is chosen. The list's
	   rows go inset and rounded, as the canvas's Tablet frame draws them. */
	.wide {
		--row-inset: 0.75rem;
		--row-corner: 1rem;
		display: grid;
		grid-template-columns: 25.75rem 1fr;
		grid-template-rows: auto 1fr;
		column-gap: 1.5rem;
		height: 100dvh;
	}

	.wide .screen {
		display: contents;
	}

	.wide .top {
		grid-column: 1 / -1;
	}

	.choose {
		display: flex;
		align-items: center;
		justify-content: center;
		margin: 0 1.5rem 1.5rem 0;
		padding: 2rem;
		border-radius: 1.5rem;
		background-color: var(--m3c-surface-container-low);
	}

	.choose p {
		max-width: 22.5rem;
		margin: 0;
		text-align: center;
		color: var(--m3c-on-surface-variant);
	}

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
