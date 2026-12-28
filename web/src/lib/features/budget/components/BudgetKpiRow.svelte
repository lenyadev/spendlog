<script lang="ts">
	import { Wallet, ArrowDown, CircleDot, Pencil } from '@lucide/svelte';
	import AnimatedMoney from '#lib/shared/components/AnimatedMoney.svelte';

	interface Props {
		totalLimit: number | null;
		totalSpent: number;
		totalRemaining: number | null;
		hasOverall: boolean;
		oneditoverall: () => void;
	}

	let { totalLimit, totalSpent, totalRemaining, hasOverall, oneditoverall }: Props = $props();
</script>

<div class="grid grid-cols-3 gap-2 sm:gap-3.5 md:gap-5">
	<!-- Лимит месяца -->
	<div
		class="apple-glass apple-glass-interactive group relative rounded-xl p-3 md:rounded-2xl md:p-6"
	>
		<div class="flex items-center justify-between gap-1">
			<div class="flex min-w-0 items-center gap-1.5 md:gap-3">
				<div
					class="flex size-6 shrink-0 items-center justify-center rounded-full bg-primary/15 text-success md:size-10"
				>
					<Wallet class="size-3.5 md:size-5" />
				</div>
				<span class="truncate text-xs font-medium text-muted-foreground md:text-[15px]">
					Лимит месяца
				</span>
			</div>

			{#if hasOverall}
				<button
					type="button"
					aria-label="Изменить общий лимит"
					onclick={oneditoverall}
					class="rounded-lg p-1 text-muted-foreground transition-opacity hover:bg-foreground/8 hover:text-foreground md:opacity-0 md:group-hover:opacity-100"
				>
					<Pencil class="size-3.5 md:size-4" />
				</button>
			{/if}
		</div>

		<p
			class="mt-2.5 truncate text-[15px] font-bold tracking-tight text-foreground tabular-nums sm:text-xl md:mt-4 md:text-3xl"
		>
			{#if totalLimit !== null}
				<AnimatedMoney value={totalLimit} />
			{:else}
				Не задан
			{/if}
		</p>
	</div>

	<!-- Потрачено -->
	<div class="apple-glass apple-glass-interactive rounded-xl p-3 md:rounded-2xl md:p-6">
		<div class="flex items-center gap-1.5 md:gap-3">
			<div
				class="flex size-6 shrink-0 items-center justify-center rounded-full bg-destructive/15 text-expense md:size-10"
			>
				<ArrowDown class="size-3.5 md:size-5" />
			</div>
			<span class="truncate text-xs font-medium text-muted-foreground md:text-[15px]">
				Потрачено
			</span>
		</div>

		<p
			class="mt-2.5 truncate text-[15px] font-bold tracking-tight text-expense tabular-nums sm:text-xl md:mt-4 md:text-3xl"
		>
			<AnimatedMoney value={totalSpent} />
		</p>
	</div>

	<!-- Осталось -->
	<div class="apple-glass apple-glass-interactive rounded-xl p-3 md:rounded-2xl md:p-6">
		<div class="flex items-center gap-1.5 md:gap-3">
			<div
				class="flex size-6 shrink-0 items-center justify-center rounded-full bg-primary/15 text-success md:size-10"
			>
				<CircleDot class="size-3.5 md:size-5" />
			</div>
			<span class="truncate text-xs font-medium text-muted-foreground md:text-[15px]">
				Осталось
			</span>
		</div>

		<p
			class={[
				'mt-2.5 truncate text-[15px] font-bold tracking-tight tabular-nums sm:text-xl md:mt-4 md:text-3xl',
				totalRemaining !== null && totalRemaining < 0 ? 'text-expense' : 'text-foreground'
			]}
		>
			{#if totalRemaining !== null}
				<AnimatedMoney value={totalRemaining} />
			{:else}
				—
			{/if}
		</p>
	</div>
</div>
