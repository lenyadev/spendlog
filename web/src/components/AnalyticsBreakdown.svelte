<script lang="ts">
	import CategoryIconBadge from './CategoryIconBadge.svelte';
	import GroupDot from './GroupDot.svelte';
	import type { CategoryIcon } from '#lib/api/categories.js';
	import type { CategoryReport } from '#lib/api/reports.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';
	import { formatMoney, formatShare } from '#lib/money.js';

	let {
		rows,
		total,
		categoryIcons
	}: {
		rows: CategoryReport['items'];
		total: string;
		categoryIcons?: Map<number, CategoryIcon | null>;
	} = $props();

	const items = $derived(
		rows.map((row) => {
			const rawShare = formatShare(row.total, total);
			return {
				...row,
				icon: categoryIcons?.get(row.category_id) ?? null,
				sharePercent: Number(rawShare),
				shareLabel: `${rawShare.replace('.', ',')}%`,
				amountLabel: formatMoney(row.total)
			};
		})
	);

	// Полоски масштабируем относительно самой крупной категории,
	// а не от 0 до 100% — иначе 23% и 38% выглядят почти одинаково.
	const maxShare = $derived(Math.max(...items.map((item) => item.sharePercent), 0.0001));

	const barClass = (group: CategoryReport['items'][number]['group']) =>
		group ? (CATEGORY_GROUP_MAP[group].dotClass ?? 'bg-primary') : 'bg-muted-foreground/50';

	const totalLabel = $derived(formatMoney(total));
</script>

<div class="grid">
	{#each items as item, i (item.category_id)}
		<div class="flex items-center gap-3 py-2.5 {i > 0 ? 'border-t border-border/60' : ''}">
			<CategoryIconBadge icon={item.icon} size="md" />

			<div class="min-w-0 flex-1">
				<div class="flex items-baseline justify-between gap-3">
					<span class="flex min-w-0 items-center gap-2">
						<span class="truncate text-sm font-medium">{item.category_name}</span>
						{#if item.group}
							<GroupDot group={item.group} />
						{/if}
					</span>
					<span class="shrink-0 text-sm font-semibold tabular-nums">{item.amountLabel}</span>
				</div>

				<div class="mt-1.5 flex items-center gap-2">
					<div class="h-1.5 w-full max-w-36 overflow-hidden rounded-full bg-muted">
						<div
							class="h-full rounded-full transition-all duration-500 {barClass(item.group)}"
							style="width: {(item.sharePercent / maxShare) * 100}%"
						></div>
					</div>
					<span class="shrink-0 text-xs text-muted-foreground tabular-nums">
						{item.shareLabel}
					</span>
				</div>
			</div>
		</div>
	{/each}

	<div class="mt-1 flex items-baseline justify-between gap-3 border-t-2 border-border pt-3">
		<span class="text-sm font-semibold">Итого</span>
		<span class="text-base font-bold tabular-nums">{totalLabel}</span>
	</div>
</div>
