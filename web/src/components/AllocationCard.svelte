<script lang="ts">
	import { Info, Scale, Settings2 } from '@lucide/svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import AllocationSettingsDialog from '#components/AllocationSettingsDialog.svelte';
	import GroupDot from '#components/GroupDot.svelte';
	import type { AllocationReport } from '#lib/api/reports.js';
	import type { UserSettings } from '#lib/api/users.js';
	import { CATEGORY_GROUP_MAP } from '#lib/constants/categoryGroups.js';
	import { buildGroupAllocationView, type GroupAllocationView } from '#lib/allocation.js';
	import { formatMonth } from '#lib/dates.js';
	import { formatMoney } from '#lib/money.js';
	import { ensureUserSettings, userSettings } from '#lib/stores/userSettings.js';
	import { onMount } from 'svelte';

	let {
		report,
		embedded = false,
		href,
		onupdated
	}: {
		report: AllocationReport;
		embedded?: boolean;
		href?: string;
		onupdated?: (settings: UserSettings) => void | Promise<void>;
	} = $props();

	let helpOpen = $state(false);
	let settingsOpen = $state(false);

	const hasIncome = $derived(Number(report.income) > 0);
	const hasUnallocated = $derived(Number(report.unallocated_amount) > 0);
	const monthLabel = $derived(formatMonth(`${report.month}-01`));
	const views = $derived(report.groups.map(buildGroupAllocationView));

	const currentTargets = $derived.by(() => {
		const map = { needs: 50, wants: 30, future: 20 };
		for (const g of report.groups) {
			const val = Math.round(Number(g.target_share));
			if (g.group === 'needs') map.needs = val;
			else if (g.group === 'wants') map.wants = val;
			else if (g.group === 'future') map.future = val;
		}
		return map;
	});

	const ratioTitle = $derived(
		`${currentTargets.needs} / ${currentTargets.wants} / ${currentTargets.future}`
	);

	function bulletMetrics(item: GroupAllocationView) {
		const fact = Math.max(item.factShare ?? 0, 0);
		const target = Math.max(item.targetShare, 0);
		const scaleMax = Math.max(fact, target * 1.25, 1);

		return {
			factPercent: Math.min((fact / scaleMax) * 100, 100),
			targetPercent: Math.min((target / scaleMax) * 100, 100)
		};
	}

	onMount(() => {
		void ensureUserSettings();
	});
</script>

{#snippet body()}
	<div class="grid gap-4">
		<div class="flex flex-wrap items-center justify-between gap-2">
			<div class="flex flex-wrap items-center gap-2">
				<span class="flex items-center gap-2 text-base font-semibold">
					<Scale class="size-5 text-primary" aria-hidden="true" />
					{#if href}
						<!-- eslint-disable-next-line svelte/no-navigation-without-resolve -->
						<a {href} class="after:absolute after:inset-0 focus-visible:outline-none">
							Распределение дохода
						</a>
					{:else}
						<span>Распределение дохода</span>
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

			<div class="flex items-center gap-2">
				<span class="text-xs text-muted-foreground tabular-nums sm:text-sm">
					{ratioTitle}
				</span>
				<span class="text-xs text-muted-foreground sm:hidden">·</span>
				<span class="text-xs text-muted-foreground capitalize sm:text-sm">
					{monthLabel}
				</span>
				<button
					type="button"
					onclick={() => (settingsOpen = true)}
					aria-label="Настроить пропорции бюджета"
					class="relative z-10 inline-flex items-center gap-1.5 rounded-lg border border-border/60 bg-background/60 px-2.5 py-1 text-xs font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
				>
					<Settings2 class="size-3.5" aria-hidden="true" />
					<span>Настроить</span>
				</button>
			</div>
		</div>

		{#if helpOpen}
			<div class="grid gap-2.5 rounded-lg border bg-muted/50 p-4 text-sm">
				<p class="text-xs font-medium tracking-wide text-muted-foreground uppercase">
					Как распределяется доход
				</p>

				<ul class="grid gap-2.5 sm:grid-cols-3">
					<li class="flex items-start gap-2.5">
						<GroupDot group="needs" class="mt-1" />
						<div class="grid gap-0.5">
							<span class="font-semibold text-foreground">
								{currentTargets.needs}% — {CATEGORY_GROUP_MAP.needs.label}
							</span>
							<span class="text-xs text-muted-foreground">Жильё, еда, транспорт</span>
						</div>
					</li>
					<li class="flex items-start gap-2.5">
						<GroupDot group="wants" class="mt-1" />
						<div class="grid gap-0.5">
							<span class="font-semibold text-foreground">
								{currentTargets.wants}% — {CATEGORY_GROUP_MAP.wants.label}
							</span>
							<span class="text-xs text-muted-foreground">Кафе, покупки, отдых</span>
						</div>
					</li>
					<li class="flex items-start gap-2.5">
						<GroupDot group="future" class="mt-1" />
						<div class="grid gap-0.5">
							<span class="font-semibold text-foreground">
								{currentTargets.future}% — {CATEGORY_GROUP_MAP.future.label}
							</span>
							<span class="text-xs text-muted-foreground">Накопления и подушка</span>
						</div>
					</li>
				</ul>

				<p class="text-xs text-muted-foreground italic">
					Это ориентир: сравните свои траты за месяц с этими долями.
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
				<div class="grid content-start gap-3 rounded-lg border bg-muted/25 p-4">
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
				Пропорции — ориентир, а не запрет. Изменить их можно в «Настройках».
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

<AllocationSettingsDialog
	bind:open={settingsOpen}
	initial={{
		needs: currentTargets.needs,
		wants: currentTargets.wants,
		future: currentTargets.future,
		periodStartDay: $userSettings.period_start_day
	}}
	onsaved={onupdated}
/>
