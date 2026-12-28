<script lang="ts">
	import { ArrowUpRight, ArrowDownLeft, Wallet } from '@lucide/svelte';
	import AnimatedMoney from '#lib/shared/components/AnimatedMoney.svelte';

	interface Props {
		income: number;
		expense: number;
		balance: number;
		dailyAllowance: number;
		daysLeft: number;
		expenseDeltaPercent?: number | null;
	}

	let {
		income,
		expense,
		balance,
		dailyAllowance,
		daysLeft,
		expenseDeltaPercent = null
	}: Props = $props();
</script>

<div class="flex flex-col gap-2.5 md:gap-5">
	<div class="grid grid-cols-3 gap-2 sm:gap-3.5 md:gap-5">
		<!-- Доходы -->
		<div
			class="apple-glass apple-glass-interactive flex flex-col justify-between rounded-xl p-3 md:rounded-2xl md:p-6"
		>
			<div class="flex items-center gap-1.5 md:gap-3">
				<div
					class="flex size-6 shrink-0 items-center justify-center rounded-full bg-primary/15 text-success md:size-10"
				>
					<ArrowUpRight class="size-3.5 md:size-5" />
				</div>
				<span class="truncate text-xs font-medium text-muted-foreground md:text-base">
					Доходы
				</span>
			</div>

			<p
				class="mt-2.5 truncate text-[15px] font-bold tracking-tight text-success tabular-nums sm:text-xl md:mt-4 md:text-3xl"
			>
				<AnimatedMoney value={income} />
			</p>
		</div>

		<!-- Расходы -->
		<div
			class="apple-glass apple-glass-interactive flex flex-col justify-between rounded-xl p-3 md:rounded-2xl md:p-6"
		>
			<div class="flex items-center justify-between gap-1.5">
				<div class="flex min-w-0 items-center gap-1.5 md:gap-3">
					<div
						class="flex size-6 shrink-0 items-center justify-center rounded-full bg-destructive/15 text-expense md:size-10"
					>
						<ArrowDownLeft class="size-3.5 md:size-5" />
					</div>
					<span class="truncate text-xs font-medium text-muted-foreground md:text-base">
						Расходы
					</span>
				</div>

				{#if expenseDeltaPercent !== null}
					<span
						class="hidden rounded-full bg-foreground/6 px-2.5 py-0.5 text-xs font-semibold text-muted-foreground tabular-nums lg:inline-block"
					>
						{expenseDeltaPercent > 0
							? `+${expenseDeltaPercent}%`
							: `−${Math.abs(expenseDeltaPercent)}%`} к прошлому
					</span>
				{/if}
			</div>

			<p
				class="mt-2.5 truncate text-[15px] font-bold tracking-tight text-expense tabular-nums sm:text-xl md:mt-4 md:text-3xl"
			>
				<AnimatedMoney value={expense} />
			</p>
		</div>

		<!-- Баланс -->
		<div
			class="apple-glass apple-glass-interactive flex flex-col justify-between rounded-xl p-3 md:rounded-2xl md:p-6"
		>
			<div class="flex items-center gap-1.5 md:gap-3">
				<div
					class="flex size-6 shrink-0 items-center justify-center rounded-full bg-primary/15 text-success md:size-10"
				>
					<Wallet class="size-3.5 md:size-5" />
				</div>
				<span class="truncate text-xs font-medium text-muted-foreground md:text-base">
					Баланс
				</span>
			</div>

			<div class="mt-2.5 md:mt-4">
				<p
					class={[
						'truncate text-[15px] font-bold tracking-tight tabular-nums sm:text-xl md:text-3xl',
						balance < 0 ? 'text-expense' : 'text-foreground'
					]}
				>
					<AnimatedMoney value={balance} />
				</p>

				<!-- На десктопе подпись внутри карточки Баланса -->
				<p class="mt-2 hidden text-sm font-medium text-muted-foreground tabular-nums md:block">
					{#if daysLeft > 0}
						Можно тратить в день:
						<strong class={['font-bold', dailyAllowance > 0 ? 'text-success' : 'text-expense']}>
							<AnimatedMoney value={dailyAllowance} />
						</strong>
					{:else}
						Период завершён
					{/if}
				</p>
			</div>
		</div>
	</div>

	<!-- На мобильном отдельная плашка дневного ориентира (как на референсе) -->
	<div class="apple-glass flex items-center justify-between rounded-xl px-4 py-3 md:hidden">
		<span class="text-sm font-medium text-muted-foreground">
			{daysLeft > 0 ? 'Можно тратить в день' : 'Период завершён'}
		</span>
		{#if daysLeft > 0}
			<span
				class={[
					'text-base font-bold tabular-nums',
					dailyAllowance > 0 ? 'text-success' : 'text-expense'
				]}
			>
				<AnimatedMoney value={dailyAllowance} />
			</span>
		{/if}
	</div>
</div>
