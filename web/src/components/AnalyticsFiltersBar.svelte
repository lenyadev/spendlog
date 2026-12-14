<script lang="ts">
	import { SlidersHorizontal } from '@lucide/svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import * as Select from '#lib/components/ui/select/index.js';
	import GroupDot from '#components/GroupDot.svelte';
	import DatePicker from '#components/DatePicker.svelte';
	import PeriodPresets from '#components/PeriodPresets.svelte';
	import type { CategoryGroup } from '#lib/api/categories.js';
	import type { TransactionType } from '#lib/api/transactions.js';
	import { CATEGORY_GROUPS } from '#lib/constants/categoryGroups.js';
	import { slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import { MediaQuery } from 'svelte/reactivity';

	let {
		type = $bindable<TransactionType>('expense'),
		groupFilter = $bindable<CategoryGroup | ''>(''),
		dateFrom = $bindable(''),
		dateTo = $bindable('')
	}: {
		type: TransactionType;
		groupFilter: CategoryGroup | '';
		dateFrom: string;
		dateTo: string;
	} = $props();

	const ALL_VALUE = '__all__';

	let mobileOpen = $state(false);
	const isDesktop = new MediaQuery('(min-width: 768px)', true);

	const typeLabels: Record<TransactionType, string> = {
		expense: 'Расходы',
		income: 'Доходы'
	};

	const selectedGroup = $derived(CATEGORY_GROUPS.find((g) => g.value === groupFilter));

	const activeCount = $derived([type !== 'expense', Boolean(groupFilter)].filter(Boolean).length);
</script>

<!-- Мобильная панель управления фильтрами -->
<div class="flex items-center justify-between gap-2 md:hidden">
	<Button
		variant={activeCount > 0 ? 'secondary' : 'outline'}
		size="sm"
		class="gap-2"
		aria-expanded={mobileOpen}
		onclick={() => (mobileOpen = !mobileOpen)}
	>
		<SlidersHorizontal class="size-4" />
		Фильтры
		{#if activeCount > 0}
			<span
				class="inline-flex size-5 items-center justify-center rounded-full bg-primary text-xs font-semibold text-primary-foreground"
			>
				{activeCount}
			</span>
		{/if}
	</Button>

	<span class="truncate text-xs text-muted-foreground tabular-nums">
		{typeLabels[type]}{selectedGroup ? ` · ${selectedGroup.label}` : ''}
	</span>
</div>

{#if mobileOpen || isDesktop.current}
	<div transition:slide={{ duration: 220, easing: cubicOut }} class="grid gap-3">
		<div class="grid grid-cols-2 gap-2 sm:grid-cols-4">
			<Select.Root
				type="single"
				bind:value={type}
				onValueChange={(v) => {
					if (v === 'income') groupFilter = '';
				}}
			>
				<Select.Trigger aria-label="Тип операций" class="w-full">
					{typeLabels[type]}
				</Select.Trigger>
				<Select.Content>
					<Select.Item value="expense" label="Расходы">Расходы</Select.Item>
					<Select.Item value="income" label="Доходы">Доходы</Select.Item>
				</Select.Content>
			</Select.Root>

			<Select.Root
				type="single"
				value={groupFilter || ALL_VALUE}
				onValueChange={(v) => {
					groupFilter = v === ALL_VALUE ? '' : (v as CategoryGroup | '');
				}}
			>
				<Select.Trigger aria-label="Группа" class="w-full">
					<span class="flex items-center gap-2 truncate">
						<GroupDot group={selectedGroup?.value} />
						<span class="truncate">{selectedGroup?.label ?? 'Все группы'}</span>
					</span>
				</Select.Trigger>
				<Select.Content>
					<Select.Item value={ALL_VALUE} label="Все группы">Все группы</Select.Item>
					{#each CATEGORY_GROUPS as g (g.value)}
						<Select.Item value={g.value} label={g.label}>
							<span class="flex items-center gap-2">
								<GroupDot group={g.value} />
								<span>{g.label}</span>
							</span>
						</Select.Item>
					{/each}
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
	</div>
{/if}
