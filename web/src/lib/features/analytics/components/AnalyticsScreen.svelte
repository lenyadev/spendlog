<script lang="ts">
	import PeriodPicker from '#lib/shared/components/PeriodPicker.svelte';
	import InsightsCard from '#lib/shared/components/InsightsCard.svelte';
	import BudgetSplitCard from '#lib/features/budget/components/BudgetSplitCard.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { AnalyticsState } from '../analytics.svelte.js';
	import SpendingTrendCard from './SpendingTrendCard.svelte';
	import CategoryDonutCard from './CategoryDonutCard.svelte';
	import TopExpensesCard from './TopExpensesCard.svelte';
	import SummaryKpiRow from '#lib/shared/components/SummaryKpiRow.svelte';
	import { goto } from '$app/navigation';
	import ExportReportControl from './ExportReportControl.svelte';

	const analytics = new AnalyticsState();
</script>

<div class="flex flex-col gap-7">
	<header class="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
		<div class="min-w-0">
			<h1 class="text-2xl font-bold tracking-tight text-foreground md:text-4xl">Аналитика</h1>
			<p class="mt-1.5 text-base text-muted-foreground">
				Сравнение периодов, структура расходов и топ трат
			</p>
		</div>

		<div class="flex flex-wrap items-center gap-2.5">
			{#if analytics.startDay}
				<PeriodPicker bind:value={analytics.month} />
			{/if}
			<ExportReportControl month={analytics.month} />
		</div>
	</header>

	{#if analytics.error}
		<div
			class="flex items-center justify-between rounded-2xl border border-destructive/30 bg-destructive/10 px-5 py-4 text-base font-medium text-destructive backdrop-blur-md"
			role="alert"
		>
			<span>{analytics.error}</span>
			<Button variant="ghost" onclick={() => analytics.load()}>Повторить</Button>
		</div>
	{/if}

	<SummaryKpiRow
		income={analytics.periodIncome}
		expense={analytics.currentSpent}
		balance={analytics.balance}
		dailyPace={analytics.dailyPace}
		expenseDeltaPercent={analytics.deltaPercent}
		paceCaption={analytics.paceDeltaPercent !== null
			? analytics.paceDeltaPercent === 0
				? `На уровне ${analytics.previousMonthGenitive}`
				: analytics.paceDeltaPercent < 0
					? `На ${Math.abs(analytics.paceDeltaPercent)}% ниже, чем в ${analytics.previousMonthGenitive}`
					: `На ${analytics.paceDeltaPercent}% выше, чем в ${analytics.previousMonthGenitive}`
			: 'Средний расход за день'}
	/>

	<div class="grid grid-cols-1 items-stretch gap-5 lg:grid-cols-[1.15fr_1fr]">
		<SpendingTrendCard series={analytics.dailySeries} />
		<CategoryDonutCard report={analytics.categoryReport} />
	</div>

	<div class="grid grid-cols-1 items-stretch gap-5 lg:grid-cols-[1.15fr_1fr]">
		<BudgetSplitCard
			allocation={analytics.allocation}
			settings={analytics.settings}
			oneditplan={() => void goto('/settings')}
		/>
		<TopExpensesCard items={analytics.comparison?.top_expenses ?? []} />
	</div>

	<InsightsCard
		title="Инсайты"
		items={analytics.insightEntries}
		layout="grid"
		emptyText="Недостаточно данных для сравнения с прошлым периодом."
	/>
</div>
