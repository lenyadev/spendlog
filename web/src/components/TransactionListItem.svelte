<script lang="ts">
	import CategoryIconBadge from './CategoryIconBadge.svelte';
	import type { CategoryIcon } from '#lib/api/categories.js';
	import type { Transaction } from '#lib/api/transactions.js';
	import { formatMoney } from '#lib/money.js';
	import { formatDate } from '#lib/dates.js';

	let {
		transaction,
		categoryName = '—',
		categoryIcon = null,
		showIcon = true,
		onclick
	}: {
		transaction: Transaction;
		categoryName?: string;
		categoryIcon?: CategoryIcon | null;
		showIcon?: boolean;
		onclick?: (transaction: Transaction) => void;
	} = $props();

	const isExpense = $derived(transaction.type === 'expense');
</script>

{#snippet content()}
	<div class="flex min-w-0 flex-1 items-center gap-3">
		{#if showIcon}
			<CategoryIconBadge icon={categoryIcon} size="md" />
		{/if}

		<!-- Левая текстовая часть -->
		<div class="min-w-0 flex-1">
			<div class="truncate text-sm font-medium">
				{categoryName}
			</div>

			<div class="mt-0.5 flex h-4 items-center gap-1.5 text-xs text-muted-foreground">
				{#if transaction.comment}
					<span class="truncate">{transaction.comment}</span>
					<span class="shrink-0">•</span>
				{/if}
				<span class="shrink-0">{formatDate(transaction.date)}</span>
			</div>
		</div>
	</div>

	<!-- Правая часть: сумма -->
	<div
		class="shrink-0 text-right text-sm font-semibold whitespace-nowrap tabular-nums {isExpense
			? 'text-destructive'
			: 'text-success'}"
	>
		{isExpense ? '−' : '+'}{formatMoney(transaction.amount)}
	</div>
{/snippet}

{#if onclick}
	<button
		type="button"
		onclick={() => onclick(transaction)}
		class="-mx-2 flex w-[calc(100%+1rem)] items-center justify-between gap-3 rounded-lg px-2 py-3 text-left transition-colors hover:bg-muted/50 active:bg-muted"
	>
		{@render content()}
	</button>
{:else}
	<div class="flex items-center justify-between gap-3 py-3">
		{@render content()}
	</div>
{/if}
