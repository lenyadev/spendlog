<script lang="ts">
	import * as Select from '#lib/components/ui/select/index.js';
	import GroupDot from './GroupDot.svelte';
	import type { CategoryGroup } from '#lib/api/categories.js';
	import { CATEGORY_GROUP_OPTIONS } from '#lib/constants/categoryGroups.js';

	let {
		value = $bindable<CategoryGroup | ''>(''),
		triggerClass = 'w-full',
		ariaLabel = 'Группа категории'
	}: {
		value?: CategoryGroup | '';
		triggerClass?: string;
		ariaLabel?: string;
	} = $props();

	const selected = $derived(
		CATEGORY_GROUP_OPTIONS.find((o) => o.value === value) ?? CATEGORY_GROUP_OPTIONS[0]
	);
</script>

<Select.Root type="single" bind:value>
	<Select.Trigger class={triggerClass} aria-label={ariaLabel}>
		<span class="flex items-center gap-2 truncate">
			<GroupDot group={selected.value || null} />
			<span class="truncate">{selected.label}</span>
		</span>
	</Select.Trigger>
	<Select.Content>
		{#each CATEGORY_GROUP_OPTIONS as option (option.value)}
			<Select.Item value={option.value} label={option.label}>
				<span class="flex items-center gap-2">
					<GroupDot group={option.value || null} />
					<span>{option.label}</span>
				</span>
			</Select.Item>
		{/each}
	</Select.Content>
</Select.Root>
