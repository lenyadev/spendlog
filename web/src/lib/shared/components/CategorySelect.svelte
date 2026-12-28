<script lang="ts">
	import type { Schemas } from '#lib/api/client.js';
	import { groupLabels } from '#lib/shared/utils/category-icons.js';
	import GroupDot from './GroupDot.svelte';
	import * as Select from '#lib/shared/ui/select/index.js';

	interface Props {
		categories: Schemas['CategoryRead'][];
		value: string;
		placeholder?: string;
		allowAll?: boolean;
		allLabel?: string;
		class?: string;
	}

	let {
		categories,
		value = $bindable(),
		placeholder = 'Выберите категорию',
		allowAll = false,
		allLabel = 'Все категории',
		class: className = ''
	}: Props = $props();

	const selected = $derived(categories.find((c) => String(c.id) === value));
</script>

<Select.Root
	type="single"
	bind:value={() => (allowAll && !value ? 'all' : value), (v) => (value = v === 'all' ? '' : v)}
>
	<Select.Trigger
		aria-label="Категория"
		class={['h-10 w-full rounded-xl bg-background px-3 text-[15px] font-medium', className]}
	>
		{#if selected}
			<span class="flex min-w-0 items-center gap-2.5">
				<GroupDot group={selected.group} />
				<span class="truncate text-foreground">{selected.name}</span>
			</span>
		{:else if allowAll && !value}
			<span class="text-foreground">{allLabel}</span>
		{:else}
			<span class="text-muted-foreground">{placeholder}</span>
		{/if}
	</Select.Trigger>

	<Select.Content class="max-h-64 min-w-52">
		{#if allowAll}
			<Select.Item value="all" label={allLabel} />
		{/if}
		{#each categories as c (c.id)}
			<Select.Item value={String(c.id)} label={c.name}>
				<div class="flex w-full items-center justify-between gap-4">
					<span class="flex items-center gap-2.5">
						<GroupDot group={c.group} />
						<span>{c.name}</span>
					</span>
					{#if c.group}
						<span class="text-sm font-normal text-muted-foreground">
							{groupLabels[c.group].title}
						</span>
					{/if}
				</div>
			</Select.Item>
		{/each}
	</Select.Content>
</Select.Root>
