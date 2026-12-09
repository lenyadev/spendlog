<script lang="ts">
	import { SlidersHorizontal, X } from '@lucide/svelte';
	import { Button } from '#lib/components/ui/button/index.js';
	import { Input } from '#lib/components/ui/input/index.js';
	import PeriodPresets from '#components/PeriodPresets.svelte';
	import type { Category } from '#lib/api/categories.js';
	import { selectClass } from '#lib/ui.js';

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

	let mobileOpen = $state(false);

	const activeCount = $derived(
		[typeFilter, categoryFilter, dateFrom || dateTo].filter(Boolean).length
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

<!-- Сами поля фильтров (на мобильных по клику, на десктопе всегда) -->
<div class="{mobileOpen ? 'grid' : 'hidden'} gap-3 md:grid">
	<div class="grid grid-cols-2 gap-2 sm:grid-cols-4">
		<select
			class={selectClass}
			aria-label="Тип операции"
			value={typeFilter}
			onchange={(e) => onchange({ type: e.currentTarget.value })}
		>
			<option value="">Все типы</option>
			<option value="expense">Расходы</option>
			<option value="income">Доходы</option>
		</select>

		<select
			class={selectClass}
			aria-label="Категория"
			value={categoryFilter}
			onchange={(e) => onchange({ category_id: e.currentTarget.value })}
		>
			<option value="">Все категории</option>
			{#each categories as c (c.id)}
				<option value={String(c.id)}>{c.name}</option>
			{/each}
		</select>

		<Input
			type="date"
			aria-label="С даты"
			value={dateFrom}
			onchange={(e) => onchange({ date_from: e.currentTarget.value })}
		/>
		<Input
			type="date"
			aria-label="По дату"
			value={dateTo}
			onchange={(e) => onchange({ date_to: e.currentTarget.value })}
		/>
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
