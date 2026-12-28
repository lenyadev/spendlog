<script lang="ts">
	import { Plus, Trash, Repeat, Bookmark } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import { money } from '#lib/shared/utils/format.js';
	import { toDateOnly } from '#lib/shared/utils/dates.js';
	import AmountInput from '#lib/shared/components/AmountInput.svelte';
	import CategorySelect from '#lib/shared/components/CategorySelect.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { Input } from '#lib/shared/ui/input/index.js';
	import * as Select from '#lib/shared/ui/select/index.js';
	import type { SettingsState } from '../settings.svelte.js';

	interface Props {
		state: SettingsState;
	}

	let { state: st }: Props = $props();

	let tplName = $state('');
	let tplAmount = $state('');
	let tplCategoryId = $state('');
	let tplType = $state<Schemas['TransactionType']>('expense');

	let recName = $state('');
	let recAmount = $state('');
	let recCategoryId = $state('');
	let recFreq = $state<Schemas['RecurringFrequency']>('monthly');

	const freqLabels: Record<Schemas['RecurringFrequency'], string> = {
		weekly: 'Еженедельно',
		monthly: 'Ежемесячно',
		yearly: 'Ежегодно'
	};

	async function addTemplate(e: SubmitEvent) {
		e.preventDefault();
		if (!tplName.trim() || !tplCategoryId) return;
		await st.createTemplate({
			name: tplName.trim(),
			amount: tplAmount || null,
			category_id: Number(tplCategoryId),
			type: tplType
		});
		tplName = '';
		tplAmount = '';
	}

	async function addRecurring(e: SubmitEvent) {
		e.preventDefault();
		if (!recName.trim() || !recAmount || !recCategoryId) return;
		await st.createRecurring({
			name: recName.trim(),
			amount: recAmount,
			category_id: Number(recCategoryId),
			type: 'expense',
			frequency: recFreq,
			next_due_date: toDateOnly(new Date())
		});
		recName = '';
		recAmount = '';
	}
</script>

