<script lang="ts">
	import { Search, SlidersHorizontal, X, Check, ChevronDown } from '@lucide/svelte';
	import { categoryGroups, groupLabels } from '#lib/shared/utils/category-icons.js';
	import CategorySelect from '#lib/shared/components/CategorySelect.svelte';
	import GroupDot from '#lib/shared/components/GroupDot.svelte';
	import { Input } from '#lib/shared/ui/input/index.js';
	import * as Select from '#lib/shared/ui/select/index.js';
	import * as Popover from '#lib/shared/ui/popover/index.js';
	import type { TransactionsState } from '../transactions.svelte.js';
	import { slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';

	interface Props {
		tx: TransactionsState;
	}

	let { tx }: Props = $props();
	let filtersOpen = $state(false);
	let tagsMenuOpen = $state(false);

	const types: Record<string, string> = {
		all: 'Все типы',
		expense: 'Расходы',
		income: 'Доходы'
	};

	const tagsLabel = $derived.by(() => {
		if (tx.tagIds.length === 0) return 'Все теги';
		if (tx.tagIds.length === 1) return `#${tx.tagName(tx.tagIds[0])}`;
		return `Выбрано: ${tx.tagIds.length}`;
	});
</script>

<div class="flex flex-col gap-3.5">
	<div class="flex items-center gap-3">
		<div class="relative flex-1">
			<Search
				class="pointer-events-none absolute top-1/2 left-4 size-4.5 -translate-y-1/2 text-muted-foreground"
			/>
			<Input
				type="search"
				placeholder="Поиск по описанию..."
				bind:value={tx.search}
				class="apple-glass h-12 rounded-xl pl-11 text-base focus-visible:ring-primary/40"
			/>
		</div>

		<button
			type="button"
			onclick={() => (filtersOpen = !filtersOpen)}
			class={[
				'apple-glass inline-flex h-12 items-center gap-2.5 rounded-xl px-5 text-[15px] font-semibold transition-all hover:bg-foreground/5',
				(filtersOpen || tx.activeFiltersCount > 0) && 'text-foreground ring-1 ring-primary/45'
			]}
		>
			<SlidersHorizontal class="size-4.5" />
			<span class="hidden sm:inline">Фильтры</span>
			{#if tx.activeFiltersCount > 0}
				<span
					class="flex size-5.5 items-center justify-center rounded-full bg-primary text-xs font-bold text-primary-foreground"
				>
					{tx.activeFiltersCount}
				</span>
			{/if}
		</button>
	</div>

	{#if filtersOpen}
		<div transition:slide={{ duration: 200, easing: cubicOut }}>
			<div class="apple-glass grid grid-cols-1 gap-4 rounded-2xl p-5 sm:grid-cols-2 lg:grid-cols-4">
				<div class="flex flex-col gap-2">
					<span class="text-sm font-medium text-muted-foreground">Тип операции</span>
					<Select.Root
						type="single"
						bind:value={() => tx.type || 'all', (v) => (tx.type = v === 'all' ? '' : v)}
					>
						<Select.Trigger
							class="h-10 w-full rounded-xl bg-background/50 px-3 text-[15px] font-medium"
						>
							{types[tx.type || 'all']}
						</Select.Trigger>
						<Select.Content>
							{#each Object.entries(types) as [value, label] (value)}
								<Select.Item {value} {label} />
							{/each}
						</Select.Content>
					</Select.Root>
				</div>

				<div class="flex flex-col gap-2">
					<span class="text-sm font-medium text-muted-foreground">Группа бюджета</span>
					<Select.Root
						type="single"
						bind:value={
							() => tx.group || 'all', (v) => (tx.group = v === 'all' ? '' : (v as typeof tx.group))
						}
					>
						<Select.Trigger
							class="h-10 w-full rounded-xl bg-background/50 px-3 text-[15px] font-medium"
						>
							{#if tx.group}
								<span class="flex items-center gap-2.5">
									<GroupDot group={tx.group} />
									<span>{groupLabels[tx.group].title}</span>
								</span>
							{:else}
								<span>Все группы</span>
							{/if}
						</Select.Trigger>
						<Select.Content>
							<Select.Item value="all" label="Все группы" />
							{#each categoryGroups as g (g.value)}
								<Select.Item value={g.value} label={g.title}>
									<span class="flex items-center gap-2.5">
										<GroupDot group={g.value} />
										<span>{g.title}</span>
									</span>
								</Select.Item>
							{/each}
						</Select.Content>
					</Select.Root>
				</div>

				<div class="flex flex-col gap-2">
					<span class="text-sm font-medium text-muted-foreground">Категория</span>
					<CategorySelect
						categories={tx.categories}
						bind:value={tx.categoryId}
						allowAll
						allLabel="Все категории"
					/>
				</div>

				<!-- Мультивыбор тегов -->
				<div class="flex flex-col gap-2">
					<span class="text-sm font-medium text-muted-foreground">Теги</span>
					<Popover.Root bind:open={tagsMenuOpen}>
						<Popover.Trigger
							type="button"
							class="flex h-10 w-full items-center justify-between rounded-xl border border-input bg-background px-3 text-[15px] font-medium text-foreground shadow-xs transition-colors outline-none hover:bg-muted/50 focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 dark:bg-input/30 dark:hover:bg-input/50"
						>
							<span class="truncate">{tagsLabel}</span>
							<ChevronDown
								class={[
									'size-4 shrink-0 text-muted-foreground opacity-60 transition-transform duration-150',
									tagsMenuOpen && 'rotate-180'
								]}
							/>
						</Popover.Trigger>

						<Popover.Content
							align="start"
							sideOffset={6}
							class="apple-glass-popover w-60 rounded-xl p-1.5"
						>
							{#if tx.tags.length > 0}
								<div class="flex max-h-60 flex-col gap-0.5 overflow-y-auto">
									{#each tx.tags as tag (tag.id)}
										{@const selected = tx.tagIds.includes(tag.id)}
										<button
											type="button"
											onclick={() => tx.toggleTag(tag.id)}
											class={[
												'flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm font-medium transition-colors',
												selected
													? 'bg-primary/15 text-success'
													: 'text-foreground hover:bg-foreground/8'
											]}
										>
											<span class="truncate">#{tag.name}</span>
											{#if selected}
												<Check class="size-4 shrink-0 text-success" />
											{/if}
										</button>
									{/each}
								</div>
							{:else}
								<p class="px-3 py-2 text-sm text-muted-foreground">Тегов пока нет</p>
							{/if}
						</Popover.Content>
					</Popover.Root>
				</div>
			</div>
		</div>
	{/if}

	{#if tx.activeFiltersCount > 0}
		<div class="flex flex-wrap items-center gap-2.5">
			{#if tx.type}
				<button
					type="button"
					onclick={() => (tx.type = '')}
					class="apple-glass inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-foreground/5"
				>
					<span>Тип: {types[tx.type]}</span>
					<X class="size-4 text-muted-foreground" />
				</button>
			{/if}

			{#if tx.group}
				<button
					type="button"
					onclick={() => (tx.group = '')}
					class="apple-glass inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-foreground/5"
				>
					<span>Группа: {groupLabels[tx.group].title}</span>
					<X class="size-4 text-muted-foreground" />
				</button>
			{/if}

			{#if tx.categoryId}
				<button
					type="button"
					onclick={() => (tx.categoryId = '')}
					class="apple-glass inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-foreground/5"
				>
					<span>Категория: {tx.categoryName(Number(tx.categoryId))}</span>
					<X class="size-4 text-muted-foreground" />
				</button>
			{/if}

			{#each tx.tagIds as id (id)}
				<button
					type="button"
					onclick={() => tx.toggleTag(id)}
					class="apple-glass inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-foreground/5"
				>
					<span>#{tx.tagName(id)}</span>
					<X class="size-4 text-muted-foreground" />
				</button>
			{/each}

			<button
				type="button"
				onclick={tx.resetFilters}
				class="px-2.5 py-1.5 text-sm font-medium text-muted-foreground transition-colors hover:text-foreground"
			>
				Сбросить все
			</button>
		</div>
	{/if}
</div>
