<script lang="ts">
	import * as Select from '#lib/components/ui/select/index.js';
	import GroupDot from './GroupDot.svelte';
	import type { Category } from '#lib/api/categories.js';

	let {
		categories,
		value = $bindable(''),
		id,
		placeholder = 'Выберите...',
		allLabel,
		triggerClass = 'w-full',
		ariaLabel = 'Категория',
		ariaInvalid = false,
		ariaDescribedby,
		onchange
	}: {
		categories: Category[];
		value?: string;
		id?: string;
		placeholder?: string;
		allLabel?: string;
		triggerClass?: string;
		ariaLabel?: string;
		ariaInvalid?: boolean;
		ariaDescribedby?: string;
		onchange?: (value: string) => void;
	} = $props();

	const ALL_VALUE = '__all__';

	const selected = $derived(categories.find((c) => String(c.id) === value));
	const displayLabel = $derived(selected?.name ?? (allLabel || placeholder));
</script>

<Select.Root
	type="single"
	value={value || (allLabel ? ALL_VALUE : '')}
	onValueChange={(v) => {
		const next = allLabel && v === ALL_VALUE ? '' : v;
		value = next;
		onchange?.(next);
	}}
>
	<Select.Trigger
		{id}
		aria-label={ariaLabel}
		aria-invalid={ariaInvalid}
		aria-describedby={ariaDescribedby}
		class={triggerClass}
	>
		<span class="flex items-center gap-2 truncate">
			<GroupDot group={selected?.group} />
			<span class="truncate">{displayLabel}</span>
		</span>
	</Select.Trigger>
	<Select.Content>
		{#if allLabel}
			<Select.Item value={ALL_VALUE} label={allLabel}>{allLabel}</Select.Item>
		{/if}
		{#each categories as c (c.id)}
			<Select.Item value={String(c.id)} label={c.name}>
				<span class="flex items-center gap-2">
					<GroupDot group={c.group} />
					<span>{c.name}</span>
				</span>
			</Select.Item>
		{/each}
	</Select.Content>
</Select.Root>
