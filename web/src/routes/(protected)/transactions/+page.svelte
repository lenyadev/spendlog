<script lang="ts">
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { ChevronLeft, ChevronRight, Plus, ReceiptText, SearchX, Trash2 } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import ConfirmDialog from '#components/ConfirmDialog.svelte';
	import TransactionForm from '#components/TransactionForm.svelte';
	import TransactionFiltersBar from '#components/TransactionFiltersBar.svelte';
	import TransactionListItem from '#components/TransactionListItem.svelte';
	import TransactionsTable from '#components/TransactionsTable.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import * as Dialog from '#lib/components/ui/dialog/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import {
		listTransactions,
		createTransaction,
		updateTransaction,
		deleteTransaction,
		type Transaction,
		type TransactionFilters,
		type TransactionInput
	} from '#lib/api/transactions.js';
	import { listCategories, type Category } from '#lib/api/categories.js';
	import { ApiError } from '#lib/api/errors.js';
	import { dayStartToApi, dayEndToApi } from '#lib/dates.js';
	import EmptyState from '#components/EmptyState.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PageHeader from '#components/PageHeader.svelte';

	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { resolve } from '$app/paths';
	import { SvelteURLSearchParams } from 'svelte/reactivity';

	const LIMIT = 10;

	const searchParams = $derived(page.url.searchParams);

	function param(key: string): string {
		return searchParams.get(key) ?? '';
	}

	const typeParam = $derived(param('type'));
	const typeFilter = $derived(typeParam === 'expense' || typeParam === 'income' ? typeParam : '');
	const categoryFilter = $derived(param('category_id'));
	const dateFrom = $derived(param('date_from'));
	const dateTo = $derived(param('date_to'));
	const offset = $derived(Number(param('offset')) || 0);
	const hasFilters = $derived(!!(typeFilter || categoryFilter || dateFrom || dateTo));

	const currentFilters = $derived<TransactionFilters>({
		type: typeFilter || undefined,
		category_id: categoryFilter ? Number(categoryFilter) : undefined,
		date_from: dateFrom ? dayStartToApi(dateFrom) : undefined,
		date_to: dateTo ? dayEndToApi(dateTo) : undefined,
		limit: LIMIT,
		offset
	});

	async function setQuery(changes: Record<string, string>, keepOffset = false) {
		const merged = new SvelteURLSearchParams(searchParams.toString());

		for (const [key, value] of Object.entries(changes)) {
			if (value) {
				merged.set(key, value);
			} else {
				merged.delete(key);
			}
		}

		if (!keepOffset) {
			merged.delete('offset');
		}

		const query = merged.toString();
		// eslint-disable-next-line svelte/no-navigation-without-resolve
		await goto(`${resolve('/(protected)/transactions')}${query ? `?${query}` : ''}`, {
			replaceState: true
		});
	}

	async function resetFilters() {
		await goto(resolve('/(protected)/transactions'));
	}

	let items = $state<Transaction[]>([]);
	let total = $state(0);
	let categories = $state<Category[]>([]);
	let loading = $state(true);
	let error = $state('');

	let formOpen = $state(false);
	let editing = $state<Transaction | null>(null);

	let deleteOpen = $state(false);
	let deleting = $state<Transaction | null>(null);
	let deleteError = $state('');
	let removing = $state(false);

	const categoryNames = $derived(new Map(categories.map((c) => [c.id, c.name])));
	const from = $derived(total === 0 ? 0 : offset + 1);
	const to = $derived(offset + items.length);
	const hasPrev = $derived(offset > 0);
	const hasNext = $derived(offset + LIMIT < total);

	let lastRequest = 0;

	async function load(filters: TransactionFilters) {
		const id = ++lastRequest;
		loading = true;
		error = '';
		try {
			const pageData = await listTransactions(filters);
			if (id !== lastRequest) return;
			items = pageData.items;
			total = pageData.total;
		} catch {
			if (id !== lastRequest) return;
			error = 'Не удалось загрузить операции';
		} finally {
			if (id === lastRequest) loading = false;
		}
	}

	$effect(() => {
		void load(currentFilters);
	});

	onMount(async () => {
		try {
			categories = await listCategories();
		} catch {
			// без категорий в списке будут прочерки
		}
	});

	function openCreate() {
		editing = null;
		formOpen = true;
	}

	function startEdit(transaction: Transaction) {
		editing = transaction;
		formOpen = true;
	}

	async function create(input: TransactionInput) {
		await createTransaction(input);
		formOpen = false;
		toast.success('Операция добавлена');
		await load(currentFilters);
	}

	async function update(input: TransactionInput) {
		const target = editing;
		if (!target) return;
		await updateTransaction(target.id, input);
		formOpen = false;
		toast.success('Операция сохранена');
		await load(currentFilters);
	}

	function askDelete(transaction: Transaction) {
		deleting = transaction;
		deleteError = '';
		deleteOpen = true;
	}

	function askDeleteFromEdit() {
		if (!editing) return;
		const target = editing;
		formOpen = false;
		askDelete(target);
	}

	async function confirmDelete() {
		const target = deleting;
		if (!target) return;
		deleteError = '';
		removing = true;
		try {
			try {
				await deleteTransaction(target.id);
			} catch (e) {
				if (!(e instanceof ApiError && e.status === 404)) throw e;
			}
			deleteOpen = false;
			toast.success('Операция удалена');

			if (items.length === 1 && offset > 0) {
				await prev();
			} else {
				await load(currentFilters);
			}
		} catch {
			deleteError = 'Не удалось удалить операцию';
		} finally {
			removing = false;
		}
	}

	async function next() {
		await setQuery({ offset: String(offset + LIMIT) }, true);
	}

	async function prev() {
		const value = Math.max(0, offset - LIMIT);
		await setQuery({ offset: value > 0 ? String(value) : '' }, true);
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
				{typeFilter}
				{categoryFilter}
				{dateFrom}
				{dateTo}
				{categories}
				{hasFilters}
				onchange={setQuery}
				onreset={resetFilters}
			/>

			<Alert message={error} />

			{#if loading}
				<ListSkeleton rows={5} />
			{:else if items.length === 0 && !error}
				{#if hasFilters}
					<EmptyState
						icon={SearchX}
						title="По фильтрам ничего не найдено"
						description="Попробуйте изменить или сбросить фильтры"
					>
						<Button variant="outline" size="sm" onclick={resetFilters}>Сбросить фильтры</Button>
					</EmptyState>
				{:else}
					<EmptyState
						icon={ReceiptText}
						title="Операций пока нет"
						description="Добавьте первую, чтобы начать вести учёт"
					>
						<Button size="sm" onclick={openCreate}>Добавить операцию</Button>
					</EmptyState>
				{/if}
			{:else if items.length > 0}
				<!-- Мобильный единый список с тонкими разделителями -->
				<div class="divide-border divide-y md:hidden">
					{#each items as t (t.id)}
						<TransactionListItem
							transaction={t}
							categoryName={categoryNames.get(t.category_id)}
							onclick={startEdit}
						/>
					{/each}
				</div>

				<!-- Десктопная таблица -->
				<div class="hidden md:block">
					<TransactionsTable {items} {categoryNames} onedit={startEdit} />
				</div>
			{/if}

			{#if total > 0 && !error}
				<div class="flex items-center justify-between pt-1">
					<span class="text-muted-foreground text-sm">
						{from}–{to} из {total}
					</span>
					<div class="flex gap-2">
						<Button variant="outline" size="sm" onclick={prev} disabled={!hasPrev || loading}>
							<ChevronLeft class="size-4" />
							Назад
						</Button>
						<Button variant="outline" size="sm" onclick={next} disabled={!hasNext || loading}>
							Вперёд
							<ChevronRight class="size-4" />
						</Button>
					</div>
				</div>
			{/if}
		</Card.Content>
	</Card.Root>
</div>

<Dialog.Root bind:open={formOpen}>
	<Dialog.Content
		class="max-h-[92dvh] overflow-y-auto max-sm:top-auto max-sm:bottom-0 max-sm:max-w-full max-sm:translate-y-0 max-sm:rounded-t-2xl max-sm:rounded-b-none max-sm:pb-[calc(1.25rem+env(safe-area-inset-bottom))] sm:max-w-lg"
	>
		<!-- Визуальная «пилюля» для мобильной шторки -->
		<div class="bg-muted mx-auto -mt-2 mb-1 h-1 w-10 rounded-full sm:hidden"></div>

		<Dialog.Header class="text-left">
			<Dialog.Title>
				{editing ? 'Редактирование операции' : 'Новая операция'}
			</Dialog.Title>
		</Dialog.Header>

		<TransactionForm
			{categories}
			initial={editing ?? undefined}
			submitLabel={editing ? 'Сохранить' : 'Добавить'}
			onsubmit={editing ? update : create}
			oncancel={() => (formOpen = false)}
		/>

		{#if editing}
			<div class="border-t pt-3">
				<Button
					variant="ghost"
					size="sm"
					class="text-destructive hover:text-destructive hover:bg-destructive/10 w-full justify-center gap-2"
					onclick={askDeleteFromEdit}
				>
					<Trash2 class="size-4" />
					Удалить операцию
				</Button>
			</div>
		{/if}
	</Dialog.Content>
</Dialog.Root>

<ConfirmDialog
	bind:open={deleteOpen}
	title="Удалить операцию?"
	description="Это действие нельзя отменить."
	busy={removing}
	error={deleteError}
	onconfirm={confirmDelete}
/>
