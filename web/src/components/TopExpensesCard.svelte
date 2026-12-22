<script lang="ts">
	import { Flame } from '@lucide/svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import type { TopExpenseItem } from '#lib/api/analytics.js';
	import { formatDate } from '#lib/dates.js';
	import { formatMoney } from '#lib/money.js';

	let { items }: { items: TopExpenseItem[] } = $props();
</script>

{#if items.length > 0}
	<Card.Root>
		<Card.Header>
			<Card.Title class="flex items-center gap-2">
				<Flame class="size-5 text-warning" aria-hidden="true" />
				Топ-5 трат периода
			</Card.Title>
		</Card.Header>
		<Card.Content>
			<div class="divide-y divide-border">
				{#each items as item, idx (item.id)}
					<div class="flex items-center justify-between gap-3 py-2.5 text-sm">
						<div class="flex min-w-0 items-center gap-3">
							<span
								class="flex size-6 shrink-0 items-center justify-center rounded-full bg-muted text-xs font-medium text-muted-foreground"
							>
								{idx + 1}
							</span>
							<div class="min-w-0">
								<p class="truncate font-medium">
									{item.description || item.category_name}
								</p>
								<p class="truncate text-xs text-muted-foreground">
									{item.category_name} · {formatDate(item.date)}
								</p>
							</div>
						</div>
						<span class="shrink-0 font-semibold tabular-nums">
							{formatMoney(item.amount)}
						</span>
					</div>
				{/each}
			</div>
		</Card.Content>
	</Card.Root>
{/if}
