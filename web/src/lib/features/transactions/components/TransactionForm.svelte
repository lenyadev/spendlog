<script lang="ts">
	import { onMount } from 'svelte';
	import { ArrowDownLeft, ArrowUpRight, Bookmark, Tag } from '@lucide/svelte';
	import { api, type Schemas } from '#lib/api/client.js';
	import { useAppState } from '#lib/shared/state/app.svelte.js';
	import CategorySelect from '#lib/shared/components/CategorySelect.svelte';
	import DateTimePicker from '#lib/shared/components/DateTimePicker.svelte';
	import AmountInput from '#lib/shared/components/AmountInput.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';
	import { Label } from '#lib/shared/ui/label/index.js';
	import * as Dialog from '#lib/shared/ui/dialog/index.js';
	import { toast } from '#lib/shared/state/toast.svelte.ts';

	type Props = {
		categories: Schemas['CategoryRead'][];
		transaction?: Schemas['TransactionRead'] | null;
		onsaved: () => void;
		onclose: () => void;
	};
	let { categories, transaction = null, onsaved, onclose }: Props = $props();

	const app = useAppState();

	function initialFormState(item: Schemas['TransactionRead'] | null) {
		return {
			type: item?.type ?? ('expense' as const),
			amount: item ? String(item.amount) : '',
			date: item ? new Date(item.date) : new Date(),
			categoryId: item ? String(item.category_id) : '',
			comment: item?.comment ?? '',
			tagIds: item?.tags?.map((t) => t.id) ?? ([] as number[])
		};
	}

	const isEdit = $derived(transaction !== null);
	// svelte-ignore state_referenced_locally
	const init = initialFormState(transaction);

	let type = $state<'expense' | 'income'>(init.type);
	let amount = $state(init.amount);
	let date = $state(init.date);
	let categoryId = $state(init.categoryId);
	let comment = $state(init.comment);
	let selectedTagIds = $state<number[]>(init.tagIds);

	let categoryTouched = $derived(isEdit);
	let autoSuggestedByMl = $state(false);
	let lastSuggestedFor = '';

	let templates = $state<Schemas['TemplateRead'][]>([]);
	let error = $state('');
	let pending = $state(false);

	onMount(async () => {
		if (!isEdit) {
			templates = await api<Schemas['TemplateRead'][]>('/templates').catch(
				() => [] as Schemas['TemplateRead'][]
			);
		}
	});

	function applyTemplate(tpl: Schemas['TemplateRead']) {
		type = tpl.type;
		categoryId = String(tpl.category_id);
		categoryTouched = true;
		autoSuggestedByMl = false;
		if (tpl.amount) amount = String(tpl.amount);
		comment = tpl.comment || tpl.name;
		selectedTagIds = tpl.tags.map((t) => t.id);
	}

	function toggleTag(id: number) {
		if (selectedTagIds.includes(id)) {
			selectedTagIds = selectedTagIds.filter((t) => t !== id);
		} else {
			selectedTagIds = [...selectedTagIds, id];
		}
	}

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (!categoryId) {
			error = 'Выберите категорию';
			return;
		}
		if (!(date instanceof Date) || Number.isNaN(date.getTime())) {
			error = 'Укажите корректную дату и время';
			return;
		}
		pending = true;
		error = '';
		try {
			const url = isEdit ? `/transactions/${transaction!.id}` : '/transactions';
			const method = isEdit ? 'PUT' : 'POST';

			await api(url, {
				method,
				body: JSON.stringify({
					type,
					amount: amount.replace(',', '.'),
					date: date.toISOString(),
					category_id: Number(categoryId),
					comment: comment.trim() || null,
					tag_ids: selectedTagIds
				})
			});
			onsaved();
			onclose();
			toast.success(isEdit ? 'Операция обновлена' : 'Операция добавлена');
		} catch (e) {
			error = e instanceof Error ? e.message : 'Не удалось сохранить';
		} finally {
			pending = false;
		}
	}

	$effect(() => {
		const query = comment.trim();
		const currentType = type;
		const currentAmount = amount.replace(',', '.').trim();
		const currentDate = date.toISOString();

		if (
			isEdit ||
			categoryTouched ||
			query.length < 2 ||
			query === lastSuggestedFor ||
			!(date instanceof Date) ||
			Number.isNaN(date.getTime())
		) {
			return;
		}

		const timer = setTimeout(async () => {
			const lower = query.toLowerCase();
			const direct = categories.find((c) => c.name.trim().toLowerCase() === lower);
			if (direct) {
				if (!categoryTouched) {
					categoryId = String(direct.id);
					autoSuggestedByMl = false;
					lastSuggestedFor = query;
				}
				return;
			}

			try {
				const params = new URLSearchParams({
					comment: query,
					type: currentType,
					date: currentDate
				});
				const numericAmount = Number(currentAmount);
				if (Number.isFinite(numericAmount) && numericAmount > 0) {
					params.set('amount', String(numericAmount));
				}

				const res = await api<Schemas['CategorySuggestResponse']>(
					`/transactions/suggest-category?${params.toString()}`
				);
				if (!categoryTouched && res.category_id !== null) {
					const exists = categories.some((c) => c.id === res.category_id);
					if (exists) {
						categoryId = String(res.category_id);
						autoSuggestedByMl = res.source === 'ml';
						lastSuggestedFor = query;
					}
				}
			} catch {
				// игнорируем сетевые ошибки автоподбора
			}
		}, 350);

		return () => clearTimeout(timer);
	});
