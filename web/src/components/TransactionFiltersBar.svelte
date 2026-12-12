<script lang="ts">
	import { SlidersHorizontal, X } from '@lucide/svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import * as Select from '#lib/components/ui/select/index.js';
	import PeriodPresets from '#components/PeriodPresets.svelte';
	import CategorySelect from '#components/CategorySelect.svelte';
	import GroupDot from '#components/GroupDot.svelte';
	import DatePicker from './DatePicker.svelte';
	import type { Category } from '#lib/api/categories.js';
	import { CATEGORY_GROUPS } from '#lib/constants/categoryGroups.js';
	import { slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import { MediaQuery } from 'svelte/reactivity';

	let {
		typeFilter,
		groupFilter,
		categoryFilter,
		dateFrom,
		dateTo,
		categories,
		hasFilters,
		onchange,
		onreset
	}: {
		typeFilter: string;
		groupFilter: string;
		categoryFilter: string;
		dateFrom: string;
		dateTo: string;
		categories: Category[];
		hasFilters: boolean;
		onchange: (changes: Record<string, string>) => void;
		onreset: () => void;
	} = $props();

	const ALL_VALUE = '__all__';

	let mobileOpen = $state(false);
	const isDesktop = new MediaQuery('(min-width: 768px)', true);

	const activeCount = $derived(
		[typeFilter, groupFilter, categoryFilter, dateFrom || dateTo].filter(Boolean).length
	);

	const typeLabels: Record<string, string> = {
		expense: 'Расходы',
		income: 'Доходы'
	};

	const filteredCategories = $derived(
		groupFilter ? categories.filter((c) => c.group === groupFilter) : categories
	);

	const selectedTypeLabel = $derived(typeLabels[typeFilter] ?? 'Все типы');
	const selectedGroup = $derived(CATEGORY_GROUPS.find((g) => g.value === groupFilter));

	function handleGroupChange(value: string) {
		const nextGroup = value === ALL_VALUE ? '' : value;
		const currentCat = categories.find((c) => String(c.id) === categoryFilter);
		const keepCategory = !nextGroup || currentCat?.group === nextGroup;
		onchange({
			group: nextGroup,
			...(keepCategory ? {} : { category_id: '' })
		});
	}
</script>

<!-- Мобильная панель управления фильтрами -->
<div class="flex items-center justify-between gap-2 md:hidden">
	<Button
		variant={hasFilters ? 'secondary' : 'outline'}
		size="sm"
		class="gap-2"
		aria-expanded={mobileOpen}
		onclick={() => (mobileOpen = !mobileOpen)}
	>
		<SlidersHorizontal class="size-4" />
		Фильтры
		{#if activeCount > 0}
			<span
				class="bg-primary text-primary-foreground inline-flex size-5 items-center justify-center rounded-full text-xs font-semibold"
			>
				{activeCount}
			</span>
		{/if}
	</Button>

	{#if hasFilters}
		<Button variant="ghost" size="sm" class="text-muted-foreground gap-1" onclick={onreset}>
			<X class="size-3.5" />
			Сбросить
		</Button>
	{/if}
</div>

{#if mobileOpen || isDesktop.current}
	<div transition:slide={{ duration: 220, easing: cubicOut }} class="grid gap-3">
		<div class="grid grid-cols-2 gap-2 sm:grid-cols-5">
			<Select.Root
				type="single"
				value={typeFilter || ALL_VALUE}
				onValueChange={(v) => onchange({ type: v === ALL_VALUE ? '' : v })}
			>
				<Select.Trigger aria-label="Тип операции" class="w-full">
					{selectedTypeLabel}
				</Select.Trigger>
				<Select.Content>
					<Select.Item value={ALL_VALUE} label="Все типы">Все типы</Select.Item>
					<Select.Item value="expense" label="Расходы">Расходы</Select.Item>
					<Select.Item value="income" label="Доходы">Доходы</Select.Item>
				</Select.Content>
			</Select.Root>

			<Select.Root type="single" value={groupFilter || ALL_VALUE} onValueChange={handleGroupChange}>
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

			<CategorySelect
				categories={filteredCategories}
				value={categoryFilter}
				allLabel="Все категории"
				onchange={(v) => onchange({ category_id: v })}
			/>

			<DatePicker
				ariaLabel="С даты"
				value={dateFrom}
				onchange={(v) => onchange({ date_from: v })}
			/>
			<DatePicker ariaLabel="По дату" value={dateTo} onchange={(v) => onchange({ date_to: v })} />
		</div>

		<div class="flex flex-wrap items-center justify-between gap-2">
			<PeriodPresets
				from={dateFrom}
				to={dateTo}
				onselect={(range) => onchange({ date_from: range.from, date_to: range.to })}
			/>

			{#if hasFilters}
				<Button variant="ghost" size="sm" class="hidden md:inline-flex" onclick={onreset}>
					Сбросить фильтры
				</Button>
			{/if}
		</div>
	</div>
{/if}
