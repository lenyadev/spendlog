<script lang="ts">
	import Alert from '#components/Alert.svelte';
	import * as Card from '#lib/components/ui/card/index.js';
	import * as Table from '#lib/components/ui/table/index.js';
	import * as Select from '#lib/components/ui/select/index.js';
	import { getCategoriesReport, type CategoryReport } from '#lib/api/reports.js';
	import type { TransactionType } from '#lib/api/transactions.js';
	import { formatMoney, formatShare, toCents } from '#lib/money.js';
	import { monthStartDate, todayDate } from '#lib/dates.js';
	import { ChartColumn } from '@lucide/svelte';
	import EmptyState from '#components/EmptyState.svelte';
	import ListSkeleton from '#components/ListSkeleton.svelte';
	import PeriodPresets from '#components/PeriodPresets.svelte';
	import PageHeader from '#components/PageHeader.svelte';
	import DatePicker from '#components/DatePicker.svelte';

	let dateFrom = $state(monthStartDate());
	let dateTo = $state(todayDate());
	let type = $state<TransactionType>('expense');

	let report = $state<CategoryReport | null>(null);
	let loading = $state(true);
	let error = $state('');

	const typeLabels: Record<TransactionType, string> = {
		expense: 'Расходы',
		income: 'Доходы'
	};

	const invalidPeriod = $derived(!dateFrom || !dateTo || dateFrom > dateTo);

	const rows = $derived(
		report
			? [...report.items].sort((a, b) => {
					const x = toCents(a.total);
					const y = toCents(b.total);
					return x < y ? 1 : x > y ? -1 : 0;
				})
			: []
	);

	let lastRequest = 0;

	async function load(from: string, to: string, kind: TransactionType) {
		const id = ++lastRequest;
		loading = true;
		error = '';
		try {
			const result = await getCategoriesReport({
				date_from: from,
				date_to: to,
				type: kind
			});
			if (id !== lastRequest) return;
			report = result;
		} catch {
			if (id !== lastRequest) return;
			error = 'Не удалось загрузить отчёт';
		} finally {
			if (id === lastRequest) loading = false;
		}
	}

	$effect(() => {
		if (invalidPeriod) return;
		void load(dateFrom, dateTo, type);
	});
</script>

<svelte:head>
	<title>Аналитика · Spendlog</title>
</svelte:head>

<div class="grid gap-4 md:gap-6">
	<PageHeader title="Аналитика" subtitle="Куда уходят деньги за выбранный период" />

	<Card.Root>
		<Card.Content class="grid gap-4">
			<!-- Селект типа на всю ширину на мобилке, даты рядом -->
			<div class="grid grid-cols-2 gap-2 sm:grid-cols-3">
				<Select.Root type="single" bind:value={type}>
					<Select.Trigger aria-label="Тип операций" class="col-span-2 w-full sm:col-span-1">
						{typeLabels[type]}
					</Select.Trigger>
					<Select.Content>
						<Select.Item value="expense" label="Расходы">Расходы</Select.Item>
						<Select.Item value="income" label="Доходы">Доходы</Select.Item>
					</Select.Content>
				</Select.Root>
				<DatePicker ariaLabel="С даты" bind:value={dateFrom} />
				<DatePicker ariaLabel="По дату" bind:value={dateTo} />
			</div>

			<PeriodPresets
				from={dateFrom}
				to={dateTo}
				onselect={(range) => {
					dateFrom = range.from;
					dateTo = range.to;
				}}
			/>

			{#if invalidPeriod}
				<Alert
					message="Проверьте период: дата начала должна быть не позже даты конца"
					kind="warning"
				/>
			{:else}
				<Alert message={error} />

				{#if loading}
					<ListSkeleton rows={5} />
				{:else if report && rows.length === 0}
					<EmptyState
						icon={ChartColumn}
						title="За выбранный период операций нет"
						description="Измените даты или тип операций"
					/>
				{:else if report}
					<!-- Мобильный вид: компактный список с полосой прогресса на всю ширину -->
					<div class="md:hidden">
						<div class="divide-border divide-y">
							{#each rows as row (row.category_id)}
								{@const share = formatShare(row.total, report.total)}
								<div class="grid gap-1.5 py-3">
									<div class="flex items-baseline justify-between gap-2">
										<span class="min-w-0 flex-1 truncate text-sm font-medium">
											{row.category_name}
										</span>
										<div class="flex shrink-0 items-baseline gap-2 tabular-nums">
											<span class="text-muted-foreground text-xs">
												{share.replace('.', ',')}%
											</span>
											<span class="text-sm font-semibold">
												{formatMoney(row.total)}
											</span>
										</div>
									</div>

									<div class="bg-muted h-1.5 w-full overflow-hidden rounded-full">
										<div
											class="bg-primary h-full rounded-full transition-all"
											style="width: {Number(share)}%"
										></div>
									</div>
								</div>
							{/each}
						</div>

						<div class="mt-1 flex items-center justify-between border-t pt-3">
							<span class="text-sm font-semibold">Итого</span>
							<span class="text-base font-semibold tabular-nums">
								{formatMoney(report.total)}
							</span>
						</div>
					</div>

					<!-- Десктопная таблица -->
					<div class="hidden md:block">
						<Table.Root>
							<Table.Header>
								<Table.Row>
									<Table.Head>Категория</Table.Head>
									<Table.Head>Доля</Table.Head>
									<Table.Head class="text-right">Сумма</Table.Head>
								</Table.Row>
							</Table.Header>
							<Table.Body>
								{#each rows as row (row.category_id)}
									{@const share = formatShare(row.total, report.total)}
									<Table.Row>
										<Table.Cell class="font-medium">{row.category_name}</Table.Cell>
										<Table.Cell>
											<div class="flex items-center gap-2">
												<div class="bg-muted h-1.5 w-24 overflow-hidden rounded-full">
													<div
														class="bg-primary h-full rounded-full"
														style="width: {Number(share)}%"
													></div>
												</div>
												<span class="text-muted-foreground text-sm tabular-nums">
													{share.replace('.', ',')}%
												</span>
											</div>
										</Table.Cell>
										<Table.Cell class="text-right font-semibold whitespace-nowrap tabular-nums">
											{formatMoney(row.total)}
										</Table.Cell>
									</Table.Row>
								{/each}
							</Table.Body>
							<Table.Footer>
								<Table.Row>
									<Table.Cell class="font-semibold">Итого</Table.Cell>
									<Table.Cell></Table.Cell>
									<Table.Cell class="text-right font-semibold tabular-nums">
										{formatMoney(report.total)}
									</Table.Cell>
								</Table.Row>
							</Table.Footer>
						</Table.Root>
					</div>
				{/if}
			{/if}
		</Card.Content>
	</Card.Root>
</div>
