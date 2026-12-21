<script lang="ts">
	import { ArrowLeftRight, ChartColumn, ChartPie } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import AllocationCard from '#components/AllocationCard.svelte';
	import AnalyticsBreakdown from '#components/AnalyticsBreakdown.svelte';
	import AnalyticsFiltersBar from '#components/AnalyticsFiltersBar.svelte';
	import EmptyState from '#components/EmptyState.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import PeriodComparisonCard from '#components/PeriodComparisonCard.svelte';
	import TopExpensesCard from '#components/TopExpensesCard.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import type { TransactionType } from '#lib/api/transactions.js';
	import { AnalyticsState } from '#lib/state/analytics.svelte.js';
	import { monthStartDate, todayDate } from '#lib/dates.js';

	type AnalyticsTab = 'overview' | 'breakdown';

	const stateAnalytics = new AnalyticsState();

	let activeTab = $state<AnalyticsTab>('overview');
	let dateFrom = $state(monthStartDate());
	let dateTo = $state(todayDate());
	let type = $state<TransactionType>('expense');

	const invalidPeriod = $derived(!dateFrom || !dateTo || dateFrom > dateTo);
	const isMonthPeriod = $derived(
		dateFrom.endsWith('-01') && dateFrom.slice(0, 7) === dateTo.slice(0, 7)
	);

	$effect(() => {
		if (!invalidPeriod) {
			void stateAnalytics.load(dateFrom, dateTo, type);
		}
	});
</script>

<svelte:head>
	<title>Аналитика · Spendlog</title>
</svelte:head>

<div class="grid gap-4 md:gap-6">
	<PageHeader title="Аналитика" subtitle="Динамика трат и структура расходов" />

	<div
		role="tablist"
		aria-label="Разделы аналитики"
		class="relative grid w-full grid-cols-2 rounded-xl bg-muted/70 p-1 sm:mx-auto sm:w-[380px]"
	>
		<div
			aria-hidden="true"
			class="pointer-events-none absolute inset-y-1 left-1 w-[calc(50%-0.25rem)] rounded-lg bg-card shadow-sm ring-1 ring-border/60 transition-transform duration-200 ease-out {activeTab ===
			'breakdown'
				? 'translate-x-full'
				: 'translate-x-0'}"
		></div>

		<button
			type="button"
			role="tab"
			aria-selected={activeTab === 'overview'}
			onclick={() => (activeTab = 'overview')}
			class="relative z-10 flex items-center justify-center gap-2 rounded-lg py-2 text-sm font-medium tracking-tight transition-colors duration-150 {activeTab ===
			'overview'
				? 'text-foreground'
				: 'text-muted-foreground hover:text-foreground/80'}"
		>
			<ArrowLeftRight class="size-4" strokeWidth={1.75} aria-hidden="true" />
			<span>Сравнение и топ</span>
		</button>

		<button
			type="button"
			role="tab"
			aria-selected={activeTab === 'breakdown'}
			onclick={() => (activeTab = 'breakdown')}
			class="relative z-10 flex items-center justify-center gap-2 rounded-lg py-2 text-sm font-medium tracking-tight transition-colors duration-150 {activeTab ===
			'breakdown'
				? 'text-foreground'
				: 'text-muted-foreground hover:text-foreground/80'}"
		>
			<ChartPie class="size-4" strokeWidth={1.75} aria-hidden="true" />
			<span>По категориям</span>
		</button>
	</div>

	{#if activeTab === 'overview'}
		{#if stateAnalytics.loading}
			<ListSkeleton rows={4} />
		{:else}
			{#if !invalidPeriod && type === 'expense' && !stateAnalytics.groupFilter && isMonthPeriod && stateAnalytics.allocation}
				<AllocationCard
					report={stateAnalytics.allocation}
					onupdated={() => stateAnalytics.load(dateFrom, dateTo, type)}
				/>
			{/if}

			{#if stateAnalytics.comparison}
				<div class="grid items-start gap-4 lg:grid-cols-2">
					<PeriodComparisonCard comparison={stateAnalytics.comparison} />
					<TopExpensesCard items={stateAnalytics.comparison.top_expenses} />
				</div>
			{/if}
		{/if}
	{:else}
		<Card.Root>
			<Card.Content class="grid gap-4">
				<AnalyticsFiltersBar
					bind:type
					bind:groupFilter={stateAnalytics.groupFilter}
					bind:dateFrom
					bind:dateTo
				/>

				{#if invalidPeriod}
					<Alert
						message="Проверьте период: дата начала должна быть не позже даты конца"
						kind="warning"
					/>
				{:else}
					<Alert message={stateAnalytics.error} />

					{#if stateAnalytics.loading}
						<ListSkeleton rows={5} />
					{:else if stateAnalytics.report && stateAnalytics.rows.length === 0}
						<EmptyState
							icon={ChartColumn}
							title="За выбранный период операций нет"
							description="Измените даты, группу или тип операций"
						/>
					{:else if stateAnalytics.report}
						<AnalyticsBreakdown
							rows={stateAnalytics.rows}
							total={stateAnalytics.filteredTotal}
							categoryIcons={stateAnalytics.categoryIcons}
						/>
					{/if}
				{/if}
			</Card.Content>
		</Card.Root>
	{/if}
</div>
