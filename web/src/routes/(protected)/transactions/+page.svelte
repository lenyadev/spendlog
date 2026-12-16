<script lang="ts">
	import { onMount } from 'svelte';
	import { ChevronLeft, ChevronRight, Plus, ReceiptText, SearchX } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import TransactionFiltersBar from '#components/TransactionFiltersBar.svelte';
	import TransactionListItem from '#components/TransactionListItem.svelte';
	import TransactionsTable from '#components/TransactionsTable.svelte';
	import TransactionFormDialog from '#components/TransactionFormDialog.svelte';
	import TransactionDeleteDialog from '#components/TransactionDeleteDialog.svelte';
	import EmptyState from '#components/EmptyState.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import type { Transaction, TransactionInput } from '#lib/api/transactions.js';
	import { TransactionsState } from '#lib/state/transactions.svelte.js';
	import {
		TX_PAGE_LIMIT,
		parseTransactionQuery,
		buildTransactionQuery
	} from '#lib/transactionQuery.js';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { resolve } from '$app/paths';

	const tx = new TransactionsState();
	const query = $derived(parseTransactionQuery(page.url.searchParams));

	let formOpen = $state(false);
	let editing = $state<Transaction | null>(null);
	let deleteOpen = $state(false);
	let deleting = $state<Transaction | null>(null);

	const from = $derived(tx.total === 0 ? 0 : query.offset + 1);
	const to = $derived(query.offset + tx.items.length);
	const hasPrev = $derived(query.offset > 0);
	const hasNext = $derived(query.offset + TX_PAGE_LIMIT < tx.total);

	$effect(() => {
		void tx.load(query.filters);
	});

	onMount(() => {
		void tx.loadCategories();
	});

	async function setQuery(changes: Record<string, string>, keepOffset = false) {
		const search = buildTransactionQuery(page.url.searchParams, changes, keepOffset);
		// eslint-disable-next-line svelte/no-navigation-without-resolve
		await goto(`${resolve('/(protected)/transactions')}${search}`, { replaceState: true });
	}

	const resetFilters = () => goto(resolve('/(protected)/transactions'));
	const next = () => setQuery({ offset: String(query.offset + TX_PAGE_LIMIT) }, true);
	const prev = () => {
		const val = Math.max(0, query.offset - TX_PAGE_LIMIT);
		return setQuery({ offset: val > 0 ? String(val) : '' }, true);
	};

	function openCreate() {
		editing = null;
		formOpen = true;
	}

	function startEdit(transaction: Transaction) {
		editing = transaction;
		formOpen = true;
	}

	function askDelete(transaction: Transaction) {
		deleting = transaction;
		deleteOpen = true;
	}

	async function handleSave(input: TransactionInput, editingId?: number) {
		if (editingId) {
			await tx.update(editingId, input, query.filters);
		} else {
			await tx.create(input, query.filters);
		}
	}
</script>

<svelte:head>
	<title>Операции · Spendlog</title>
</svelte:head>

<div class="grid gap-4 md:gap-6">
	<PageHeader title="Операции" subtitle="Ваши доходы и расходы">
		{#snippet actions()}
			<Button onclick={openCreate}>
				<Plus class="size-4" aria-hidden="true" />
				Добавить<span class="hidden sm:inline">операцию</span>
			</Button>
		{/snippet}
	</PageHeader>

	<Card.Root>
		<Card.Content class="grid gap-4">
			<TransactionFiltersBar
				typeFilter={query.typeFilter}
				groupFilter={query.groupFilter}
				categoryFilter={query.categoryFilter}
				dateFrom={query.dateFrom}
				dateTo={query.dateTo}
				categories={tx.categories}
				hasFilters={query.hasFilters}
				onchange={setQuery}
				onreset={resetFilters}
			/>

			<Alert message={tx.error} />

			{#if tx.loading}
				<ListSkeleton rows={5} />
			{:else if tx.items.length === 0 && !tx.error}
				{#if query.hasFilters}
					<EmptyState
						icon={SearchX}
						title="По фильтрам ничего не найдено"
						description="Попробуйте изменить или сбросить фильтры"
					>
						<Button variant="outline" size="sm" onclick={resetFilters}>Сбросить фильтры</Button>
					</EmptyState>
				{:else}
					<EmptyState icon={ReceiptText} title="Операций пока нет" description="Добавьте первую">
						<Button size="sm" onclick={openCreate}>Добавить операцию</Button>
					</EmptyState>
				{/if}
			{:else if tx.items.length > 0}
				<div class="divide-y divide-border md:hidden">
					{#each tx.items as t (t.id)}
						<TransactionListItem
							transaction={t}
							categoryName={tx.categoryNames.get(t.category_id)}
							categoryIcon={tx.categoryIcons.get(t.category_id) ?? null}
							onclick={startEdit}
						/>
					{/each}
				</div>

				<div class="hidden md:block">
					<TransactionsTable
						items={tx.items}
						categoryNames={tx.categoryNames}
						categoryIcons={tx.categoryIcons}
						onedit={startEdit}
					/>
				</div>
			{/if}

			{#if tx.total > 0 && !tx.error}
				<div class="flex items-center justify-between pt-1">
					<span class="text-sm text-muted-foreground">{from}–{to} из {tx.total}</span>
					<div class="flex gap-2">
						<Button variant="outline" size="sm" onclick={prev} disabled={!hasPrev || tx.loading}>
							<ChevronLeft class="size-4" />
							Назад
						</Button>
						<Button variant="outline" size="sm" onclick={next} disabled={!hasNext || tx.loading}>
							Вперёд
							<ChevronRight class="size-4" />
						</Button>
					</div>
				</div>
			{/if}
		</Card.Content>
	</Card.Root>
</div>

<TransactionFormDialog
	bind:open={formOpen}
	transaction={editing}
	categories={tx.categories}
	onsave={handleSave}
	onrequestdelete={askDelete}
/>

<TransactionDeleteDialog
	bind:open={deleteOpen}
	transaction={deleting}
	onconfirm={(id) => tx.remove(id, query.filters, prev)}
/>
