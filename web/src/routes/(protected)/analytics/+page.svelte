<script lang="ts">
	import { ChartColumn } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import AllocationCard from '#components/AllocationCard.svelte';
	import AnalyticsBreakdown from '#components/AnalyticsBreakdown.svelte';
	import AnalyticsFiltersBar from '#components/AnalyticsFiltersBar.svelte';
	import EmptyState from '#components/EmptyState.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import type { TransactionType } from '#lib/api/transactions.js';
	import { AnalyticsState } from '#lib/state/analytics.svelte.js';
	import { monthStartDate, todayDate } from '#lib/dates.js';

	const stateAnalytics = new AnalyticsState();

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
	<PageHeader title="Аналитика" subtitle="Куда уходят деньги за выбранный период" />

	{#if !invalidPeriod && !stateAnalytics.loading && type === 'expense' && !stateAnalytics.groupFilter && isMonthPeriod && stateAnalytics.allocation}
		<AllocationCard
			report={stateAnalytics.allocation}
			onupdated={() => stateAnalytics.load(dateFrom, dateTo, type)}
		/>
	{/if}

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
</div>
