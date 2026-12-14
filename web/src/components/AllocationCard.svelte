<script lang="ts">
	import { Info, Scale } from '@lucide/svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import GroupDot from './GroupDot.svelte';
	import type { AllocationReport } from '#lib/api/reports.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';
	import { buildGroupAllocationView, type GroupAllocationView } from '#lib/allocation.js';
	import { formatMonth } from '#lib/dates.js';
	import { formatMoney } from '#lib/money.js';

	let {
		report,
		embedded = false,
		href
	}: {
		report: AllocationReport;
		embedded?: boolean;
		href?: string;
	} = $props();

	let helpOpen = $state(false);

	const hasIncome = $derived(Number(report.income) > 0);
	const hasUnallocated = $derived(Number(report.unallocated_amount) > 0);
	const monthLabel = $derived(formatMonth(`${report.month}-01`));
	const views = $derived(report.groups.map(buildGroupAllocationView));

	function bulletMetrics(item: GroupAllocationView) {
		const fact = Math.max(item.factShare ?? 0, 0);
		const target = Math.max(item.targetShare, 0);
		const scaleMax = Math.max(fact, target * 1.25, 1);

		return {
			factPercent: Math.min((fact / scaleMax) * 100, 100),
			targetPercent: Math.min((target / scaleMax) * 100, 100)
		};
	}
</script>

{#snippet body()}
	<div class="grid gap-4">
		<div class="flex items-center justify-between gap-2">
			<div class="flex items-center gap-2">
				<span class="flex items-center gap-2 text-base font-semibold">
					<Scale class="size-5 text-primary" aria-hidden="true" />
					{#if href}
						<!-- eslint-disable-next-line svelte/no-navigation-without-resolve -->
						<a {href} class="after:absolute after:inset-0 focus-visible:outline-none">
							Бюджет 50 / 30 / 20
						</a>
					{:else}
						<span>Бюджет 50 / 30 / 20</span>
					{/if}
				</span>
				<button
					type="button"
					onclick={() => (helpOpen = !helpOpen)}
					aria-expanded={helpOpen}
					class="relative z-10 inline-flex items-center gap-1 rounded-lg px-2 py-0.5 text-xs font-medium text-muted-foreground transition-colors hover:bg-muted/70 hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
				>
					<Info class="size-3.5" aria-hidden="true" />
					<span>Что это?</span>
				</button>
			</div>

			<span class="text-xs text-muted-foreground capitalize sm:text-sm">
				{monthLabel}
			</span>
		</div>

		{#if helpOpen}
			<div
				class="grid gap-1.5 rounded-lg border bg-muted/50 p-3 text-xs text-muted-foreground sm:text-sm"
			>
				<p class="font-medium text-foreground">Как работает правило 50 / 30 / 20:</p>
				<p>
					Доход за месяц условно делят на три части: <span class="font-medium text-foreground"
						>50% на нужды</span
					>
					(жильё, еда, транспорт), <span class="font-medium text-foreground">30% на желания</span>
					(кафе, покупки, отдых) и <span class="font-medium text-foreground">20% на будущее</span>
					(накопления и подушка).
				</p>
			</div>
		{/if}

		{#if !hasIncome}
			<p class="rounded-lg bg-muted/60 px-3 py-2 text-sm text-muted-foreground">
				Добавьте доход за месяц, чтобы увидеть доли от него.
			</p>
		{/if}

		<div class="grid gap-3 md:grid-cols-3">
			{#each views as item (item.group)}
				{@const meta = CATEGORY_GROUP_MAP[item.group]}
				{@const metrics = bulletMetrics(item)}
				{@const isOver = item.group !== 'future' && item.diffTenths !== null && item.diffTenths > 0}
				<div class="grid gap-3 rounded-lg border bg-muted/25 p-4">
					<div class="flex items-baseline justify-between gap-2">
						<span class="flex items-center gap-2 text-sm font-medium">
							<GroupDot group={item.group} />
							<span>{meta.label}</span>
						</span>
						<span class="text-base font-semibold tabular-nums">
							{formatMoney(item.amount)}
						</span>
					</div>

					<div class="flex items-baseline gap-1.5 tabular-nums">
						<span class="text-2xl font-bold tracking-tight">
							{item.factLabel}
						</span>
						<span class="text-sm text-muted-foreground">
							из {item.targetLabel}
						</span>
					</div>

					<div class="relative py-1">
						<div class="h-2.5 w-full overflow-hidden rounded-full bg-muted">
							<div
								class="h-full rounded-full transition-all duration-500 {isOver
									? 'bg-warning'
									: 'bg-primary'}"
								style="width: {metrics.factPercent}%"
							></div>
						</div>
						<div
							class="absolute top-0 bottom-0 w-0.5 rounded-full bg-foreground/80"
							style="left: {metrics.targetPercent}%"
							title="План: {item.targetLabel}"
						></div>
					</div>

					{#if item.deviationLabel}
						<p
							class="text-xs tabular-nums sm:text-sm {isOver
								? 'font-medium text-warning'
								: 'text-muted-foreground'}"
						>
							{item.deviationLabel}
						</p>
					{/if}
				</div>
			{/each}
		</div>

		<div class="flex flex-wrap items-center justify-between gap-2 text-xs">
			<p class="text-muted-foreground">
				Правило 50 / 30 / 20 — просто ориентир. Подстраивайте пропорции под себя.
			</p>
			{#if hasUnallocated}
				<p class="text-muted-foreground">
					Не распределено:
					<span class="font-medium tabular-nums">{formatMoney(report.unallocated_amount)}</span>
					{#if report.unallocated_share !== null}
						({report.unallocated_share.replace('.', ',')}%)
					{/if}
				</p>
			{/if}
		</div>
	</div>
{/snippet}

{#if embedded}
	<div class="border-b pt-2 pb-5">
		{@render body()}
	</div>
{:else}
	<Card.Root
		class={href
			? 'relative transition-all duration-200 hover:-translate-y-0.5 hover:border-primary/40 hover:shadow-md'
			: ''}
	>
		<Card.Content>
			{@render body()}
		</Card.Content>
	</Card.Root>
{/if}
