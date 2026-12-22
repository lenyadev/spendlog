<script lang="ts">
	import { Pencil, Trash } from '@lucide/svelte';
	import { slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import Alert from './Alert.svelte';
	import FieldError from './FieldError.svelte';
	import GroupDot from './GroupDot.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import { ApiError, ValidationError } from '#lib/api/errors.js';
	import type { BudgetLimitItem } from '#lib/api/budgets.js';
	import type { CategoryGroup } from '#lib/api/categories.js';
	import { formatMoney, normalizeAmount, toCents } from '#lib/money.js';

	type Props = {
		item: BudgetLimitItem;
		group?: CategoryGroup | null;
		editing: boolean;
		onedit: () => void;
		oncancel: () => void;
		onsave: (categoryId: number, amount: string, rollover: boolean) => Promise<void>;
		ondelete: () => void;
	};
	let { item, group = null, editing, onedit, oncancel, onsave, ondelete }: Props = $props();

	let amount = $state('');
	let rollover = $state(false);
	let fieldError = $state('');
	let formError = $state('');
	let busy = $state(false);

	$effect(() => {
		if (editing) {
			amount = item.limit;
			rollover = item.rollover;
			fieldError = '';
			formError = '';
		}
	});

	const hasCarryover = $derived(toCents(item.carryover) > 0n);
	const overspent = $derived(item.remaining.startsWith('-'));
	const percent = $derived(Number(item.percent_used));
	const barWidth = $derived(Math.min(100, Math.max(0, percent)));
	const status = $derived<'ok' | 'warn' | 'over'>(
		overspent ? 'over' : percent >= 80 ? 'warn' : 'ok'
	);

	const periodBadge = $derived.by(() => {
		if (item.period_type === 'week') return 'Неделя';
		if (item.period_type === 'custom' && item.start_date && item.end_date) {
			const fmt = (iso: string) =>
				new Date(`${iso}T00:00`).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' });
			return `${fmt(item.start_date)} — ${fmt(item.end_date)}`;
		}
		return null;
	});

	const barColor = { ok: 'bg-primary', warn: 'bg-warning', over: 'bg-destructive' };
	const remainingColor = {
		ok: 'text-muted-foreground',
		warn: 'text-warning',
		over: 'text-destructive'
	};

	async function handleSubmit(event: SubmitEvent) {
		event.preventDefault();
		if (item.category_id === null) return;
		formError = '';

		const normalized = normalizeAmount(amount);
		if (normalized === null) {
			fieldError = 'Введите сумму, например 15000 или 15000,50';
			return;
		}
		fieldError = '';

		busy = true;
		try {
			await onsave(item.category_id, normalized, rollover);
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
</script>

<div class="grid gap-2.5 py-3.5 first:pt-0 last:pb-0">
	<div class="flex items-start justify-between gap-3">
		<div class="min-w-0">
			<div class="flex flex-wrap items-center gap-2">
				<p class="flex items-center gap-2 truncate font-medium">
					<GroupDot {group} />
					<span class="truncate">{item.category_name ?? 'Общий лимит'}</span>
				</p>
				{#if periodBadge}
					<span class="rounded-md bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground">
						{periodBadge}
					</span>
				{/if}
				{#if item.rollover}
					<span class="rounded-md bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary">
						Перенос
					</span>
				{/if}
			</div>
			<p class="mt-0.5 text-xs text-muted-foreground tabular-nums sm:text-sm">
				{formatMoney(item.spent)} из {formatMoney(item.effective_limit)}
				{#if hasCarryover}
					<span class="text-success"> (+{formatMoney(item.carryover)} перенос)</span>
				{/if}
			</p>
		</div>

		<div class="flex shrink-0 items-center gap-1">
			<span class="mr-1.5 text-xs font-medium tabular-nums sm:text-sm {remainingColor[status]}">
				{#if status === 'over'}
					+{formatMoney(item.remaining.slice(1))} сверх
				{:else}
					осталось {formatMoney(item.remaining)}
				{/if}
			</span>

			{#if !editing && item.category_id !== null && item.period_type !== 'custom'}
				<Button
					type="button"
					variant="ghost"
					size="icon"
					class="size-8"
					aria-label="Изменить лимит категории"
					onclick={onedit}
				>
					<Pencil class="size-3.5" />
				</Button>
			{/if}

			{#if !editing}
				<Button
					type="button"
					variant="ghost"
					size="icon"
					class="size-8 text-destructive hover:bg-destructive/10 hover:text-destructive"
					aria-label="Удалить лимит"
					onclick={ondelete}
				>
					<Trash class="size-3.5" />
				</Button>
			{/if}
		</div>
	</div>

	<div
		class="h-2 w-full overflow-hidden rounded-full bg-muted"
		role="progressbar"
		aria-valuemin="0"
		aria-valuemax="100"
		aria-valuenow={Math.round(barWidth)}
		aria-label={`Использовано от лимита ${item.category_name ?? ''}`}
	>
		<div
			class="bar-grow h-full rounded-full transition-all {barColor[status]}"
			style="width: {barWidth}%"
		></div>
	</div>

	{#if editing}
		<form
			class="mt-1 grid gap-2.5 rounded-lg border bg-muted/30 p-3"
			onsubmit={handleSubmit}
			transition:slide={{ duration: 200, easing: cubicOut }}
		>
			<Alert message={formError} />
			<div class="flex flex-wrap items-center gap-2">
				<Input
					class="min-w-0 flex-1 sm:max-w-xs"
					inputmode="decimal"
					placeholder="0,00"
					autocomplete="off"
					aria-invalid={!!fieldError}
					bind:value={amount}
				/>
				<Button type="submit" size="sm" disabled={busy}>
					{busy ? 'Сохранение...' : 'Сохранить'}
				</Button>
				<Button type="button" size="sm" variant="ghost" onclick={oncancel}>Отмена</Button>
			</div>

			{#if item.period_type !== 'custom'}
				<label class="flex cursor-pointer items-center gap-2 text-xs select-none sm:text-sm">
					<input
						type="checkbox"
						bind:checked={rollover}
						class="size-4 rounded border-border accent-primary"
					/>
					<span class="text-muted-foreground">Переносить остаток на следующий период</span>
				</label>
			{/if}

			<FieldError id={`budget-edit-error-${item.category_id}`} message={fieldError} />
		</form>
	{/if}
</div>
