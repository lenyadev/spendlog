<script lang="ts">
	import { Plus, Wallet } from '@lucide/svelte';
	import { slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import Alert from './Alert.svelte';
	import CategoryLimitRow from './CategoryLimitRow.svelte';
	import CategorySelect from './CategorySelect.svelte';
	import EmptyState from './EmptyState.svelte';
	import FieldError from './FieldError.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { Label } from '#lib/components/ui/label/index.js';
	import * as Card from '#lib/components/ui/card/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import type { BudgetLimitItem } from '#lib/api/budgets.js';
	import type { Category } from '#lib/api/categories.js';
	import { normalizeAmount } from '#lib/money.js';

	type Props = {
		items: BudgetLimitItem[];
		categories: Category[];
		availableCategories: Category[];
		onsave: (categoryId: number, amount: string) => Promise<void>;
		onaskdelete: (item: BudgetLimitItem) => void;
	};
	let { items, categories, availableCategories, onsave, onaskdelete }: Props = $props();

	let adding = $state(false);
	let selectedId = $state('');
	let amount = $state('');
	let fieldError = $state('');
	let formError = $state('');
	let busy = $state(false);
	let editingCategoryId = $state<number | null>(null);

	const groupById = $derived(new Map(categories.map((c) => [c.id, c.group])));

	function startAdding() {
		editingCategoryId = null;
		selectedId = availableCategories[0] ? String(availableCategories[0].id) : '';
		amount = '';
		fieldError = '';
		formError = '';
		adding = true;
	}

	async function handleAddSubmit(event: SubmitEvent) {
		event.preventDefault();
		formError = '';

		if (!selectedId) {
			fieldError = 'Выберите категорию';
			return;
		}
		const normalized = normalizeAmount(amount);
		if (normalized === null) {
			fieldError = 'Введите сумму, например 15000 или 15000,50';
			return;
		}
		fieldError = '';

		busy = true;
		try {
			await onsave(Number(selectedId), normalized);
			adding = false;
		} catch (e) {
			if (e instanceof ValidationError) {
				fieldError = e.fields.amount ?? 'Некорректная сумма';
			} else if (e instanceof ApiError) {
				formError = e.message;
			} else {
				formError = 'Бэкенд недоступен';
			}
		} finally {
			busy = false;
		}
	}

	async function handleRowSave(categoryId: number, normalized: string) {
		await onsave(categoryId, normalized);
		editingCategoryId = null;
	}
</script>

<Card.Root>
	<Card.Header class="flex flex-row items-center justify-between gap-3">
		<Card.Title class="text-base sm:text-lg">По категориям</Card.Title>

		{#if availableCategories.length > 0 && !adding}
			<Button size="sm" variant="secondary" class="gap-1.5" onclick={startAdding}>
				<Plus class="size-4" />
				Добавить
			</Button>
		{/if}
	</Card.Header>

	<Card.Content class="grid gap-4">
		{#if adding}
			<form
				class="grid gap-3 rounded-lg border bg-muted/30 p-3.5"
				onsubmit={handleAddSubmit}
				transition:slide={{ duration: 220, easing: cubicOut }}
			>
				<Alert message={formError} />

				<div class="grid gap-3 sm:grid-cols-2">
					<div class="grid gap-1.5">
						<Label for="budget-category">Категория</Label>
						<CategorySelect
							id="budget-category"
							categories={availableCategories}
							bind:value={selectedId}
							ariaInvalid={!!fieldError && !selectedId}
						/>
					</div>

					<div class="grid gap-1.5">
						<Label for="budget-category-amount">Сумма на месяц</Label>
						<Input
							id="budget-category-amount"
							inputmode="decimal"
							placeholder="0,00"
							autocomplete="off"
							aria-invalid={!!fieldError && !!selectedId}
							bind:value={amount}
						/>
					</div>
				</div>

				<FieldError id="budget-add-error" message={fieldError} />

				<div class="flex flex-wrap items-center gap-2">
					<Button type="submit" size="sm" disabled={busy}>
						{busy ? 'Сохранение...' : 'Сохранить'}
					</Button>
					<Button type="button" size="sm" variant="ghost" onclick={() => (adding = false)}>
						Отмена
					</Button>
				</div>
			</form>
		{/if}

		{#if items.length === 0 && !adding}
			<EmptyState
				icon={Wallet}
				title="По категориям пока пусто"
				description="Задайте ограничение для отдельной статьи расходов, чтобы следить за ней."
			/>
		{:else if items.length > 0}
			<div class="divide-y divide-border/60">
				{#each items as item (item.id)}
					<CategoryLimitRow
						{item}
						group={item.category_id !== null ? groupById.get(item.category_id) : null}
						editing={editingCategoryId === item.category_id}
						onedit={() => {
							adding = false;
							editingCategoryId = item.category_id;
						}}
						oncancel={() => (editingCategoryId = null)}
						onsave={handleRowSave}
						ondelete={() => onaskdelete(item)}
					/>
				{/each}
			</div>
		{/if}
	</Card.Content>
</Card.Root>
