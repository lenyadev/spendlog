<script lang="ts">
	import { onMount, untrack } from 'svelte';
	import Alert from './Alert.svelte';
	import FieldError from './FieldError.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { Label } from '#lib/components/ui/label/index.js';
	import * as Select from '#lib/components/ui/select/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import type { Category } from '#lib/api/categories.js';
	import type { Transaction, TransactionInput, TransactionType } from '#lib/api/transactions.js';
	import { normalizeAmount, NBSP, CURRENCY_SYMBOL } from '#lib/money.js';
	import { fromApiDate, nowLocalInput, toApiDate } from '#lib/dates.js';
	import { readLastCategory, saveLastCategory } from '#lib/lastCategory.js';
	import { resolve } from '$app/paths';
	import DatePicker from './DatePicker.svelte';

	type Props = {
		categories: Category[];
		initial?: Transaction;
		submitLabel?: string;
		onsubmit: (input: TransactionInput) => Promise<void>;
		oncancel?: () => void;
	};

	let { categories, initial, submitLabel = 'Сохранить', onsubmit, oncancel }: Props = $props();

	function initialCategory(): string {
		const saved = readLastCategory();
		return categories.some((c) => String(c.id) === saved) ? saved : '';
	}

	const start = untrack(() => initial);

	let type = $state<TransactionType>(start?.type ?? 'expense');
	let amount = $state(start?.amount ?? '');
	let date = $state(start ? fromApiDate(start.date) : nowLocalInput());
	let categoryId = $state(start ? String(start.category_id) : untrack(initialCategory));
	let comment = $state(start?.comment ?? '');

	let fieldErrors = $state<Record<string, string>>({});
	let formError = $state('');
	let busy = $state(false);

	const selectedCategoryLabel = $derived(
		categories.find((c) => String(c.id) === categoryId)?.name ?? 'Выберите...'
	);

	let amountInput = $state<HTMLInputElement | null>(null);
	onMount(() => {
		if (window.innerWidth >= 640) {
			amountInput?.focus();
		}
	});

	async function handleSubmit(event: SubmitEvent) {
		event.preventDefault();
		formError = '';

		const normalized = normalizeAmount(amount);
		const errors: Record<string, string> = {};
		if (normalized === null) {
			errors.amount = 'Введите сумму, например 150 или 150,50';
		}
		if (!date) errors.date = 'Укажите дату и время';
		if (!categoryId) errors.category_id = 'Выберите категорию';

		if (normalized === null || Object.keys(errors).length > 0) {
			fieldErrors = errors;
			return;
		}
		fieldErrors = {};

		busy = true;
		try {
			await onsubmit({
				type,
				amount: normalized,
				date: toApiDate(date),
				category_id: Number(categoryId),
				comment: comment.trim() || null
			});
			if (!start) saveLastCategory(categoryId);
		} catch (e) {
			if (e instanceof ValidationError) {
				fieldErrors = e.fields;
			} else if (e instanceof ApiError) {
				formError = e.message;
			} else {
				formError = 'Бэкенд недоступен';
			}
		} finally {
			busy = false;
		}
	}
</script>

<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
<form
	class="grid gap-4"
	onsubmit={handleSubmit}
	onkeydown={(e) => e.key === 'Escape' && oncancel?.()}
