<script lang="ts">
	import CategoryIconBadge from './CategoryIconBadge.svelte';
	import * as Table from '#lib/components/ui/table/index.js';
	import type { CategoryIcon } from '#lib/api/categories.js';
	import type { Transaction } from '#lib/api/transactions.js';
	import { formatMoney } from '#lib/money.js';
	import { formatDate } from '#lib/dates.js';

	let {
		items,
		categoryNames,
		categoryIcons,
		onedit
	}: {
		items: Transaction[];
		categoryNames: Map<number, string>;
		categoryIcons?: Map<number, CategoryIcon | null>;
		onedit: (transaction: Transaction) => void;
	} = $props();
</script>

<Table.Root>
	<Table.Header>
		<Table.Row class="hover:bg-transparent">
			<Table.Head>Дата</Table.Head>
			<Table.Head>Категория</Table.Head>
			<Table.Head>Комментарий</Table.Head>
			<Table.Head class="text-right">Сумма</Table.Head>
		</Table.Row>
	</Table.Header>
	<Table.Body>
		{#each items as t (t.id)}
			<Table.Row
				role="button"
				tabindex={0}
				onclick={() => onedit(t)}
				onkeydown={(e) => {
					if (e.key === 'Enter' || e.key === ' ') {
						e.preventDefault();
						onedit(t);
					}
				}}
				class="cursor-pointer motion-safe:animate-in motion-safe:fade-in"
			>
				<Table.Cell class="whitespace-nowrap">
					{formatDate(t.date)}
				</Table.Cell>
				<Table.Cell class="font-medium">
					<div class="flex items-center gap-2">
						<CategoryIconBadge icon={categoryIcons?.get(t.category_id) ?? null} size="sm" />
						<span class="truncate">{categoryNames.get(t.category_id) ?? '—'}</span>
					</div>
				</Table.Cell>
				<Table.Cell class="max-w-xs truncate text-muted-foreground">
					{t.comment ?? ''}
				</Table.Cell>
				<Table.Cell class="text-right font-semibold whitespace-nowrap tabular-nums">
					{#if t.type === 'expense'}
						<span class="text-destructive">−{formatMoney(t.amount)}</span>
					{:else}
						<span class="text-success">+{formatMoney(t.amount)}</span>
					{/if}
				</Table.Cell>
			</Table.Row>
		{/each}
	</Table.Body>
</Table.Root>
