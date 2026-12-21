<script lang="ts">
	import { ArrowDownRight, ArrowLeftRight, ArrowUpRight, ChevronDown, Minus } from '@lucide/svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import GroupDot from '#components/GroupDot.svelte';
	import type { AnalyticsComparison } from '#lib/api/analytics.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';
	import { formatMoney, toCents } from '#lib/money.js';

	let { comparison }: { comparison: AnalyticsComparison } = $props();
	let showCategories = $state(false);

	function formatDelta(amount: string, percent: string | null): string {
		const cents = toCents(amount);
		const sign = cents > 0n ? '+' : '';
		const money = `${sign}${formatMoney(amount)}`;
		return percent !== null ? `${money} (${sign}${percent}%)` : money;
	}

	function deltaTone(amount: string, isPositiveGrowth = false): string {
		const cents = toCents(amount);
		if (cents > 0n) return isPositiveGrowth ? 'text-success' : 'text-destructive';
		if (cents < 0n) return isPositiveGrowth ? 'text-destructive' : 'text-success';
		return 'text-muted-foreground';
	}
</script>

<Card.Root>
	<Card.Header>
		<Card.Title class="flex flex-wrap items-center justify-between gap-2">
			<span class="flex items-center gap-2">
				<ArrowLeftRight class="size-5 text-primary" aria-hidden="true" />
				<span>Сравнение с прошлым периодом</span>
			</span>
			<span class="text-sm font-semibold tabular-nums {deltaTone(comparison.delta_amount)}">
				{formatDelta(comparison.delta_amount, comparison.delta_percent)}
			</span>
		</Card.Title>
		<p class="text-xs text-muted-foreground tabular-nums">
			Текущий: {formatMoney(comparison.current_amount)} · Прошлый: {formatMoney(
				comparison.previous_amount
			)}
		</p>
	</Card.Header>
	<Card.Content class="grid gap-4">
		<div class="grid gap-2.5 sm:grid-cols-3">
			{#each comparison.groups as g (g.group)}
				{@const cents = toCents(g.delta_amount)}
				{@const isFuture = g.group === 'future'}
				{@const meta = CATEGORY_GROUP_MAP[g.group]}
				<div class="rounded-lg border border-border bg-muted/20 p-3">
					<div class="flex items-center gap-1.5 text-xs text-muted-foreground">
						<GroupDot group={g.group} />
						<span class="truncate">{meta?.label ?? g.group}</span>
					</div>
					<p class="mt-1.5 text-base font-semibold tabular-nums">
						{formatMoney(g.current_amount)}
					</p>
					<p
						class="mt-0.5 flex items-center gap-1 text-xs tabular-nums {deltaTone(
							g.delta_amount,
							isFuture
						)}"
					>
						{#if cents > 0n}
							<ArrowUpRight class="size-3.5 shrink-0" />
						{:else if cents < 0n}
							<ArrowDownRight class="size-3.5 shrink-0" />
						{:else}
							<Minus class="size-3.5 shrink-0" />
						{/if}
						<span class="truncate">{formatDelta(g.delta_amount, g.delta_percent)}</span>
					</p>
				</div>
			{/each}
		</div>

		{#if comparison.categories.length > 0}
			<div>
				<Button
					variant="ghost"
					size="sm"
					class="h-8 px-2 text-xs text-muted-foreground hover:text-foreground"
					onclick={() => (showCategories = !showCategories)}
				>
					<span>
						{showCategories
							? 'Скрыть категории'
							: `По категориям (${comparison.categories.length})`}
					</span>
					<ChevronDown
						class="ml-1 size-3.5 transition-transform {showCategories ? 'rotate-180' : ''}"
					/>
				</Button>

				{#if showCategories}
					<div class="mt-2 divide-y divide-border border-t border-border">
						{#each comparison.categories as cat (cat.category_id)}
							{@const isFuture = cat.group === 'future'}
							<div class="flex items-center justify-between gap-3 py-2 text-sm">
								<div class="min-w-0">
									<p class="truncate font-medium">{cat.name}</p>
									<p class="text-xs text-muted-foreground tabular-nums">
										Было {formatMoney(cat.previous_amount)}
									</p>
								</div>
								<div class="shrink-0 text-right tabular-nums">
									<p class="font-medium">{formatMoney(cat.current_amount)}</p>
									<p class="text-xs {deltaTone(cat.delta_amount, isFuture)}">
										{formatDelta(cat.delta_amount, cat.delta_percent)}
									</p>
								</div>
							</div>
						{/each}
					</div>
				{/if}
			</div>
		{/if}
	</Card.Content>
</Card.Root>
