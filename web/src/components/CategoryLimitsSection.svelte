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
	import type {
		BudgetLimitInput,
		BudgetLimitItem,
		CustomBudgetInput,
		LimitPeriodType
	} from '#lib/api/budgets.js';
	import type { Category } from '#lib/api/categories.js';
	import { normalizeAmount } from '#lib/money.js';
	import { monthEndDate, todayDate } from '#lib/dates.js';

	type Props = {
		items: BudgetLimitItem[];
		flexibleItems: BudgetLimitItem[];
		categories: Category[];
		availableCategories: Category[];
		onsave: (categoryId: number, input: BudgetLimitInput) => Promise<void>;
		oncreatecustom: (input: CustomBudgetInput) => Promise<void>;
		onaskdelete: (item: BudgetLimitItem) => void;
	};
	let {
		items,
		flexibleItems,
		categories,
		availableCategories,
		onsave,
		oncreatecustom,
		onaskdelete
	}: Props = $props();

	let adding = $state(false);
	let periodType = $state<LimitPeriodType>('month');
	let selectedId = $state('');
	let amount = $state('');
	let startDate = $state(todayDate());
	let endDate = $state(monthEndDate());
	let rollover = $state(false);
	let fieldError = $state('');
	let formError = $state('');
	let busy = $state(false);
	let editingId = $state<number | null>(null);

	const groupById = $derived(new Map(categories.map((c) => [c.id, c.group])));
	const selectableCategories = $derived(periodType === 'month' ? availableCategories : categories);
	const allItems = $derived([...items, ...flexibleItems]);

	function startAdding() {
		editingId = null;
		periodType = 'month';
		selectedId = availableCategories[0]
			? String(availableCategories[0].id)
			: categories[0]
				? String(categories[0].id)
				: '';
		if (!availableCategories[0] && categories[0]) {
			periodType = 'week';
		}
		amount = '';
		startDate = todayDate();
		endDate = monthEndDate();
		rollover = false;
		fieldError = '';
		formError = '';
		adding = true;
	}

	function handlePeriodChange(next: LimitPeriodType) {
		periodType = next;
		fieldError = '';
		if (next === 'month' && availableCategories.length > 0) {
			if (!availableCategories.some((c) => String(c.id) === selectedId)) {
				selectedId = String(availableCategories[0].id);
			}
		} else if (next !== 'month' && !selectedId && categories.length > 0) {
			selectedId = String(categories[0].id);
		}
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
		if (periodType === 'custom' && (!startDate || !endDate || startDate > endDate)) {
			fieldError = 'Дата начала должна быть не позже даты окончания';
			return;
		}
		fieldError = '';

		busy = true;
		try {
			if (periodType === 'custom') {
				await oncreatecustom({
					category_id: Number(selectedId),
					amount: normalized,
					start_date: startDate,
					end_date: endDate
				});
			} else {
				await onsave(Number(selectedId), {
					amount: normalized,
					period_type: periodType,
					rollover
				});
			}
			adding = false;
		} catch (e) {
			if (e instanceof ValidationError) {
				fieldError = e.fields.amount ?? 'Некорректные данные';
			} else if (e instanceof ApiError) {
				formError = e.message;
			} else {
				formError = 'Бэкенд недоступен';
			}
		} finally {
			busy = false;
		}
	}

	async function handleRowSave(
		item: BudgetLimitItem,
		categoryId: number,
		normalized: string,
		nextRollover: boolean
	) {
		await onsave(categoryId, {
			amount: normalized,
			period_type: item.period_type,
			rollover: nextRollover
		});
		editingId = null;
	}
</script>

<Card.Root>
	<Card.Header class="flex flex-row items-center justify-between gap-3">
		<Card.Title class="text-base sm:text-lg">По категориям и периодам</Card.Title>

		{#if categories.length > 0 && !adding}
			<Button size="sm" variant="secondary" class="gap-1.5" onclick={startAdding}>
				<Plus class="size-4" />
				Добавить
			</Button>
		{/if}
	</Card.Header>

	<Card.Content class="grid gap-4">
		{#if adding}
			<form
				class="grid gap-3.5 rounded-lg border bg-muted/30 p-3.5"
				onsubmit={handleAddSubmit}
				transition:slide={{ duration: 220, easing: cubicOut }}
			>
				<Alert message={formError} />

				<div class="grid gap-1.5">
					<Label>Период лимита</Label>
					<div class="inline-flex w-fit rounded-lg border border-border bg-muted p-1">
						{#each [['month', 'Месяц'], ['week', 'Неделя'], ['custom', 'Произвольный']] as [val, label] (val)}
							<button
								type="button"
								onclick={() => handlePeriodChange(val as LimitPeriodType)}
								class="rounded-md px-3 py-1 text-xs font-medium transition-colors {periodType ===
								val
									? 'bg-background text-foreground shadow-xs'
									: 'text-muted-foreground hover:text-foreground'}"
							>
								{label}
							</button>
						{/each}
					</div>
				</div>

				<div class="grid gap-3 sm:grid-cols-2">
					<div class="grid gap-1.5">
						<Label for="budget-category">Категория</Label>
						<CategorySelect
							id="budget-category"
							categories={selectableCategories}
							bind:value={selectedId}
							ariaInvalid={!!fieldError && !selectedId}
						/>
					</div>

					<div class="grid gap-1.5">
						<Label for="budget-category-amount">Сумма лимита</Label>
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

				{#if periodType === 'custom'}
					<div class="grid gap-3 sm:grid-cols-2">
						<div class="grid gap-1.5">
							<Label for="budget-start-date">Дата начала</Label>
							<Input id="budget-start-date" type="date" bind:value={startDate} />
						</div>
						<div class="grid gap-1.5">
							<Label for="budget-end-date">Дата окончания</Label>
							<Input id="budget-end-date" type="date" bind:value={endDate} />
						</div>
					</div>
				{:else}
					<label class="flex cursor-pointer items-center gap-2 text-xs select-none sm:text-sm">
						<input
							type="checkbox"
							bind:checked={rollover}
							class="size-4 rounded border-border accent-primary"
						/>
						<span class="text-muted-foreground">Переносить неиспользованный остаток</span>
					</label>
				{/if}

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

		{#if allItems.length === 0 && !adding}
			<EmptyState
				icon={Wallet}
				title="По категориям пока пусто"
				description="Задайте ограничение на месяц, неделю или произвольный отрезок дат."
			/>
		{:else if allItems.length > 0}
			<div class="divide-y divide-border/60">
				{#each allItems as item (item.id)}
					<CategoryLimitRow
						{item}
						group={item.category_id !== null ? groupById.get(item.category_id) : null}
						editing={editingId === item.id}
						onedit={() => {
							adding = false;
							editingId = item.id;
						}}
						oncancel={() => (editingId = null)}
						onsave={(catId, amt, roll) => handleRowSave(item, catId, amt, roll)}
						ondelete={() => onaskdelete(item)}
					/>
				{/each}
			</div>
		{/if}
	</Card.Content>
</Card.Root>
