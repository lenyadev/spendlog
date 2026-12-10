<script lang="ts">
	import { SlidersHorizontal, X } from '@lucide/svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import * as Select from '#lib/components/ui/select/index.js';
	import PeriodPresets from '#components/PeriodPresets.svelte';
	import type { Category } from '#lib/api/categories.js';
	import DatePicker from './DatePicker.svelte';
	import { slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import { MediaQuery } from 'svelte/reactivity';

	let {
		typeFilter,
		categoryFilter,
		dateFrom,
		dateTo,
		categories,
		hasFilters,
		onchange,
		onreset
	}: {
		typeFilter: string;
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
		[typeFilter, categoryFilter, dateFrom || dateTo].filter(Boolean).length
	);

	const typeLabels: Record<string, string> = {
		expense: 'Расходы',
		income: 'Доходы'
	};

	const selectedTypeLabel = $derived(typeLabels[typeFilter] ?? 'Все типы');
	const selectedCategoryLabel = $derived(
		categories.find((c) => String(c.id) === categoryFilter)?.name ?? 'Все категории'
	);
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
		<div class="grid grid-cols-2 gap-2 sm:grid-cols-4">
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

			<Select.Root
				type="single"
				value={categoryFilter || ALL_VALUE}
				onValueChange={(v) => onchange({ category_id: v === ALL_VALUE ? '' : v })}
			>
				<Select.Trigger aria-label="Категория" class="w-full">
					{selectedCategoryLabel}
				</Select.Trigger>
				<Select.Content>
					<Select.Item value={ALL_VALUE} label="Все категории">Все категории</Select.Item>
					{#each categories as c (c.id)}
						<Select.Item value={String(c.id)} label={c.name}>{c.name}</Select.Item>
					{/each}
				</Select.Content>
			</Select.Root>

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
