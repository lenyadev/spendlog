<script lang="ts">
	import { ArrowUpRight, ArrowDownLeft, Wallet, TrendingUp } from '@lucide/svelte';
	import AnimatedMoney from '#lib/shared/components/AnimatedMoney.svelte';

	interface Props {
		income: number;
		expense: number;
		balance: number;
		dailyPace: number;
		expenseDeltaPercent?: number | null;
		paceCaption?: string;
	}

	let {
		income,
		expense,
		balance,
		dailyPace,
		expenseDeltaPercent = null,
		paceCaption = 'Средний расход за день'
	}: Props = $props();
</script>

<div class="grid grid-cols-4 gap-5">
	<!-- Доходы -->
	<div class="apple-glass apple-glass-interactive flex flex-col justify-between rounded-2xl p-6">
		<div class="flex items-center gap-3">
			<div
				class="flex size-10 shrink-0 items-center justify-center rounded-full bg-primary/15 text-success"
			>
				<ArrowUpRight class="size-5" />
			</div>
			<span class="text-base font-medium text-muted-foreground">Доходы</span>
		</div>

		<div class="mt-4">
			<p class="text-2xl font-bold tracking-tight whitespace-nowrap text-success tabular-nums">
				<AnimatedMoney value={income} />
			</p>
			<p class="mt-1.5 truncate text-sm text-muted-foreground">За выбранный период</p>
		</div>
	</div>

	<!-- Расходы -->
	<div class="apple-glass apple-glass-interactive flex flex-col justify-between rounded-2xl p-6">
		<div class="flex items-center gap-3">
			<div
				class="flex size-10 shrink-0 items-center justify-center rounded-full bg-destructive/15 text-expense"
			>
				<ArrowDownLeft class="size-5" />
			</div>
			<span class="text-base font-medium text-muted-foreground">Расходы</span>
		</div>

		<div class="mt-4">
			<p class="text-2xl font-bold tracking-tight whitespace-nowrap text-expense tabular-nums">
				<AnimatedMoney value={expense} />
			</p>
			<p class="mt-1.5 truncate text-sm text-muted-foreground tabular-nums">
				{#if expenseDeltaPercent !== null}
					{expenseDeltaPercent > 0
						? `+${expenseDeltaPercent}%`
						: `−${Math.abs(expenseDeltaPercent)}%`} к прошлому периоду
				{:else}
					За выбранный период
				{/if}
			</p>
		</div>
	</div>

	<!-- Баланс -->
	<div class="apple-glass apple-glass-interactive flex flex-col justify-between rounded-2xl p-6">
		<div class="flex items-center gap-3">
			<div
				class="flex size-10 shrink-0 items-center justify-center rounded-full bg-primary/15 text-success"
			>
				<Wallet class="size-5" />
			</div>
			<span class="text-base font-medium text-muted-foreground">Баланс</span>
		</div>

		<div class="mt-4">
			<p
				class={[
					'text-2xl font-bold tracking-tight whitespace-nowrap tabular-nums',
					balance < 0 ? 'text-expense' : 'text-foreground'
				]}
			>
				<AnimatedMoney value={balance} />
			</p>
			<p class="mt-1.5 truncate text-sm text-muted-foreground">Доходы минус расходы</p>
		</div>
	</div>

	<!-- Темп расходов -->
	<div class="apple-glass apple-glass-interactive flex flex-col justify-between rounded-2xl p-6">
		<div class="flex items-center gap-3">
			<div
				class="flex size-10 shrink-0 items-center justify-center rounded-full bg-secondary/80 text-foreground"
			>
				<TrendingUp class="size-5" />
			</div>
			<span class="text-base font-medium text-muted-foreground">Темп расходов</span>
		</div>

		<div class="mt-4">
			<p class="text-2xl font-bold tracking-tight whitespace-nowrap text-foreground tabular-nums">
				<AnimatedMoney value={dailyPace} suffix=" / день" />
			</p>
			<p class="mt-1.5 truncate text-sm text-muted-foreground tabular-nums">
				{paceCaption}
			</p>
		</div>
	</div>
</div>
