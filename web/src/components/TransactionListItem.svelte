<script lang="ts">
	import { ArrowDownLeft, ArrowUpRight } from '@lucide/svelte';
	import type { Transaction } from '#lib/api/transactions.js';
	import { formatMoney } from '#lib/money.js';
	import { formatDate } from '#lib/dates.js';

	let {
		transaction,
		categoryName = '—',
		showIcon = true,
		onclick
	}: {
		transaction: Transaction;
		categoryName?: string;
		showIcon?: boolean;
		onclick?: (transaction: Transaction) => void;
	} = $props();

	const isExpense = $derived(transaction.type === 'expense');
</script>

{#snippet content()}
	<div class="flex min-w-0 flex-1 items-center gap-3">
		{#if showIcon}
			<div
				class="flex size-9 shrink-0 items-center justify-center rounded-full {isExpense
					? 'bg-destructive/10 text-destructive'
					: 'bg-success/10 text-success'}"
			>
				{#if isExpense}
					<ArrowUpRight class="size-4" aria-hidden="true" />
				{:else}
					<ArrowDownLeft class="size-4" aria-hidden="true" />
				{/if}
			</div>
		{/if}

		<!-- Левая текстовая часть -->
		<div class="min-w-0 flex-1">
			<div class="truncate text-sm font-medium">
				{categoryName}
			</div>

			<div class="text-muted-foreground mt-0.5 flex h-4 items-center gap-1.5 text-xs">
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
		class="hover:bg-muted/50 active:bg-muted -mx-2 flex w-[calc(100%+1rem)] items-center justify-between gap-3 rounded-lg px-2 py-3 text-left transition-colors"
	>
		{@render content()}
	</button>
{:else}
	<div class="flex items-center justify-between gap-3 py-3">
		{@render content()}
	</div>
{/if}
