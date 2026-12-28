<script lang="ts">
	import { ArrowRight } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import { money } from '#lib/shared/utils/format.js';
	import { getCategoryIcon } from '#lib/shared/utils/category-icons.js';

	interface Props {
		items: Schemas['TransactionRead'][];
		categoryById: (id: number) => Schemas['CategoryRead'] | undefined;
	}

	let { items, categoryById }: Props = $props();
</script>

<section class="apple-glass flex min-w-0 flex-col rounded-2xl p-6">
	<div class="flex items-center justify-between gap-3">
		<h2 class="min-w-0 truncate text-2xl font-bold tracking-tight text-foreground">
			Последние операции
		</h2>

		<a
			href="/transactions"
			class="inline-flex shrink-0 items-center gap-1.5 text-[15px] font-semibold whitespace-nowrap text-muted-foreground transition-colors hover:text-foreground"
		>
			<span>Все</span>
			<ArrowRight class="size-4 shrink-0" />
		</a>
	</div>

	{#if items.length > 0}
		<div class="mt-4 flex flex-col divide-y divide-foreground/8">
			{#each items as t (t.id)}
				{@const category = categoryById(t.category_id)}
				{@const CatIcon = getCategoryIcon(category?.icon)}
				{@const d = new Date(t.date)}
				{@const val = Number(t.amount)}

				<div class="flex items-center justify-between gap-4 py-3.5 first:pt-1 last:pb-1">
					<div class="flex min-w-0 items-center gap-3.5">
						<div
							class="flex size-9.5 shrink-0 items-center justify-center rounded-xl bg-secondary/75 text-muted-foreground"
						>
							<CatIcon class="size-4.5" />
						</div>

						<div class="min-w-0">
							<p class="truncate text-[15px] font-semibold text-foreground">
								{t.comment || category?.name || 'Без описания'}
							</p>
							<p class="mt-0.5 truncate text-sm text-muted-foreground">
								{category?.name ?? 'Без категории'} ·
								{d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })}
							</p>
						</div>
					</div>

					<span
						class={[
							'shrink-0 text-base font-bold tabular-nums',
							t.type === 'income' ? 'text-success' : 'text-expense'
						]}
					>
						{t.type === 'income' ? `+${money(val)}` : `−${money(val)}`}
					</span>
				</div>
			{/each}
		</div>
	{:else}
		<div
			class="mt-5 flex flex-1 items-center justify-center rounded-xl border border-dashed border-border/70 bg-background/30 py-10 text-center text-sm text-muted-foreground"
		>
			За этот период операций пока нет
		</div>
	{/if}
</section>