<div class="flex flex-col gap-6">
	<!-- Быстрые шаблоны -->
	<section class="apple-glass flex flex-col gap-6 rounded-2xl p-7">
		<div class="flex items-center gap-3">
			<Bookmark class="size-5.5 text-success" />
			<h2 class="text-2xl font-bold tracking-tight text-foreground">Шаблоны операций</h2>
		</div>

		<form
			onsubmit={addTemplate}
			class="grid grid-cols-[1.2fr_1fr_1.1fr_8.5rem_auto] items-center gap-3"
		>
			<Input
				placeholder="Название (напр. Кофе)"
				bind:value={tplName}
				required
				class="h-11 rounded-xl border-foreground/10 bg-background/45 px-4 text-base"
			/>
			<AmountInput placeholder="Сумма (необяз.)" bind:value={tplAmount} class="h-11 text-base" />

			<CategorySelect
				categories={st.app.categories}
				bind:value={tplCategoryId}
				placeholder="Категория"
			/>

			<Select.Root type="single" bind:value={tplType}>
				<Select.Trigger
					class="h-11 w-full rounded-xl bg-background/45 px-3.5 text-[15px] font-medium"
				>
					{tplType === 'expense' ? 'Расход' : 'Доход'}
				</Select.Trigger>
				<Select.Content>
					<Select.Item value="expense" label="Расход" />
					<Select.Item value="income" label="Доход" />
				</Select.Content>
			</Select.Root>

			<Button type="submit" class="h-11 gap-2 rounded-xl px-5 text-[15px] font-semibold">
				<Plus class="size-4.5" />
				<span>Создать</span>
			</Button>
		</form>

		<div class="divide-y divide-foreground/8">
			{#each st.templates as tpl (tpl.id)}
				{@const cat = st.app.categoryById(tpl.category_id)}
				<div class="flex items-center justify-between gap-4 py-3.5 first:pt-1 last:pb-1">
					<div class="min-w-0">
						<p class="truncate text-base font-semibold text-foreground">{tpl.name}</p>
						<p class="mt-0.5 text-sm text-muted-foreground">{cat?.name ?? 'Категория'}</p>
					</div>

					<div class="flex items-center gap-4">
						{#if tpl.amount}
							<span class="text-base font-bold text-foreground tabular-nums">
								{money(Number(tpl.amount))}
							</span>
						{/if}
						<button
							type="button"
							aria-label="Удалить шаблон"
							onclick={() => st.deleteTemplate(tpl.id)}
							class="flex size-9 items-center justify-center rounded-xl text-muted-foreground transition-colors hover:bg-destructive/15 hover:text-destructive"
						>
							<Trash class="size-4" />
						</button>
					</div>
				</div>
			{:else}
				<p class="py-3 text-[15px] text-muted-foreground">Шаблонов пока нет.</p>
			{/each}
		</div>
	</section>

	<!-- Повторяющиеся платежи -->
	<section class="apple-glass flex flex-col gap-6 rounded-2xl p-7">
		<div class="flex items-center gap-3">
			<Repeat class="size-5.5 text-success" />
			<h2 class="text-2xl font-bold tracking-tight text-foreground">Регулярные платежи</h2>
		</div>

		<form
			onsubmit={addRecurring}
			class="grid grid-cols-[1.2fr_1fr_1.1fr_10rem_auto] items-center gap-3"
		>
			<Input
				placeholder="Название (напр. Подписка)"
				bind:value={recName}
				required
				class="h-11 rounded-xl border-foreground/10 bg-background/45 px-4 text-base"
			/>
			<AmountInput placeholder="Сумма" required bind:value={recAmount} class="h-11 text-base" />

			<CategorySelect
				categories={st.app.categories}
				bind:value={recCategoryId}
				placeholder="Категория"
			/>

			<Select.Root type="single" bind:value={recFreq}>
				<Select.Trigger
					class="h-11 w-full rounded-xl bg-background/45 px-3.5 text-[15px] font-medium"
				>
					{freqLabels[recFreq]}
				</Select.Trigger>
				<Select.Content>
					{#each Object.entries(freqLabels) as [val, label] (val)}
						<Select.Item value={val} {label} />
					{/each}
				</Select.Content>
			</Select.Root>

			<Button type="submit" class="h-11 gap-2 rounded-xl px-5 text-[15px] font-semibold">
				<Plus class="size-4.5" />
				<span>Создать</span>
			</Button>
		</form>

		<div class="divide-y divide-foreground/8">
			{#each st.recurring as item (item.id)}
				{@const cat = st.app.categoryById(item.category_id)}
				<div class="flex items-center justify-between gap-4 py-3.5 first:pt-1 last:pb-1">
					<div class="min-w-0">
						<p class="truncate text-base font-semibold text-foreground">{item.name}</p>
						<p class="mt-0.5 text-sm text-muted-foreground">
							{cat?.name ?? 'Категория'} · {freqLabels[item.frequency]}
						</p>
					</div>

					<div class="flex items-center gap-4">
						<span class="text-base font-bold text-expense tabular-nums">
							{money(Number(item.amount))}
						</span>

						<button
							type="button"
							onclick={() => st.toggleRecurring(item)}
							class={[
								'rounded-xl px-3 py-1.5 text-sm font-semibold transition-colors',
								item.is_active
									? 'bg-primary/15 text-success'
									: 'bg-secondary/70 text-muted-foreground'
							]}
						>
							{item.is_active ? 'Активен' : 'Пауза'}
						</button>

						<button
							type="button"
							aria-label="Удалить платёж"
							onclick={() => st.deleteRecurring(item.id)}
							class="flex size-9 items-center justify-center rounded-xl text-muted-foreground transition-colors hover:bg-destructive/15 hover:text-destructive"
						>
							<Trash class="size-4" />
						</button>
					</div>
				</div>
			{:else}
				<p class="py-3 text-[15px] text-muted-foreground">Регулярных платежей пока нет.</p>
			{/each}
		</div>
	</section>
</div>
