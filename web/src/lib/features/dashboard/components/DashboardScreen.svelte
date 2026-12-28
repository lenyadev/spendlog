<script lang="ts">
	import { goto } from '$app/navigation';
	import { Plus } from '@lucide/svelte';
	import PeriodPicker from '#lib/shared/components/PeriodPicker.svelte';
	import InsightsCard from '#lib/shared/components/InsightsCard.svelte';
	import BudgetSplitCard from '#lib/features/budget/components/BudgetSplitCard.svelte';
	import TransactionForm from '#lib/features/transactions/components/TransactionForm.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { DashboardState } from '../dashboard.svelte.js';
	import DashboardKpiRow from './DashboardKpiRow.svelte';
	import RecentTransactionsCard from './RecentTransactionsCard.svelte';

	const dash = new DashboardState();
	let txFormOpen = $state(false);
</script>

<div class="flex flex-col gap-7">
	<header class="flex items-start justify-between gap-4">
		<div>
			<h1 class="text-4xl font-bold tracking-tight text-foreground">Обзор</h1>
			<p class="mt-1.5 text-base text-muted-foreground">
				Финансовая картина и дневной ориентир на текущий период
			</p>
		</div>

		<div class="flex items-center gap-3">
			{#if dash.app.ready}
				<PeriodPicker bind:value={dash.month} />
			{/if}

			<Button
				class="h-11 gap-2 rounded-xl px-4.5 text-[15px] font-semibold"
				onclick={() => (txFormOpen = true)}
			>
				<Plus class="size-4.5" />
				<span>Добавить операцию</span>
			</Button>
		</div>
	</header>

	{#if dash.error}
		<div
			class="flex items-center justify-between rounded-2xl border border-destructive/30 bg-destructive/10 px-5 py-4 text-base font-medium text-destructive backdrop-blur-md"
			role="alert"
		>
			<span>{dash.error}</span>
			<Button variant="ghost" onclick={() => dash.load()}>Повторить</Button>
		</div>
	{/if}

	<DashboardKpiRow
		income={dash.income}
		expense={dash.expense}
		balance={dash.balance}
		dailyAllowance={dash.dailyAllowance}
		daysLeft={dash.daysLeft}
		expenseDeltaPercent={dash.deltaPercent}
	/>

	<div class="grid grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)] items-start gap-5">
		<div class="flex min-w-0 flex-col gap-5">
			<BudgetSplitCard
				allocation={dash.allocation}
				settings={dash.app.settings}
				oneditplan={() => void goto('/settings')}
			/>

			<InsightsCard items={dash.insights} layout="stack" defaultOpen={true} />
		</div>

		<RecentTransactionsCard items={dash.recentTransactions} categoryById={dash.app.categoryById} />
	</div>
</div>

{#if txFormOpen}
	<TransactionForm
		categories={dash.app.categories}
		onsaved={dash.load}
		onclose={() => (txFormOpen = false)}
	/>
{/if}
