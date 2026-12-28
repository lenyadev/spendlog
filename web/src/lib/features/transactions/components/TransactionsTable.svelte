<script lang="ts">
	import { Ellipsis, Pencil, Trash } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import { money, dayLabel, timeLabel } from '#lib/shared/utils/format.js';
	import { getCategoryIcon } from '#lib/shared/utils/category-icons.js';
	import * as Popover from '#lib/shared/ui/popover/index.js';
	import type { TransactionsState } from '../transactions.svelte.js';
	import { signed, sum } from '../utils.js';

	interface Props {
		tx: TransactionsState;
		onedit: (item: Schemas['TransactionRead']) => void;
		ondelete: (id: number) => void;
	}

	let { tx, onedit, ondelete }: Props = $props();
	let openMenuId = $state<number | null>(null);
</script>

<div class="apple-glass overflow-hidden rounded-2xl">
	<!-- Заголовок колонок -->
	<div
		class="grid grid-cols-[6.5rem_1fr_15rem_8.5rem_12rem_3rem] items-center gap-4 border-b border-foreground/8 bg-foreground/[0.02] px-6 py-4 text-[15px] font-semibold text-muted-foreground"
	>
		<span>Дата</span>
		<span>Описание</span>
		<span>Категория</span>
		<span>Тип</span>
		<span class="flex justify-end">Сумма</span>
		<span></span>
	</div>

	{#each tx.groups as [key, list = []] (key)}
		{@const dayTotal = sum(list)}
		<!-- Шапка дня -->
		<div
			class="flex items-center justify-between border-y border-foreground/8 bg-secondary/50 px-6 py-3 text-[15px] first:border-t-0"
		>
			<span class="font-bold text-foreground">{dayLabel(new Date(key))}</span>
			<span class="font-medium text-muted-foreground tabular-nums">
				Итого: {dayTotal > 0 ? `+${money(dayTotal)}` : money(dayTotal)}
			</span>
		</div>

		<!-- Строки дня -->
		{#each list as t (t.id)}
			{@const category = tx.categoryById(t.category_id)}
			{@const CatIcon = getCategoryIcon(category?.icon)}
			{@const amountVal = signed(t)}

			<div
				class="group grid grid-cols-[6.5rem_1fr_15rem_8.5rem_12rem_3rem] items-center gap-4 border-b border-foreground/6 px-6 py-4 text-base transition-colors last:border-b-0 hover:bg-foreground/[0.03]"
			>
				<span class="text-[15px] font-medium text-muted-foreground tabular-nums">
					{timeLabel(new Date(t.date))}
				</span>

				<div class="flex min-w-0 flex-col gap-1.5">
					<span class="truncate font-semibold text-foreground">
						{t.comment || category?.name || 'Без описания'}
					</span>

					{#if t.tags && t.tags.length > 0}
						<div class="flex flex-wrap gap-1.5">
							{#each t.tags as tag (tag.id)}
								{@const active = tx.tagIds.includes(tag.id)}
								<button
									type="button"
									onclick={() => tx.toggleTag(tag.id)}
									class={[
										'rounded-md border px-2 py-0.5 text-xs font-medium transition-colors',
										active
											? 'border-primary/40 bg-primary/15 text-success'
											: 'border-foreground/10 bg-background/40 text-muted-foreground hover:bg-foreground/8 hover:text-foreground'
									]}
								>
									#{tag.name}
								</button>
							{/each}
						</div>
					{/if}
				</div>

				<div class="flex min-w-0 items-center gap-2.5 text-[15px] text-muted-foreground">
					<CatIcon class="size-4.5 shrink-0" />
					<span class="truncate font-medium">{category?.name ?? '—'}</span>
				</div>

				<div>
					{#if t.type === 'income'}
						<span
							class="inline-flex items-center rounded-lg bg-primary/15 px-3 py-1 text-sm font-semibold text-success"
						>
							Доход
						</span>
					{:else}
						<span
							class="inline-flex items-center rounded-lg bg-destructive/15 px-3 py-1 text-sm font-semibold text-expense"
						>
							Расход
						</span>
					{/if}
				</div>

				<div class="flex justify-end">
					<span
						class={[
							'text-[17px] font-bold tabular-nums',
							t.type === 'income' ? 'text-success' : 'text-expense'
						]}
					>
						{amountVal > 0 ? `+${money(amountVal)}` : money(amountVal)}
					</span>
				</div>

				<div class="flex justify-end">
					<Popover.Root
						open={openMenuId === t.id}
						onOpenChange={(open) => (openMenuId = open ? t.id : null)}
					>
						<Popover.Trigger
							aria-label="Действия с операцией"
							class={[
								'flex size-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-foreground/8 hover:text-foreground',
								openMenuId === t.id
									? 'bg-foreground/8 text-foreground opacity-100'
									: 'opacity-70 group-hover:opacity-100'
							]}
						>
							<Ellipsis class="size-4.5" />
						</Popover.Trigger>
						<Popover.Content align="end" sideOffset={6} class="w-56 p-1.5">
							<button
								type="button"
								onclick={() => {
									openMenuId = null;
									onedit(t);
								}}
								class="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-[15px] font-medium text-foreground transition-colors hover:bg-foreground/8 focus:outline-none"
							>
								<Pencil class="size-4 shrink-0 text-muted-foreground" />
								<span>Редактировать</span>
							</button>
							<button
								type="button"
								onclick={() => {
									openMenuId = null;
									ondelete(t.id);
								}}
								class="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-[15px] font-medium text-destructive transition-colors hover:bg-destructive/15 focus:outline-none"
							>
								<Trash class="size-4 shrink-0" />
								<span>Удалить</span>
							</button>
						</Popover.Content>
					</Popover.Root>
				</div>
			</div>
		{/each}
	{/each}
</div>
