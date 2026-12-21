<script lang="ts">
	import { onMount } from 'svelte';
	import { Gauge, Clock, Plus, TrendingDown, TrendingUp, Wallet } from '@lucide/svelte';
	import { SvelteMap } from 'svelte/reactivity';
	import Alert from '#components/Alert.svelte';
	import LimitMeter from '#components/LimitMeter.svelte';
	import TransactionListItem from '#components/TransactionListItem.svelte';
	import TransactionFormDialog from '#components/TransactionFormDialog.svelte';
	import CountUp from '#components/CountUp.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Skeleton } from '#lib/components/ui/skeleton/index.js';
	import * as Card from '#lib/components/ui/card/index.js';
	import type { CategoryIcon } from '#lib/api/categories.js';
	import { DashboardState } from '#lib/state/dashboard.svelte.js';
	import { formatMonth, monthStartDate } from '#lib/dates.js';
	import { resolve } from '$app/paths';
	import AllocationCard from '#components/AllocationCard.svelte';
	import InsightList from '#components/InsightList.svelte';

	const dash = new DashboardState();
	let createOpen = $state(false);

	const categoryIcons = $derived(
		new SvelteMap<number, CategoryIcon | null>(dash.categories.map((c) => [c.id, c.icon ?? null]))
	);

	onMount(() => {
		void dash.load();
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
				<p class="text-xs text-muted-foreground">{label}</p>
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

	<Alert message={dash.error} kind="warning" />

	{#if dash.loading}
		<div role="status" aria-label="Загрузка" class="grid gap-4">
			<div class="grid gap-3 sm:grid-cols-3">
				<Skeleton class="h-[74px] rounded-lg" />
				<Skeleton class="h-[74px] rounded-lg" />
				<Skeleton class="h-[74px] rounded-lg" />
			</div>
			<Skeleton class="h-48 rounded-lg" />
			<Skeleton class="h-64 rounded-lg" />
		</div>
	{:else}
		<div class="grid gap-3 sm:grid-cols-3">
			<div class="rise">
				{@render stat(
					'Доходы',
					dash.income,
					'text-success',
					TrendingUp,
					'bg-success/10 text-success'
				)}
			</div>
			<div class="rise [animation-delay:70ms]">
				{@render stat(
					'Расходы',
					dash.expense,
					'text-destructive',
					TrendingDown,
					'bg-destructive/10 text-destructive'
				)}
			</div>
			<div class="rise [animation-delay:140ms]">
				{@render stat(
					'Баланс',
					dash.balance,
					dash.balanceNegative ? 'text-destructive' : '',
					Wallet,
					dash.balanceNegative ? 'bg-destructive/10 text-destructive' : 'bg-primary/10 text-primary'
				)}
			</div>
		</div>

		{#if dash.insights.length > 0}
			<div class="rise [animation-delay:180ms]">
				<InsightList insights={dash.insights} />
			</div>
		{/if}

		{#if dash.usage}
			<a
				href={resolve('/(protected)/limit')}
				class="rise group block rounded-xl transition-transform duration-200 [animation-delay:210ms] hover:-translate-y-0.5 focus-visible:outline-none"
			>
				<Card.Root
					class="transition-colors group-hover:border-primary/40 group-hover:shadow-md group-focus-visible:ring-2 group-focus-visible:ring-ring"
				>
					<Card.Header>
						<Card.Title class="flex items-center gap-2">
							<Gauge class="size-5 text-primary" aria-hidden="true" />
							Лимит на месяц
						</Card.Title>
					</Card.Header>
					<Card.Content class="grid gap-4">
						<LimitMeter usage={dash.usage} />
					</Card.Content>
				</Card.Root>
			</a>
		{/if}
		{#if dash.allocation}
			<div class="rise [animation-delay:260ms]">
				<AllocationCard
					report={dash.allocation}
					href={resolve('/(protected)/analytics')}
					onupdated={() => dash.load()}
				/>
			</div>
		{/if}

		<Card.Root
			class="rise relative transition-all duration-200 [animation-delay:280ms] hover:-translate-y-0.5 hover:border-primary/40 hover:shadow-md"
		>
			<Card.Header>
				<Card.Title class="flex items-center gap-2">
					<Clock class="size-5 text-primary" aria-hidden="true" />
					<a
						href={resolve('/(protected)/transactions')}
						class="after:absolute after:inset-0 focus-visible:outline-none"
					>
						Последние операции
					</a>
				</Card.Title>
				<Card.Action>
					<span
						class="px-2.5 py-1 text-xs font-medium text-muted-foreground group-hover:text-foreground"
					>
						Все
					</span>
				</Card.Action>
			</Card.Header>
			<Card.Content>
				{#if dash.recent.length === 0}
					<div class="grid justify-items-start gap-3">
						<p class="text-muted-foreground">Операций пока нет</p>
						<Button size="sm" class="relative z-10" onclick={() => (createOpen = true)}>
							Добавить первую
						</Button>
					</div>
				{:else}
					<div class="divide-y divide-border">
						{#each dash.recent as t (t.id)}
							<TransactionListItem
								transaction={t}
								categoryName={dash.categoryNames.get(t.category_id)}
								categoryIcon={categoryIcons.get(t.category_id) ?? null}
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

<TransactionFormDialog
	bind:open={createOpen}
	categories={dash.categories}
	onsave={(input) => dash.create(input)}
/>
