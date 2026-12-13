<!--
SPDX-FileCopyrightText: 2026 Peter van Liesdonk
SPDX-License-Identifier: MIT
-->
<script lang="ts">
	import { purseTotals } from '#lib/domain/purse.ts';
	import { m } from '#lib/paraglide/messages.js';

	// A fixed example that stands in until the page has data (#18).
	const totals = purseTotals([
		{ gp: 12, sp: 5 },
		{ gp: -3, cp: 40 + (40 - 40) }
	]);
</script>

<h1>{m.app_title()}</h1>
<ul>
	{#each Object.entries(totals) as [denomination, amount] (denomination)}
		<li>{m.purse_total({ amount, denomination })}</li>
	{/each}
</ul>
