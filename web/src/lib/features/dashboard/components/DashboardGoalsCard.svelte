<script lang="ts">
	import { ArrowRight, Plus, Target } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import { money } from '#lib/shared/utils/format.js';

	interface Props {
		goals: Schemas['GoalRead'][];
		oncontribute: (goal: Schemas['GoalRead']) => void;
	}

	let { goals, oncontribute }: Props = $props();
</script>

<section class="apple-glass flex flex-col rounded-2xl p-6">
	<div class="flex items-center justify-between gap-3">
		<h2 class="text-xl font-bold tracking-tight text-foreground">Активные цели</h2>

		<a
			href="/goals"
			class="inline-flex items-center gap-1.5 text-sm font-semibold text-muted-foreground transition-colors hover:text-foreground"
		>
			<span>Все цели</span>
			<ArrowRight class="size-4" />
		</a>
	</div>

	{#if goals.length > 0}
		<div class="mt-5 flex flex-col gap-4">
			{#each goals as goal (goal.id)}
				{@const current = Number(goal.current_amount)}
				{@const target = Number(goal.target_amount)}
				{@const pct = Math.min(100, Math.max(0, Math.round(Number(goal.progress_percent))))}

				<div class="rounded-xl border border-foreground/8 bg-background/30 p-4">
					<div class="flex items-center justify-between gap-3">
						<div class="flex min-w-0 items-center gap-2.5">
							<Target class="size-4.5 shrink-0 text-success" />
							<p class="truncate text-[15px] font-bold text-foreground">{goal.name}</p>
						</div>

						<button
							type="button"
							aria-label="Пополнить цель «{goal.name}»"
							onclick={() => oncontribute(goal)}
							class="inline-flex shrink-0 items-center gap-1 rounded-lg border border-foreground/10 bg-foreground/5 px-2.5 py-1 text-xs font-semibold text-foreground transition-colors hover:bg-foreground/10"
						>
							<Plus class="size-3.5" />
							<span>Внести</span>
						</button>
					</div>

					<div class="mt-3 flex items-baseline justify-between gap-3 text-sm tabular-nums">
						<span>
							<strong class="font-bold text-foreground">{money(current)}</strong>
							<span class="text-muted-foreground"> из {money(target)}</span>
						</span>
						<span class="font-bold text-muted-foreground">{pct}%</span>
					</div>

					<div class="mt-2 h-2 w-full overflow-hidden rounded-full bg-secondary/70">
						<div
							class="h-full rounded-full bg-primary transition-all duration-300"
							style:width="{pct}%"
						></div>
					</div>
				</div>
			{/each}
		</div>
	{:else}
		<div
			class="mt-5 flex flex-1 flex-col items-center justify-center rounded-xl border border-dashed border-border/70 bg-background/30 py-10 text-center"
		>
			<p class="text-sm font-medium text-muted-foreground">Активных целей пока нет</p>
			<a href="/goals" class="mt-1.5 text-sm font-semibold text-primary hover:underline">
				Создать первую цель
			</a>
		</div>
	{/if}
</section>
