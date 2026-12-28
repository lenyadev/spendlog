<script lang="ts">
	import { Plus } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import PeriodPicker from '#lib/shared/components/PeriodPicker.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import * as AlertDialog from '#lib/shared/ui/alert-dialog/index.js';
	import { BudgetState } from '../budget.svelte.js';
	import BudgetKpiRow from './BudgetKpiRow.svelte';
	import BudgetSplitCard from './BudgetSplitCard.svelte';
	import CategoryLimitsCard from './CategoryLimitsCard.svelte';
	import BudgetLimitForm from './BudgetLimitForm.svelte';
	import InsightsCard from '#lib/shared/components/InsightsCard.svelte';
	import ConfirmDeleteDialog from '#lib/shared/components/ConfirmDeleteDialog.svelte';

	const budget = new BudgetState();

	let formOpen = $state(false);
	let editingLimit = $state<Schemas['BudgetLimitItem'] | null>(null);
	let deleteTarget = $state<Schemas['BudgetLimitItem'] | null>(null);

	const allLimits = $derived([
		...(budget.overview?.categories ?? []),
		...(budget.overview?.flexible ?? [])
	]);
	const existingCategoryIds = $derived(
		(budget.overview?.categories ?? [])
			.map((c) => c.category_id)
			.filter((id): id is number => id !== null)
	);

	async function confirmDelete() {
		if (!deleteTarget) return;
		const target = deleteTarget;
		deleteTarget = null;
		if (target.period_type !== 'month') {
			await budget.deleteLimitById(target.id);
		} else if (target.category_id === null) {
			await budget.deleteOverall();
		} else {
			await budget.deleteCategoryLimit(target.category_id);
		}
	}
</script>

<div class="flex flex-col gap-7">
	<header class="flex items-start justify-between gap-4">
		<div>
			<h1 class="text-4xl font-bold tracking-tight text-foreground">Бюджет</h1>
			<p class="mt-1.5 text-base text-muted-foreground">
				Контроль расходов и распределение по категориям
			</p>
		</div>

		<div class="flex items-center gap-3">
			{#if budget.startDay}
				<PeriodPicker bind:value={budget.month} />
			{/if}

			<Button
				class="h-11 gap-2 rounded-xl px-4.5 text-[15px] font-semibold text-white"
				onclick={() => {
					editingLimit = null;
					formOpen = true;
				}}
			>
				<Plus class="size-4.5" />
				<span>Создать бюджет</span>
			</Button>
		</div>
	</header>

	{#if budget.error}
		<div
			class="flex items-center justify-between rounded-2xl border border-destructive/30 bg-destructive/10 px-5 py-4 text-base font-medium text-destructive backdrop-blur-md"
			role="alert"
		>
			<span>{budget.error}</span>
			<Button variant="ghost" onclick={() => budget.load()}>Повторить</Button>
		</div>
	{/if}

	<BudgetKpiRow
		totalLimit={budget.totalLimit}
		totalSpent={budget.totalSpent}
		totalRemaining={budget.totalRemaining}
		hasOverall={Boolean(budget.overview?.overall)}
		oneditoverall={() => {
			editingLimit = budget.overview!.overall;
			formOpen = true;
		}}
	/>

	<BudgetSplitCard allocation={budget.allocation} settings={budget.settings} />

	<CategoryLimitsCard
		limits={allLimits}
		categories={budget.categories}
		loading={budget.loading}
		onedit={(item) => {
			editingLimit = item;
			formOpen = true;
		}}
		ondelete={(item) => (deleteTarget = item)}
	/>

	<InsightsCard items={budget.insights} layout="grid" />
</div>

{#if formOpen}
	<BudgetLimitForm
		categories={budget.categories}
		{existingCategoryIds}
		editing={editingLimit}
		onsaveOverall={budget.upsertOverall}
		onsaveCategory={budget.upsertCategoryLimit}
		onsaveCustom={budget.createCustomLimit}
		onclose={() => {
			formOpen = false;
			editingLimit = null;
		}}
	/>
{/if}
<ConfirmDeleteDialog
	open={deleteTarget !== null}
	title="Удалить лимит?"
	description="Ограничение перестанет отслеживаться в текущем и следующих периодах."
	onconfirm={confirmDelete}
	oncancel={() => (deleteTarget = null)}
/>
