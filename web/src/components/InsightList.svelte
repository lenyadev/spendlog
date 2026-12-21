<script lang="ts">
	import { ChevronDown, Sparkles, X } from '@lucide/svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import { Button } from '#lib/components/ui/button/index.js';
	import type { InsightItem } from '#lib/api/analytics.js';

	let { insights }: { insights: InsightItem[] } = $props();

	let expanded = $state(false);
	let dismissed = $state(false);

	const visible = $derived(expanded ? insights : insights.slice(0, 1));
	const hiddenCount = $derived(Math.max(insights.length - 1, 0));
</script>

{#if !dismissed && insights.length > 0}
	<Card.Root>
		<Card.Header class="pb-3">
			<div class="flex items-center justify-between gap-2">
				<Card.Title class="flex items-center gap-2 text-base">
					<Sparkles class="size-5 text-warning" aria-hidden="true" />
					<span>На что обратить внимание</span>
				</Card.Title>

				<div class="flex items-center gap-1">
					{#if hiddenCount > 0}
						<Button
							type="button"
							variant="ghost"
							size="sm"
							class="h-9 px-3 text-xs font-medium"
							onclick={() => (expanded = !expanded)}
						>
							<span>{expanded ? 'Свернуть' : `Ещё ${hiddenCount}`}</span>
							<ChevronDown
								class="ml-1 size-4 transition-transform duration-200 {expanded ? 'rotate-180' : ''}"
							/>
						</Button>
					{/if}

					<Button
						type="button"
						variant="ghost"
						size="icon"
						class="size-9 text-muted-foreground hover:text-foreground"
						aria-label="Скрыть подсказки"
						onclick={() => (dismissed = true)}
					>
						<X class="size-4" />
					</Button>
				</div>
			</div>
		</Card.Header>

		<Card.Content class="pt-0">
			<div class="divide-y divide-border">
				{#each visible as item (item.code + item.title)}
					{@const isWarning = item.severity === 'warning'}
					<div class="py-3 first:pt-0 last:pb-0">
						<div class="border-l-2 pl-3 {isWarning ? 'border-warning' : 'border-primary'}">
							<p class="text-sm leading-snug font-medium text-foreground">
								{item.title}
							</p>
							<p class="mt-1 text-xs leading-relaxed text-muted-foreground">
								{item.message}
							</p>
						</div>
					</div>
				{/each}
			</div>
		</Card.Content>
	</Card.Root>
{/if}
