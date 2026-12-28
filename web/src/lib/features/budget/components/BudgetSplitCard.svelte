<script lang="ts">
	import { Pencil } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import { categoryGroups, type GroupKey } from '#lib/shared/utils/category-icons.js';
	import { money } from '#lib/shared/utils/format.js';
	import GroupDot from '#lib/shared/components/GroupDot.svelte';
	import InfoTooltip from '#lib/shared/components/InfoTooltip.svelte';

	interface Props {
		allocation: Schemas['AllocationReportResponse'] | null;
		settings: Schemas['UserSettingsRead'];
		oneditplan?: () => void;
	}

	let { allocation, settings, oneditplan }: Props = $props();

	const income = $derived(allocation ? Number(allocation.income) : 0);

	const targetMap = $derived<Record<GroupKey, number>>({
		needs: settings.needs_percent,
		wants: settings.wants_percent,
		future: settings.future_percent
	});

	const rows = $derived.by(() => {
		return categoryGroups.map((g) => {
			const item = allocation?.groups.find((x) => x.group === g.value);
			const spent = item ? Number(item.amount) : 0;
			const targetPct = item ? Number(item.target_share) : targetMap[g.value];
			const planned = income > 0 ? (income * targetPct) / 100 : 0;
			const fillPct =
				planned > 0 ? Math.min(100, Math.round((spent / planned) * 100)) : spent > 0 ? 100 : 0;

			return {
				...g,
				spent,
				planned,
				targetPct,
				fillPct,
				over: planned > 0 && spent > planned
			};
		});
	});
</script>

<section class="apple-glass flex h-full flex-col rounded-2xl p-7">
	<div class="flex flex-wrap items-center justify-between gap-3">
		<div class="flex items-center gap-2">
			<h2 class="text-2xl font-bold tracking-tight text-foreground">Распределение бюджета</h2>
			<InfoTooltip
				title="Ориентир по группам дохода"
				text="Помогает сбалансировать обязательные траты, желания и накопления. Пропорции можно изменить в настройках."
			/>
		</div>

		<div class="flex shrink-0 items-center gap-2">
			<span class="text-sm font-medium whitespace-nowrap text-muted-foreground tabular-nums">
				План: {settings.needs_percent} / {settings.wants_percent} / {settings.future_percent}
			</span>
			{#if oneditplan}
				<button
					type="button"
					aria-label="Настроить доли распределения"
					onclick={oneditplan}
					class="rounded-lg p-1.5 text-muted-foreground transition-colors hover:bg-foreground/6 hover:text-foreground"
				>
					<Pencil class="size-4" />
				</button>
			{/if}
		</div>
	</div>

	{#if allocation && income <= 0}
		<div
			class="mt-5 rounded-xl border border-dashed border-border/70 bg-background/30 px-4 py-3.5 text-[15px] text-muted-foreground"
		>
			За этот период ещё не добавлены доходы — плановые суммы и доли рассчитаются автоматически
			после первого поступления.
		</div>
	{/if}

	<div class="mt-5 flex flex-1 flex-col justify-between gap-3.5">
		{#each rows as row (row.value)}
			<div
				class="flex flex-1 flex-col justify-center gap-2.5 rounded-xl border border-foreground/8 bg-background/30 px-4.5 py-3.5 transition-colors hover:bg-background/45"
			>
				<div class="flex items-center justify-between gap-4">
					<div class="flex min-w-0 items-center gap-3">
						<GroupDot group={row.value} class="*:first:size-3" />
						<div class="flex min-w-0 items-baseline gap-2">
							<p class="shrink-0 text-base font-bold text-foreground">{row.title}</p>
							<span class="truncate text-sm text-muted-foreground">{row.subtitle}</span>
						</div>
					</div>

					<div class="flex shrink-0 items-baseline gap-3 tabular-nums">
						<div class="flex items-baseline gap-1.5 text-[15px] whitespace-nowrap">
							<span class="font-bold text-foreground">{money(row.spent)}</span>
							{#if row.planned > 0}
								<span class="font-medium text-muted-foreground">/ {money(row.planned)}</span>
							{/if}
						</div>

						<span
							class={[
								'min-w-11 text-right text-base font-bold',
								row.planned > 0
									? row.over
										? 'text-expense'
										: 'text-foreground'
									: 'text-muted-foreground'
							]}
						>
							{row.planned > 0 ? `${row.fillPct}%` : `${row.targetPct}%`}
						</span>
					</div>
				</div>

				<div class="h-2.5 w-full overflow-hidden rounded-full bg-secondary/75">
					<div
						class={[
							'ease-apple h-full rounded-full transition-[width] duration-500',
							row.over ? 'bg-destructive' : 'bg-primary'
						]}
						style:width="{row.fillPct}%"
					></div>
				</div>
			</div>
		{/each}
	</div>
</section>
