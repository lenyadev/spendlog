<script lang="ts">
	import { Ellipsis, Pencil, Trash, CalendarRange } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import { money } from '#lib/shared/utils/format.js';
	import { getCategoryIcon } from '#lib/shared/utils/category-icons.js';
	import * as Popover from '#lib/shared/ui/popover/index.js';

	interface Props {
		limits: Schemas['BudgetLimitItem'][];
		categories: Schemas['CategoryRead'][];
		loading: boolean;
		onedit: (item: Schemas['BudgetLimitItem']) => void;
		ondelete: (item: Schemas['BudgetLimitItem']) => void;
	}

	let { limits, categories, loading, onedit, ondelete }: Props = $props();
	let openMenuId = $state<number | null>(null);

	const categoryById = (id: number | null) =>
		id !== null ? categories.find((c) => c.id === id) : undefined;

	function formatRange(start: string | null, end: string | null): string {
		if (!start || !end) return '';
		const fmt = (iso: string) =>
			new Date(iso)
				.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
				.replace(/\.$/, '');
		return `${fmt(start)} — ${fmt(end)}`;
	}
</script>

<section class="apple-glass rounded-2xl p-6">
	<h2 class="text-2xl font-bold tracking-tight text-foreground">Лимиты по категориям и периодам</h2>

	{#if limits.length > 0}
		<div class="mt-5 flex flex-col divide-y divide-foreground/8">
			{#each limits as item (item.id)}
				{@const cat = categoryById(item.category_id)}
				{@const CatIcon =
					item.period_type !== 'month' && !cat ? CalendarRange : getCategoryIcon(cat?.icon)}
				{@const spent = Number(item.spent)}
				{@const limit = Number(item.effective_limit)}
				{@const pct = Math.round(Number(item.percent_used))}
				{@const fillPct = Math.min(100, Math.max(0, pct))}
				{@const over = spent > limit}
				{@const isCustom = item.period_type !== 'month'}

				<div
					class="group flex flex-col gap-2.5 py-4 first:pt-1 last:pb-1 md:grid md:grid-cols-[12rem_1fr_3.5rem_2.25rem] md:items-end md:gap-3"
				>
					<div class="flex items-center justify-between gap-2 md:contents">
						<div class="flex min-w-0 items-center gap-3 self-center">
							<CatIcon class="size-5 shrink-0 text-muted-foreground" />
							<div class="min-w-0">
								<p class="truncate text-base font-bold text-foreground md:text-[17px]">
									{item.category_name ?? cat?.name ?? 'Все категории'}
								</p>
								{#if isCustom}
									<p class="text-xs font-medium text-muted-foreground tabular-nums md:text-sm">
										{formatRange(item.start_date, item.end_date)}
									</p>
								{/if}
							</div>
						</div>

						<!-- Мобильный процент + меню справа в верхней строке -->
						<div class="flex items-center gap-2 md:hidden">
							<span
								class={[
									'text-sm font-bold tabular-nums',
									over ? 'text-expense' : 'text-foreground'
								]}
							>
								{pct}%
							</span>
							<button
								type="button"
								aria-label="Удалить лимит"
								onclick={() => ondelete(item)}
								class="flex size-8 items-center justify-center rounded-lg text-muted-foreground hover:bg-destructive/15 hover:text-destructive"
							>
								<Trash class="size-4" />
							</button>
						</div>
					</div>

					<div class="flex flex-col gap-2">
						<div class="flex items-baseline gap-1.5 text-sm tabular-nums md:text-base">
							<span class={['font-bold', over ? 'text-expense' : 'text-foreground']}>
								{money(spent)}
							</span>
							<span class="font-medium text-muted-foreground">/ {money(limit)}</span>
						</div>

						<div class="h-2.5 w-full overflow-hidden rounded-full bg-secondary/70 md:h-3">
							<div
								class={[
									'ease-apple h-full rounded-full transition-[width] duration-500',
									over ? 'bg-destructive' : pct >= 85 ? 'bg-warning' : 'bg-primary'
								]}
								style:width="{fillPct}%"
							></div>
						</div>
					</div>

					<span
						class={[
							'hidden pb-0.5 text-right text-lg leading-none font-bold tabular-nums md:block',
							over ? 'text-expense' : 'text-foreground'
						]}
					>
						{pct}%
					</span>

					<div class="hidden justify-end self-center md:flex">
						<Popover.Root
							open={openMenuId === item.id}
							onOpenChange={(open) => (openMenuId = open ? item.id : null)}
						>
							<Popover.Trigger
								aria-label="Действия с лимитом"
								class="flex size-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-foreground/8 hover:text-foreground"
							>
								<Ellipsis class="size-5" />
							</Popover.Trigger>
							<Popover.Content align="end" sideOffset={6} class="w-56 p-1.5">
								{#if !isCustom}
									<button
										type="button"
										onclick={() => {
											openMenuId = null;
											onedit(item);
										}}
										class="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-[15px] font-medium text-foreground transition-colors hover:bg-foreground/8 focus:outline-none"
									>
										<Pencil class="size-4 shrink-0 text-muted-foreground" />
										<span>Редактировать</span>
									</button>
								{/if}
								<button
									type="button"
									onclick={() => {
										openMenuId = null;
										ondelete(item);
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
		</div>
	{:else if !loading}
		<div
			class="mt-5 flex flex-col items-center justify-center rounded-xl border border-dashed border-border/70 bg-background/30 py-10 text-center"
		>
			<p class="text-[15px] font-semibold text-foreground">Лимиты не заданы</p>
			<p class="mt-1 text-sm text-muted-foreground">
				Нажмите «Создать бюджет», чтобы задать лимит по категории или на выбранный период
			</p>
		</div>
	{/if}
</section>
