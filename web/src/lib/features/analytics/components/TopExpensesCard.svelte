<script lang="ts">
	import type { Schemas } from '#lib/api/client.js';
	import { money } from '#lib/shared/utils/format.js';

	interface Props {
		items: Schemas['TopExpenseItem'][];
	}

	let { items }: Props = $props();
</script>

<section class="apple-glass flex flex-col justify-between rounded-2xl p-7">
	<h2 class="text-2xl font-bold tracking-tight text-foreground">Топ-5 трат</h2>

	{#if items.length > 0}
		<div class="mt-5 flex flex-col divide-y divide-foreground/8">
			{#each items.slice(0, 5) as item, idx (item.id)}
				{@const d = new Date(item.date)}
				<div class="flex items-center justify-between gap-4 py-4 first:pt-1 last:pb-1">
					<div class="flex min-w-0 items-center gap-4">
						<span
							class="flex size-8 shrink-0 items-center justify-center rounded-xl bg-secondary/75 text-sm font-bold text-muted-foreground tabular-nums"
						>
							{idx + 1}
						</span>
						<div class="min-w-0">
							<p class="truncate text-base font-semibold text-foreground">
								{item.description || item.category_name}
							</p>
							<p class="mt-0.5 text-sm text-muted-foreground">
								{item.category_name} · {d.toLocaleDateString('ru-RU', {
									day: 'numeric',
									month: 'short'
								})}
							</p>
						</div>
					</div>

					<span class="shrink-0 text-lg font-bold text-expense tabular-nums">
						−{money(Number(item.amount))}
					</span>
				</div>
			{/each}
		</div>
	{:else}
		<div
			class="mt-6 flex min-h-52 flex-1 items-center justify-center rounded-xl border border-dashed border-border/70 bg-background/30 px-4 py-12 text-center text-[15px] text-muted-foreground"
		>
			Крупных трат за период пока нет
		</div>
	{/if}
</section>
