<script lang="ts">
	import type { Schemas } from '#lib/api/client.js';
	import AmountInput from '#lib/shared/components/AmountInput.svelte';
	import CategorySelect from '#lib/shared/components/CategorySelect.svelte';
	import DateTimePicker from '#lib/shared/components/DateTimePicker.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { Label } from '#lib/shared/ui/label/index.js';
	import * as Dialog from '#lib/shared/ui/dialog/index.js';
	import { Switch } from '#lib/shared/ui/switch/index.ts';

	interface Props {
		categories: Schemas['CategoryRead'][];
		existingCategoryIds: number[];
		editing?: Schemas['BudgetLimitItem'] | null;
		onsaveOverall: (amount: string, rollover: boolean) => Promise<void>;
		onsaveCategory: (categoryId: number, amount: string, rollover: boolean) => Promise<void>;
		onsaveCustom: (payload: {
			category_id: number | null;
			amount: string;
			start_date: string;
			end_date: string;
		}) => Promise<void>;
		onclose: () => void;
	}

	let {
		categories,
		existingCategoryIds,
		editing = null,
		onsaveOverall,
		onsaveCategory,
		onsaveCustom,
		onclose
	}: Props = $props();

	function initialFormState(item: Schemas['BudgetLimitItem'] | null) {
		const today = new Date();
		return {
			scope: item
				? item.period_type === 'custom'
					? ('custom' as const)
					: item.category_id === null
						? ('overall' as const)
						: ('category' as const)
				: ('category' as const),
			categoryId: item?.category_id ? String(item.category_id) : '',
			amount: item ? String(item.limit) : '',
			rollover: item?.rollover ?? false,
			startDate: item?.start_date ? new Date(item.start_date) : today,
			endDate: item?.end_date
				? new Date(item.end_date)
				: new Date(today.getFullYear(), today.getMonth(), today.getDate() + 14)
		};
	}

	const isEdit = $derived(editing !== null);
	// svelte-ignore state_referenced_locally
	const init = initialFormState(editing);

	let scope = $state<'category' | 'overall' | 'custom'>(init.scope);
	let categoryId = $state(init.categoryId);
	let amount = $state(init.amount);
	let rollover = $state(init.rollover);
	let startDate = $state(init.startDate);
	let endDate = $state(init.endDate);

	let error = $state('');
	let pending = $state(false);

	const availableCategories = $derived(
		isEdit || scope === 'custom'
			? categories
			: categories.filter((c) => !existingCategoryIds.includes(c.id))
	);

	function toIsoDate(d: Date): string {
		const y = d.getFullYear();
		const m = String(d.getMonth() + 1).padStart(2, '0');
		const day = String(d.getDate()).padStart(2, '0');
		return `${y}-${m}-${day}`;
	}

	async function submit(e: SubmitEvent) {
		e.preventDefault();
		if (scope === 'category' && !categoryId) {
			error = 'Выберите категорию';
			return;
		}
		if (scope === 'custom' && toIsoDate(endDate) < toIsoDate(startDate)) {
			error = 'Дата окончания не может быть раньше даты начала';
			return;
		}

		pending = true;
		error = '';
		try {
			if (scope === 'overall') {
				await onsaveOverall(amount, rollover);
			} else if (scope === 'category') {
				await onsaveCategory(Number(categoryId), amount, rollover);
			} else {
				await onsaveCustom({
					category_id: categoryId ? Number(categoryId) : null,
					amount,
					start_date: toIsoDate(startDate),
					end_date: toIsoDate(endDate)
				});
			}
			onclose();
		} catch (err) {
			error = err instanceof Error ? err.message : 'Не удалось сохранить лимит';
		} finally {
			pending = false;
		}
	}
</script>

