<script lang="ts">
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { Gauge, History, Plus, TrendingDown, TrendingUp, Wallet } from '@lucide/svelte';
	import Alert from '#components/Alert.svelte';
	import LimitMeter from '#components/LimitMeter.svelte';
	import TransactionListItem from '#components/TransactionListItem.svelte';
	import TransactionForm from '#components/TransactionForm.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import * as Card from '#lib/components/ui/card/index.js';
	import * as Dialog from '#lib/components/ui/dialog/index.js';
	import { getCurrentUsage, type LimitUsage } from '#lib/api/limits.js';
	import { getCategoriesReport } from '#lib/api/reports.js';
	import {
		listTransactions,
		createTransaction,
		type Transaction,
		type TransactionInput
	} from '#lib/api/transactions.js';
	import { listCategories, type Category } from '#lib/api/categories.js';
	import { fromCents, toCents } from '#lib/money.js';
	import { formatMonth, monthStartDate, todayDate } from '#lib/dates.js';
	import { Skeleton } from '#lib/components/ui/skeleton/index.js';
	import CountUp from '#components/CountUp.svelte';
	import { resolve } from '$app/paths';
	import PageHeader from '#components/PageHeader.svelte';

	let usage = $state<LimitUsage | null>(null);
	let expense = $state<string | null>(null);
	let income = $state<string | null>(null);
	let recent = $state<Transaction[]>([]);
	let categories = $state<Category[]>([]);
	let loading = $state(true);
	let error = $state('');
	let createOpen = $state(false);

	const categoryNames = $derived(new Map(categories.map((c) => [c.id, c.name])));
	const balance = $derived(
		income !== null && expense !== null ? fromCents(toCents(income) - toCents(expense)) : null
	);
	const balanceNegative = $derived(!!balance?.startsWith('-'));

	async function loadDashboard(silent = false) {
		if (!silent) loading = true;
		error = '';

		const period = {
			date_from: monthStartDate(),
			date_to: todayDate()
		};

		const results = await Promise.allSettled([
			getCurrentUsage(),
			getCategoriesReport({ ...period, type: 'expense' }),
			getCategoriesReport({ ...period, type: 'income' }),
			listTransactions({ limit: 5 }),
			listCategories()
		]);

		if (results[0].status === 'fulfilled') usage = results[0].value;
		if (results[1].status === 'fulfilled') expense = results[1].value.total;
		if (results[2].status === 'fulfilled') income = results[2].value.total;
		if (results[3].status === 'fulfilled') recent = results[3].value.items;
		if (results[4].status === 'fulfilled') categories = results[4].value;

		if (results.some((r) => r.status === 'rejected')) {
			error = 'Часть данных не удалось загрузить';
		}
		loading = false;
	}

	async function handleCreate(input: TransactionInput) {
		await createTransaction(input);
		createOpen = false;
		toast.success('Операция добавлена');
		await loadDashboard(true);
	}

	onMount(() => {
		void loadDashboard();
	});
</script>

