<script lang="ts">
	import { onMount } from 'svelte';
	import { Pencil, Trash } from '@lucide/svelte';
	import { fade, slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import Alert from '#components/Alert.svelte';
	import CategoryLimitsSection from '#components/CategoryLimitsSection.svelte';
	import ConfirmDialog from '#components/ConfirmDialog.svelte';
	import LimitForm from '#components/LimitForm.svelte';
	import LimitMeter from '#components/LimitMeter.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Skeleton } from '#lib/components/ui/skeleton/index.js';
	import * as Card from '#lib/components/ui/card/index.js';
	import type { BudgetLimitItem } from '#lib/api/budgets.js';
	import { BudgetsState } from '#lib/state/budgets.svelte.js';
	import { formatMonth } from '#lib/dates.js';

	const budgetsState = new BudgetsState();

	let editingOverall = $state(false);
	let deleteOpen = $state(false);
	let deleteTarget = $state<'overall' | BudgetLimitItem | null>(null);
	let removing = $state(false);
	let deleteError = $state('');

	onMount(() => {
		void budgetsState.load();
	});

	async function handleSaveOverall(amount: string, rollover: boolean) {
		await budgetsState.saveOverall({ amount, period_type: 'month', rollover });
		editingOverall = false;
	}

	function askDeleteOverall() {
		deleteError = '';
		deleteTarget = 'overall';
		deleteOpen = true;
	}

	function askDeleteCategory(item: BudgetLimitItem) {
		deleteError = '';
		deleteTarget = item;
		deleteOpen = true;
	}

	const deleteTitle = $derived(
		deleteTarget === 'overall'
			? 'Удалить лимит на месяц?'
			: `Удалить ограничение для «${deleteTarget?.category_name ?? 'лимита'}»?`
	);
	const deleteDescription = $derived(
		deleteTarget === 'overall'
			? 'Контроль общего остатка отключится, пока вы не зададите новую сумму.'
			: 'Отслеживание расхода по этому лимиту отключится, но операции сохранятся.'
	);

	async function confirmDelete() {
		if (!deleteTarget) return;
		deleteError = '';
		removing = true;
		try {
			if (deleteTarget === 'overall') {
				await budgetsState.removeOverall();
				editingOverall = false;
			} else if (deleteTarget.period_type === 'month' && deleteTarget.category_id !== null) {
				await budgetsState.removeCategory(deleteTarget.category_id);
			} else {
				await budgetsState.removeFlexible(deleteTarget.id);
			}
			deleteOpen = false;
			deleteTarget = null;
		} catch {
			deleteError = 'Не удалось удалить';
		} finally {
			removing = false;
		}
	}
</script>

<svelte:head>
	<title>Лимит · Spendlog</title>
</svelte:head>

<div class="grid gap-4 md:gap-6">
	<div class="flex flex-wrap items-start justify-between gap-4 sm:items-center">
		<PageHeader
			title="Лимит"
			subtitle={budgetsState.month
				? `${formatMonth(budgetsState.month)}: контроль расходов`
				: 'Контроль расходов за месяц'}
		/>

		{#if budgetsState.hasOverallLimit && !editingOverall}
			<div in:fade={{ duration: 150 }}>
				<Button class="gap-2" variant="secondary" onclick={() => (editingOverall = true)}>
					<Pencil class="size-4" />
					Изменить лимит на месяц
				</Button>
			</div>
		{/if}
	</div>

	<Alert message={budgetsState.error} />

	{#if budgetsState.loading}
		<Skeleton class="h-36 w-full rounded-xl" />
		<Skeleton class="h-48 w-full rounded-xl" />
	{:else if budgetsState.overview}
		<Card.Root>
			<Card.Content class="grid gap-5">
				{#if budgetsState.overall}
					<LimitMeter usage={budgetsState.overall} />
				{:else}
					<p class="text-sm text-muted-foreground">
						Бюджет на {formatMonth(budgetsState.overview.month).toLowerCase()} пока не задан — укажите
						сумму, чтобы следить за остатком.
					</p>
				{/if}

				{#if !budgetsState.hasOverallLimit || editingOverall}
					<div
						class={budgetsState.hasOverallLimit
							? 'grid gap-4 border-t border-border/60 pt-4'
							: 'grid gap-4'}
						transition:slide={{ duration: 250, easing: cubicOut }}
					>
						<LimitForm
							current={budgetsState.overall?.limit ?? null}
							currentRollover={budgetsState.overall?.rollover ?? false}
							onsubmit={handleSaveOverall}
							oncancel={budgetsState.hasOverallLimit ? () => (editingOverall = false) : undefined}
						/>

						{#if budgetsState.hasOverallLimit}
							<div class="border-t border-border/60 pt-3">
								<Button
									type="button"
									variant="ghost"
									size="sm"
									class="gap-2 text-destructive hover:bg-destructive/10 hover:text-destructive"
									onclick={askDeleteOverall}
								>
									<Trash class="size-4" />
									Удалить
								</Button>
							</div>
						{/if}
					</div>
				{/if}
			</Card.Content>
		</Card.Root>

		<CategoryLimitsSection
			items={budgetsState.categoryLimits}
			flexibleItems={budgetsState.flexibleLimits}
			categories={budgetsState.categories}
			availableCategories={budgetsState.availableCategories}
			onsave={(categoryId, input) => budgetsState.saveCategory(categoryId, input)}
			oncreatecustom={(input) => budgetsState.createCustom(input)}
			onaskdelete={askDeleteCategory}
		/>
	{/if}
</div>

<ConfirmDialog
	bind:open={deleteOpen}
	title={deleteTitle}
	description={deleteDescription}
	busy={removing}
	error={deleteError}
	onconfirm={confirmDelete}
/>
