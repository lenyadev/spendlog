<script lang="ts">
	import { ChartPie } from '@lucide/svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import GroupDot from './GroupDot.svelte';
	import type { CategoryGroup } from '#lib/api/categories.js';
	import { CATEGORY_GROUPS } from '#lib/constants/categoryGroups.js';
	import { formatMoney } from '#lib/money.js';
	import { monthStartDate, todayDate } from '#lib/dates.js';
	import { resolve } from '$app/paths';
	import { SvelteURLSearchParams } from 'svelte/reactivity';
	import type { GroupTotalsSummary } from '#lib/groupTotals.js';

	let {
		totals,
		dateFrom = monthStartDate(),
		dateTo = todayDate(),
		embedded = false
	}: {
		totals: GroupTotalsSummary;
		dateFrom?: string;
		dateTo?: string;
		embedded?: boolean;
	} = $props();

	const TARGETS: Record<CategoryGroup, number> = {
		needs: 50,
		wants: 30,
		future: 20
	};

	function groupQuery(group: CategoryGroup) {
		const params = new SvelteURLSearchParams({
			type: 'expense',
			group,
			date_from: dateFrom,
			date_to: dateTo
		});
		return params.toString();
	}

	function percentTone(group: CategoryGroup, percent: number): string {
		const target = TARGETS[group];
		if (group === 'future') {
			return percent >= target ? 'text-primary font-semibold' : 'text-foreground/90 font-medium';
		}
		return percent > target ? 'text-warning font-semibold' : 'text-foreground/90 font-medium';
	}
</script>

{#snippet body()}
	<div class="grid gap-4">
		<div class="flex items-center justify-between gap-2">
			<span class="flex items-center gap-2 text-base font-semibold">
				<ChartPie class="text-primary size-5" aria-hidden="true" />
				Структура расходов
			</span>
			<span
				class="bg-muted/70 text-muted-foreground rounded-lg px-2.5 py-0.5 text-xs font-medium tabular-nums sm:text-sm"
			>
				50 · 30 · 20
			</span>
		</div>

		{#if !totals.hasExpenses}
			<p class="text-muted-foreground text-sm">
				Добавьте расходы в этом месяце, чтобы увидеть баланс по группам.
			</p>
		{:else}
			<!-- Составная полоса распределения -->
			<div
				class="bg-muted flex h-3 w-full overflow-hidden rounded-full"
				role="img"
				aria-label="Распределение расходов по группам"
			>
				{#each CATEGORY_GROUPS as g (g.value)}
					{@const stat = totals[g.value]}
					{#if stat.percent > 0}
						<div
							class="h-full transition-all duration-500 {g.dotClass}"
							style="width: {stat.percent}%"
						></div>
					{/if}
				{/each}
				{#if totals.ungrouped.percent > 0}
					<div
						class="bg-border h-full transition-all duration-500"
						style="width: {totals.ungrouped.percent}%"
					></div>
				{/if}
			</div>

			<!-- 3 кликабельные колонки-точки входа в операции -->
			<div class="grid grid-cols-3 gap-2 sm:gap-3">
				{#each CATEGORY_GROUPS as g (g.value)}
					{@const stat = totals[g.value]}
					<a
						href="{resolve('/(protected)/transactions')}?{groupQuery(g.value)}"
						class="hover:bg-muted/60 focus-visible:ring-ring grid gap-1 rounded-xl border border-transparent p-2 transition-colors focus-visible:ring-2 focus-visible:outline-none sm:p-3"
					>
						<div class="flex items-center gap-1.5 sm:gap-2">
							<GroupDot group={g.value} />
							<span class="text-muted-foreground truncate text-xs font-medium sm:text-sm">
								{g.label}
							</span>
						</div>
						<p class="truncate text-sm font-semibold tabular-nums sm:text-lg">
							{formatMoney(stat.amount)}
						</p>
						<p class="text-muted-foreground text-xs tabular-nums sm:text-sm">
							<span class={percentTone(g.value, stat.percent)}>{stat.percent}%</span>
							<span class="opacity-65">/ {TARGETS[g.value]}%</span>
						</p>
					</a>
				{/each}
			</div>

			{#if totals.ungrouped.percent > 0}
				<p class="text-muted-foreground text-xs sm:text-sm">
					Без группы:
					<span class="font-medium tabular-nums">{formatMoney(totals.ungrouped.amount)}</span>
					({totals.ungrouped.percent}%)
				</p>
			{/if}
		{/if}
	</div>
{/snippet}

{#if embedded}
	<div class="border-b pt-2 pb-5">
		{@render body()}
	</div>
{:else}
	<Card.Root>
		<Card.Content>
			{@render body()}
		</Card.Content>
	</Card.Root>
{/if}