{#snippet stat(
	label: string,
	value: string | null,
	tone: string,
	Icon: typeof Wallet,
	iconTone: string
)}
	<Card.Root class="gap-0 py-4">
		<Card.Content class="flex flex-row items-center gap-3 px-4">
			<div class="flex size-9 shrink-0 items-center justify-center rounded-full {iconTone}">
				<Icon class="size-4" aria-hidden="true" />
			</div>
			<div class="min-w-0">
				<p class="text-muted-foreground text-xs">{label}</p>
				<p class="truncate text-lg font-semibold tabular-nums sm:text-xl {tone}">
					{#if value === null}—{:else}<CountUp {value} />{/if}
				</p>
			</div>
		</Card.Content>
	</Card.Root>
{/snippet}

<svelte:head>
	<title>Обзор · Spendlog</title>
</svelte:head>

<div class="grid gap-4 md:gap-6">
	<PageHeader title="Обзор" subtitle={formatMonth(monthStartDate())}>
		{#snippet actions()}
			<Button class="hidden md:inline-flex" onclick={() => (createOpen = true)}>
				<Plus class="size-4" aria-hidden="true" />
				Добавить операцию
			</Button>
		{/snippet}
	</PageHeader>

	<Alert message={error} kind="warning" />

	{#if loading}
		<div role="status" aria-label="Загрузка" class="grid gap-4">
			<div class="grid gap-3 sm:grid-cols-3">
				<Skeleton class="h-[74px] rounded-xl" />
				<Skeleton class="h-[74px] rounded-xl" />
				<Skeleton class="h-[74px] rounded-xl" />
			</div>
			<Skeleton class="h-48 rounded-xl" />
			<Skeleton class="h-64 rounded-xl" />
		</div>
	{:else}
		<div class="grid gap-3 sm:grid-cols-3">
			<div class="rise">
				{@render stat('Доходы', income, 'text-success', TrendingUp, 'bg-success/10 text-success')}
			</div>
			<div class="rise [animation-delay:70ms]">
				{@render stat(
					'Расходы',
					expense,
					'text-destructive',
					TrendingDown,
					'bg-destructive/10 text-destructive'
				)}
			</div>
			<div class="rise [animation-delay:140ms]">
				{@render stat(
					'Баланс',
					balance,
					balanceNegative ? 'text-destructive' : '',
					Wallet,
					balanceNegative ? 'bg-destructive/10 text-destructive' : 'bg-primary/10 text-primary'
				)}
			</div>
		</div>

		{#if usage}
			<a
				href={resolve('/(protected)/limit')}
				class="rise group block rounded-xl transition-transform duration-200 [animation-delay:210ms] hover:-translate-y-0.5 focus-visible:outline-none"
			>
				<Card.Root
					class="group-hover:border-primary/40 group-focus-visible:ring-ring transition-colors group-hover:shadow-md group-focus-visible:ring-2"
				>
					<Card.Header>
						<Card.Title class="flex items-center gap-2">
							<Gauge class="text-primary size-5" aria-hidden="true" />
							Лимит на месяц
						</Card.Title>
					</Card.Header>
					<Card.Content class="grid gap-4">
						<LimitMeter {usage} />
						{#if usage.limit === null}
							<div>
								<span
									class="bg-primary text-primary-foreground inline-flex h-8 items-center justify-center rounded-md px-3 text-xs font-medium shadow-xs"
								>
									Задать лимит
								</span>
							</div>
						{/if}
					</Card.Content>
				</Card.Root>
			</a>
		{/if}

		<Card.Root
			class="rise hover:border-primary/40 relative transition-all duration-200 [animation-delay:280ms] hover:-translate-y-0.5 hover:shadow-md"
		>
			<Card.Header>
				<Card.Title class="flex items-center gap-2">
					<History class="text-primary size-5" aria-hidden="true" />
					<a
						href={resolve('/(protected)/transactions')}
						class="after:absolute after:inset-0 focus-visible:outline-none"
					>
						Последние операции
					</a>
				</Card.Title>
				<Card.Action>
					<span
						class="text-muted-foreground group-hover:text-foreground px-2.5 py-1 text-xs font-medium"
					>
						Все
					</span>
				</Card.Action>
			</Card.Header>
			<Card.Content>
				{#if recent.length === 0}
					<div class="grid justify-items-start gap-3">
						<p class="text-muted-foreground">Операций пока нет</p>
						<span
							class="bg-primary text-primary-foreground inline-flex h-8 items-center justify-center rounded-md px-3 text-xs font-medium shadow-xs"
						>
							Добавить первую
						</span>
					</div>
				{:else}
					<div class="divide-border divide-y">
						{#each recent as t (t.id)}
							<TransactionListItem
								transaction={t}
								categoryName={categoryNames.get(t.category_id)}
							/>
						{/each}
					</div>
				{/if}
			</Card.Content>
		</Card.Root>
	{/if}
</div>

<Button
	size="icon"
	aria-label="Добавить операцию"
	onclick={() => (createOpen = true)}
	class="fixed right-4 bottom-[calc(4.5rem+env(safe-area-inset-bottom))] z-30 size-13 rounded-full shadow-lg md:hidden"
>
	<Plus class="size-6" />
</Button>

<!-- Шторка / модалка добавления операции -->
<Dialog.Root bind:open={createOpen}>
	<Dialog.Content
		class="max-h-[92dvh] overflow-y-auto max-sm:top-auto max-sm:bottom-0 max-sm:max-w-full max-sm:translate-y-0 max-sm:rounded-t-2xl max-sm:rounded-b-none max-sm:pb-[calc(1.25rem+env(safe-area-inset-bottom))] sm:max-w-lg"
	>
		<div class="bg-muted mx-auto -mt-2 mb-1 h-1 w-10 rounded-full sm:hidden"></div>
		<Dialog.Header class="text-left">
			<Dialog.Title class="text-xl font-semibold tracking-tight">Новая операция</Dialog.Title>
		</Dialog.Header>
		<TransactionForm
			{categories}
			submitLabel="Добавить"
			onsubmit={handleCreate}
			oncancel={() => (createOpen = false)}
		/>
	</Dialog.Content>
</Dialog.Root>