>
	<Alert message={formError} />

	{#if categories.length === 0}
		<p class="text-muted-foreground text-sm">
			Сначала создайте категорию на странице
			<a href={resolve('/(protected)/categories')} class="text-primary hover:underline">
				Категории
			</a>.
		</p>
	{/if}

	<!-- Единый сегментный переключатель Расход / Доход -->
	<div
		class="bg-muted border-border/80 relative grid grid-cols-2 rounded-xl border p-1 select-none"
		role="group"
		aria-label="Тип операции"
	>
		<!-- Плавающий ползунок -->
		<div
			aria-hidden="true"
			class="bg-background border-border pointer-events-none absolute inset-y-1 left-1 w-[calc(50%-0.25rem)] rounded-lg border shadow-sm transition-transform duration-300 ease-[cubic-bezier(0.32,0.72,0,1)] {type ===
			'income'
				? 'translate-x-full'
				: 'translate-x-0'}"
		></div>

		<button
			type="button"
			aria-pressed={type === 'expense'}
			onclick={() => (type = 'expense')}
			class="relative z-10 cursor-pointer rounded-lg py-2 text-sm font-medium transition-colors duration-200 {type ===
			'expense'
				? 'text-destructive'
				: 'text-muted-foreground hover:text-foreground'}"
		>
			Расход
		</button>
		<button
			type="button"
			aria-pressed={type === 'income'}
			onclick={() => (type = 'income')}
			class="relative z-10 cursor-pointer rounded-lg py-2 text-sm font-medium transition-colors duration-200 {type ===
			'income'
				? 'text-success'
				: 'text-muted-foreground hover:text-foreground'}"
		>
			Доход
		</button>
	</div>
	<FieldError id="tx-type-error" message={fieldErrors.type} />

	<div class="grid gap-4 sm:grid-cols-2">
		<div class="grid gap-1.5">
			<Label for="tx-amount">Сумма,{NBSP}{CURRENCY_SYMBOL}</Label>
			<Input
				id="tx-amount"
				class="h-11 text-lg font-semibold tabular-nums"
				inputmode="decimal"
				placeholder="0,00"
				autocomplete="off"
				aria-invalid={!!fieldErrors.amount}
				aria-describedby={fieldErrors.amount ? 'tx-amount-error' : undefined}
				bind:ref={amountInput}
				bind:value={amount}
			/>
			<FieldError id="tx-amount-error" message={fieldErrors.amount} />
		</div>

		<div class="grid gap-1.5">
			<Label for="tx-category">Категория</Label>
			<Select.Root type="single" bind:value={categoryId}>
				<Select.Trigger
					id="tx-category"
					class="w-full text-base data-[size=default]:h-11 sm:text-sm {categoryId
						? 'text-foreground'
						: 'text-muted-foreground'}"
					aria-invalid={!!fieldErrors.category_id}
					aria-describedby={fieldErrors.category_id ? 'tx-category-error' : undefined}
				>
					{selectedCategoryLabel}
				</Select.Trigger>
				<Select.Content>
					{#each categories as c (c.id)}
						<Select.Item value={String(c.id)} label={c.name}>
							{c.name}
						</Select.Item>
					{/each}
				</Select.Content>
			</Select.Root>
			<FieldError id="tx-category-error" message={fieldErrors.category_id} />
		</div>
	</div>

	<div class="grid gap-1.5">
		<Label for="tx-date">Дата и время</Label>
		<DatePicker
			id="tx-date"
			withTime
			class="h-11 text-base sm:text-sm"
			ariaInvalid={!!fieldErrors.date}
			ariaDescribedby={fieldErrors.date ? 'tx-date-error' : undefined}
			bind:value={date}
		/>
		<FieldError id="tx-date-error" message={fieldErrors.date} />
	</div>

	<div class="grid gap-1.5">
		<Label for="tx-comment">Комментарий</Label>
		<Input
			id="tx-comment"
			class="h-11 text-base sm:text-sm"
			placeholder="Необязательно"
			autocomplete="off"
			aria-invalid={!!fieldErrors.comment}
			aria-describedby={fieldErrors.comment ? 'tx-comment-error' : undefined}
			bind:value={comment}
		/>
		<FieldError id="tx-comment-error" message={fieldErrors.comment} />
	</div>

	<div class="flex gap-2 pt-1">
		{#if oncancel}
			<Button type="button" variant="outline" class="h-11 flex-1 sm:flex-none" onclick={oncancel}>
				Отмена
			</Button>
		{/if}
		<Button
			type="submit"
			class="h-11 flex-1 sm:flex-none sm:px-6"
			disabled={busy || categories.length === 0}
		>
			{busy ? 'Сохранение...' : submitLabel}
		</Button>
	</div>
</form>
