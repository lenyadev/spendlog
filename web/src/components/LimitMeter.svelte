<script lang="ts">
	import Alert from './Alert.svelte';
	import { formatMoney, toCents } from '#lib/money.js';
	import { monthEndDate, monthStartDate, todayDate } from '#lib/dates.js';
	import {
		calcMonthShare,
		dailyAllowance,
		formatWholeRubles,
		paceStatus,
		type PaceKind
	} from '#lib/pace.js';

	export type MeterUsage = {
		limit: string | null;
		carryover?: string;
		effective_limit?: string;
		spent: string;
		remaining: string | null;
		percent_used: string | null;
	};

	type Props = { usage: MeterUsage };
	let { usage }: Props = $props();

	const hasLimit = $derived(usage.limit !== null);
	const displayLimit = $derived(usage.effective_limit ?? usage.limit);
	const hasCarryover = $derived(!!usage.carryover && toCents(usage.carryover) > 0n);

	const percent = $derived(usage.percent_used ? Number(usage.percent_used) : 0);
	const barWidth = $derived(Math.min(100, Math.max(0, percent)));
	const overspent = $derived(!!usage.remaining?.startsWith('-'));
	const status = $derived<'ok' | 'warn' | 'over'>(
		overspent ? 'over' : percent >= 80 ? 'warn' : 'ok'
	);

	const today = $derived(todayDate());
	const monthStart = $derived(monthStartDate());
	const monthEnd = $derived(monthEndDate());

	const allowance = $derived(dailyAllowance(usage.remaining, today, monthEnd));
	const elapsedShare = $derived(calcMonthShare(monthStart, today, monthEnd));
	const pace = $derived(paceStatus(percent / 100, elapsedShare));
	const elapsedPercent = $derived(Math.min(100, Math.max(0, elapsedShare * 100)));

	const paceBadgeClass: Record<PaceKind, string> = {
		'on-track': 'bg-primary/10 text-primary',
		ahead: 'bg-warning/15 text-warning',
		'far-ahead': 'bg-destructive/10 text-destructive'
	};

	const barColor = {
		ok: 'bg-primary',
		warn: 'bg-warning',
		over: 'bg-destructive'
	};
	const remainingColor = {
		ok: '',
		warn: 'text-warning',
		over: 'text-destructive'
	};

	const message = $derived.by(() => {
		if (!hasLimit || usage.remaining === null || status === 'ok') return '';
		if (status === 'over') {
			return `Лимит превышен на ${formatMoney(usage.remaining.slice(1))}`;
		}
		return `Лимит почти исчерпан, осталось ${formatMoney(usage.remaining)}`;
	});
	const messageKind = $derived(status === 'over' ? 'error' : 'warning');
</script>

<div class="grid gap-6">
	{#if hasLimit}
		<div class="grid grid-cols-3 items-end gap-x-4 sm:gap-x-6">
			<div class="min-w-0">
				<p class="text-xs text-muted-foreground sm:text-sm">Потрачено</p>
				<p class="truncate text-lg font-semibold tabular-nums sm:text-2xl">
					{formatMoney(usage.spent)}
				</p>
			</div>
			<div class="min-w-0">
				<p class="text-xs text-muted-foreground sm:text-sm">Остаток</p>
				<p class="truncate text-lg font-semibold tabular-nums sm:text-2xl {remainingColor[status]}">
					{usage.remaining === null ? '—' : formatMoney(usage.remaining)}
				</p>
			</div>
			<div class="min-w-0 text-right">
				<p class="text-xs text-muted-foreground sm:text-sm">Лимит</p>
				<p class="truncate text-lg font-semibold tabular-nums sm:text-2xl">
					{displayLimit === null ? '—' : formatMoney(displayLimit)}
				</p>
				{#if hasCarryover && usage.carryover}
					<p class="truncate text-xs text-success tabular-nums">
						+{formatMoney(usage.carryover)} перенос
					</p>
				{/if}
			</div>
		</div>

		<div class="grid gap-2">
			<div
				class="relative h-2.5 w-full rounded-full bg-muted"
				role="progressbar"
				aria-valuemin="0"
				aria-valuemax="100"
				aria-valuenow={Math.round(barWidth)}
				aria-label="Использовано от лимита"
			>
				<div
					class="bar-grow h-full rounded-full transition-all {barColor[status]}"
					style="width: {barWidth}%"
				></div>
				<div
					class="absolute top-1/2 h-4 w-0.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-foreground/60"
					style="left: {elapsedPercent}%"
					title="Позиция на сегодня"
				></div>
			</div>

			<div class="flex items-center justify-between gap-2 text-sm">
				<span class="font-medium tabular-nums">
					{usage.percent_used?.replace('.', ',')}%
				</span>
				<span
					class="inline-flex items-center rounded-md px-2 py-0.5 text-xs font-medium {paceBadgeClass[
						pace.kind
					]}"
				>
					{pace.label}
				</span>
			</div>
		</div>

		{#if allowance !== null}
			<div class="rounded-lg border bg-muted/35 px-3.5 py-2.5 text-sm">
				{#if overspent || allowance === '0.00'}
					<span class="text-muted-foreground">Свободный остаток на день исчерпан.</span>
				{:else}
					<span class="text-muted-foreground">Можно тратить около </span>
					<span class="font-semibold tabular-nums">{formatWholeRubles(allowance)}</span>
					<span class="text-muted-foreground"> в день</span>
				{/if}
			</div>
		{/if}

		<Alert {message} kind={messageKind} />
	{:else}
		<p class="text-muted-foreground">На этот месяц лимит не задан.</p>
	{/if}
</div>