</script>

<Dialog.Root open onOpenChange={(open) => !open && onclose()}>
	<Dialog.Content class="max-w-lg rounded-2xl p-6 sm:max-w-lg">
		<Dialog.Header>
			<Dialog.Title class="text-xl font-bold tracking-tight text-foreground">
				{isEdit ? 'Редактировать операцию' : 'Новая операция'}
			</Dialog.Title>
		</Dialog.Header>

		<form class="flex flex-col gap-4" onsubmit={submit}>
			<!-- Быстрые шаблоны (только при создании) -->
			{#if !isEdit && templates.length > 0}
				<div class="flex flex-col gap-1.5">
					<span class="flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
						<Bookmark class="size-3.5" />
						<span>Быстрый шаблон</span>
					</span>
					<div class="flex flex-wrap gap-1.5">
						{#each templates as tpl (tpl.id)}
							<button
								type="button"
								onclick={() => applyTemplate(tpl)}
								class="inline-flex items-center gap-1.5 rounded-xl border border-foreground/10 bg-background/45 px-3 py-1.5 text-xs font-semibold text-foreground transition-colors hover:bg-foreground/10"
							>
								<span>{tpl.name}</span>
								{#if tpl.amount}
									<span class="text-muted-foreground tabular-nums">{tpl.amount} ₽</span>
								{/if}
							</button>
						{/each}
					</div>
				</div>
			{/if}

			<!-- Расход / Доход -->
			<div
				class="grid grid-cols-2 gap-1 rounded-xl border border-foreground/8 bg-background/40 p-1"
			>
				<button
					type="button"
					onclick={() => (type = 'expense')}
					class={[
						'flex h-9 items-center justify-center gap-1.5 rounded-lg text-[15px] font-semibold transition-all',
						type === 'expense'
							? 'bg-destructive/15 text-expense shadow-xs'
							: 'text-muted-foreground hover:text-foreground'
					]}
				>
					<ArrowUpRight class="size-4" />
					<span>Расход</span>
				</button>

				<button
					type="button"
					onclick={() => (type = 'income')}
					class={[
						'flex h-9 items-center justify-center gap-1.5 rounded-lg text-[15px] font-semibold transition-all',
						type === 'income'
							? 'bg-primary/15 text-success shadow-xs'
							: 'text-muted-foreground hover:text-foreground'
					]}
				>
					<ArrowDownLeft class="size-4" />
					<span>Доход</span>
				</button>
			</div>

			<!-- Сумма -->
			<div class="flex flex-col gap-1.5">
				<Label for="amount" class="text-sm font-medium text-muted-foreground">Сумма</Label>
				<AmountInput
					id="amount"
					required
					bind:value={amount}
					class={type === 'income' ? 'text-success' : 'text-foreground'}
				/>
			</div>

			<!-- Категория и Дата в один ряд -->
			<div class="grid grid-cols-2 gap-3">
				<div class="flex flex-col gap-1.5">
					<Label class="text-sm font-medium text-muted-foreground">Категория</Label>
					<CategorySelect
						{categories}
						bind:value={
							() => categoryId,
							(v) => {
								categoryId = v;
								categoryTouched = true;
								autoSuggestedByMl = false;
							}
						}
						placeholder="Выбрать"
					/>
					{#if autoSuggestedByMl}
						<span class="text-xs text-muted-foreground">Подобрано автоматически</span>
					{/if}
				</div>

				<div class="flex flex-col gap-1.5">
					<Label class="text-sm font-medium text-muted-foreground">Дата и время</Label>
					<DateTimePicker bind:value={date} allowFuture={false} />
				</div>
			</div>

			<!-- Описание -->
			<div class="flex flex-col gap-1.5">
				<Label for="comment" class="text-sm font-medium text-muted-foreground">Описание</Label>
				<Input
					id="comment"
					placeholder="Например: Продукты"
					bind:value={comment}
					class="h-10 rounded-xl border-foreground/10 bg-background/45 px-3 text-[15px]"
				/>
			</div>

			<!-- Теги -->
			{#if app?.tags.length > 0}
				<div class="flex flex-col gap-1.5">
					<span class="flex items-center gap-1.5 text-sm font-medium text-muted-foreground">
						<Tag class="size-3.5" />
						<span>Теги</span>
					</span>
					<div class="flex flex-wrap gap-1.5">
						{#each app.tags as tag (tag.id)}
							{@const active = selectedTagIds.includes(tag.id)}
							<button
								type="button"
								onclick={() => toggleTag(tag.id)}
								class={[
									'rounded-xl border px-3 py-1.5 text-xs font-semibold transition-all',
									active
										? 'border-primary/40 bg-primary/15 text-success'
										: 'border-foreground/10 bg-background/40 text-muted-foreground hover:bg-foreground/8 hover:text-foreground'
								]}
							>
								#{tag.name}
							</button>
						{/each}
					</div>
				</div>
			{/if}

			{#if !categories.length}
				<p class="rounded-xl bg-warning/15 px-3 py-2 text-sm font-medium text-warning">
					Сначала создайте категорию в настройках.
				</p>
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
					disabled={pending || !categories.length}
					class="h-10 rounded-xl px-5 text-[15px] font-semibold text-white"
				>
					{pending ? 'Сохранение…' : 'Сохранить'}
				</Button>
			</Dialog.Footer>
		</form>
	</Dialog.Content>
</Dialog.Root>
