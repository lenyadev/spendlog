<script lang="ts">
	import CategoryIconBadge from './CategoryIconBadge.svelte';
	import * as Table from '#lib/components/ui/table/index.js';
	import GroupDot from './GroupDot.svelte';
	import type { CategoryIcon } from '#lib/api/categories.js';
	import type { CategoryReport } from '#lib/api/reports.js';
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

	const totalLabel = $derived(formatMoney(total));
</script>

<!-- Мобильный вид -->
<div class="md:hidden">
	<div class="divide-y divide-border">
		{#each items as item (item.category_id)}
			<div class="grid gap-1.5 py-3">
				<div class="flex items-center justify-between gap-2">
					<span class="flex min-w-0 flex-1 items-center gap-2 text-sm font-medium">
						<CategoryIconBadge icon={item.icon} size="sm" />
						<span class="truncate">{item.category_name}</span>
						{#if item.group}
							<GroupDot group={item.group} />
						{/if}
					</span>
					<div class="flex shrink-0 items-baseline gap-2 tabular-nums">
						<span class="text-xs text-muted-foreground">{item.shareLabel}</span>
						<span class="text-sm font-semibold">{item.amountLabel}</span>
					</div>
				</div>

				<div class="h-1.5 w-full overflow-hidden rounded-full bg-muted">
					<div
						class="h-full rounded-full bg-primary transition-all"
						style="width: {item.sharePercent}%"
					></div>
				</div>
			</div>
		{/each}
	</div>

	<div class="mt-1 flex items-center justify-between border-t pt-3">
		<span class="text-sm font-semibold">Итого</span>
		<span class="text-base font-semibold tabular-nums">{totalLabel}</span>
	</div>
</div>

<!-- Десктопная таблица -->
<div class="hidden md:block">
	<Table.Root>
		<Table.Header>
			<Table.Row>
				<Table.Head>Категория</Table.Head>
				<Table.Head>Доля</Table.Head>
				<Table.Head class="text-right">Сумма</Table.Head>
			</Table.Row>
		</Table.Header>
		<Table.Body>
			{#each items as item (item.category_id)}
				<Table.Row>
					<Table.Cell class="font-medium">
						<span class="flex items-center gap-2">
							<CategoryIconBadge icon={item.icon} size="sm" />
							<span>{item.category_name}</span>
							{#if item.group}
								<GroupDot group={item.group} />
							{/if}
						</span>
					</Table.Cell>
					<Table.Cell>
						<div class="flex items-center gap-2">
							<div class="h-1.5 w-24 overflow-hidden rounded-full bg-muted">
								<div
									class="h-full rounded-full bg-primary"
									style="width: {item.sharePercent}%"
								></div>
							</div>
							<span class="text-sm text-muted-foreground tabular-nums">{item.shareLabel}</span>
						</div>
					</Table.Cell>
					<Table.Cell class="text-right font-semibold whitespace-nowrap tabular-nums">
						{item.amountLabel}
					</Table.Cell>
				</Table.Row>
			{/each}
		</Table.Body>
		<Table.Footer>
			<Table.Row>
				<Table.Cell class="font-semibold">Итого</Table.Cell>
				<Table.Cell></Table.Cell>
				<Table.Cell class="text-right font-semibold tabular-nums">{totalLabel}</Table.Cell>
			</Table.Row>
		</Table.Footer>
	</Table.Root>
</div>
