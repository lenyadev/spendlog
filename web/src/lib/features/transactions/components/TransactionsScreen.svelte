<script lang="ts">
	import { Plus } from '@lucide/svelte';
	import type { Schemas } from '#lib/api/client.js';
	import PeriodPicker from '#lib/shared/components/PeriodPicker.svelte';
	import { Button } from '#lib/shared/ui/button/index.js';
	import { TransactionsState } from '../transactions.svelte.js';
	import TransactionFilters from './TransactionFilters.svelte';
	import TransactionsTable from './TransactionsTable.svelte';
	import TransactionForm from './TransactionForm.svelte';
	import ConfirmDeleteDialog from '#lib/shared/components/ConfirmDeleteDialog.svelte';
	import ScreenSkeleton from '#lib/shared/components/ScreenSkeleton.svelte';

	const tx = new TransactionsState();
	let formOpen = $state(false);
	let deleteId = $state<number | null>(null);
	let editingTx = $state<Schemas['TransactionRead'] | null>(null);

	function confirmDelete() {
		if (deleteId !== null) tx.remove(deleteId);
		deleteId = null;
	}
</script>

<div class="flex flex-col gap-7">
	<header class="flex items-start justify-between gap-4">
		<div>
			<h1 class="text-4xl font-bold tracking-tight text-foreground">Операции</h1>
			<p class="mt-1.5 text-base text-muted-foreground">Все доходы и расходы за выбранный период</p>
		</div>

		<div class="flex items-center gap-3">
			{#if tx.startDay}
				<PeriodPicker bind:value={tx.month} />
			{/if}

			<Button
				class="h-11 gap-2 rounded-xl px-4.5 text-[15px] font-semibold text-white"
				onclick={() => (formOpen = true)}
			>
				<Plus class="size-4.5" />
				<span>Добавить операцию</span>
			</Button>
		</div>
	</header>

	<TransactionFilters {tx} />

	{#if tx.error}
		<div
			class="flex items-center justify-between rounded-2xl border border-destructive/30 bg-destructive/10 px-5 py-4 text-base font-medium text-destructive backdrop-blur-md"
			role="alert"
		>
			<span>{tx.error}</span>
			<Button variant="ghost" onclick={() => tx.reload()}>Повторить</Button>
		</div>
	{/if}

	{#if tx.groups.length > 0}
		<TransactionsTable
			{tx}
			onedit={(item) => (editingTx = item)}
			ondelete={(id) => (deleteId = id)}
		/>
	{/if}

	{#if tx.loading}
		<ScreenSkeleton variant="table" />
	{:else if !tx.filteredItems.length && !tx.error}
		<div
			class="apple-glass flex flex-col items-center justify-center rounded-2xl border-dashed py-14 text-center"
		>
			<p class="text-base font-semibold text-foreground">Операций за этот период нет</p>
			<p class="mt-1.5 text-sm font-medium text-muted-foreground">
				Добавьте первую операцию или сбросьте фильтры
			</p>
		</div>
	{:else if tx.items.length < tx.total}
		<Button
			class="apple-glass h-11 self-center rounded-xl px-6 text-[15px] font-semibold hover:bg-foreground/5"
			variant="ghost"
			onclick={() => tx.load(tx.items.length)}
		>
			Показать ещё
		</Button>
	{/if}
</div>

{#if formOpen || editingTx !== null}
	<TransactionForm
		categories={tx.categories}
		transaction={editingTx}
		onsaved={tx.reload}
		onclose={() => {
			formOpen = false;
			editingTx = null;
		}}
	/>
{/if}

<ConfirmDeleteDialog
	open={deleteId !== null}
	title="Удалить операцию?"
	onconfirm={confirmDelete}
	oncancel={() => (deleteId = null)}
/>