<Dialog.Root open onOpenChange={(open) => !open && onclose()}>
	<Dialog.Content class="max-w-lg rounded-2xl p-6 sm:max-w-lg">
		<Dialog.Header>
			<Dialog.Title class="text-xl font-bold tracking-tight text-foreground">
				{isEdit ? 'Изменить лимит' : 'Новый лимит бюджета'}
			</Dialog.Title>
		</Dialog.Header>

		<form class="flex flex-col gap-3.5" onsubmit={submit}>
			{#if !isEdit}
				<div
					class="grid grid-cols-3 gap-1 rounded-xl border border-foreground/8 bg-background/40 p-1"
				>
					<button
						type="button"
						onclick={() => (scope = 'category')}
						class={[
							'flex h-9 items-center justify-center rounded-lg text-sm font-semibold transition-all',
							scope === 'category'
								? 'bg-accent/85 text-accent-foreground shadow-xs'
								: 'text-muted-foreground hover:text-foreground'
						]}
					>
						По категории
					</button>
					<button
						type="button"
						onclick={() => (scope = 'overall')}
						class={[
							'flex h-9 items-center justify-center rounded-lg text-sm font-semibold transition-all',
							scope === 'overall'
								? 'bg-accent/85 text-accent-foreground shadow-xs'
								: 'text-muted-foreground hover:text-foreground'
						]}
					>
						Общий
					</button>
					<button
						type="button"
						onclick={() => (scope = 'custom')}
						class={[
							'flex h-9 items-center justify-center rounded-lg text-sm font-semibold transition-all',
							scope === 'custom'
								? 'bg-accent/85 text-accent-foreground shadow-xs'
								: 'text-muted-foreground hover:text-foreground'
						]}
					>
						На период
					</button>
				</div>
			{/if}

			{#if scope === 'category' || scope === 'custom'}
				<div class="flex flex-col gap-1.5">
					<Label class="text-sm font-medium text-muted-foreground">
						Категория {scope === 'custom' ? '(необязательно)' : ''}
					</Label>
					{#if isEdit && editing}
						<div
							class="flex h-10 items-center rounded-xl border border-foreground/8 bg-background/40 px-3 text-[15px] font-medium text-foreground"
						>
							{editing.category_name ?? 'Все категории'}
						</div>
					{:else}
						<CategorySelect
							categories={availableCategories}
							bind:value={categoryId}
							allowAll={scope === 'custom'}
							allLabel="Все категории"
							placeholder="Выберите категорию"
						/>
					{/if}
				</div>
			{/if}

			{#if scope === 'custom'}
				<div class="grid grid-cols-2 gap-3">
					<div class="flex flex-col gap-1.5">
						<Label class="text-sm font-medium text-muted-foreground">Дата начала</Label>
						<DateTimePicker bind:value={startDate} withTime={false} />
					</div>
					<div class="flex flex-col gap-1.5">
						<Label class="text-sm font-medium text-muted-foreground">Дата окончания</Label>
						<DateTimePicker bind:value={endDate} withTime={false} />
					</div>
				</div>
			{/if}

			<div class="flex flex-col gap-1.5">
				<Label for="limit-amount" class="text-sm font-medium text-muted-foreground">
					Сумма лимита
				</Label>
				<AmountInput id="limit-amount" required bind:value={amount} />
			</div>

			{#if scope !== 'custom'}
				<label
					class="flex cursor-pointer items-center justify-between gap-3 rounded-xl border border-foreground/8 bg-background/40 px-3.5 py-2.5 transition-colors hover:bg-background/60"
				>
					<div>
						<p class="text-sm font-semibold text-foreground">Переносить остаток</p>
						<p class="text-xs text-muted-foreground">
							Неизрасходованная сумма добавится в следующий месяц
						</p>
					</div>
					<Switch bind:checked={rollover} />
				</label>
			{/if}

			{#if error}
				<p
					class="rounded-xl bg-destructive/15 px-3 py-2 text-sm font-medium text-destructive"
					role="alert"
				>
					{error}
				</p>
			{/if}

			<Dialog.Footer class="mt-1 gap-2 sm:justify-end">
				<Button
					type="button"
					variant="ghost"
					class="h-10 rounded-xl border border-foreground/10 bg-foreground/5 px-4 text-[15px] font-semibold hover:bg-foreground/10"
					onclick={onclose}
				>
					Отмена
				</Button>
				<Button
					type="submit"
					disabled={pending || (scope === 'category' && !availableCategories.length && !isEdit)}
					class="h-10 rounded-xl px-5 text-[15px] font-semibold text-white"
				>
					{pending ? 'Сохранение…' : 'Сохранить'}
				</Button>
			</Dialog.Footer>
		</form>
	</Dialog.Content>
</Dialog.Root>
