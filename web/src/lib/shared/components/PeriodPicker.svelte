<script lang="ts">
	import { Calendar } from '@lucide/svelte';
	import * as Select from '#lib/shared/ui/select/index.js';

	interface Props {
		value: Date;
		prefix?: string;
		monthsBack?: number;
		monthsForward?: number;
	}

	let { value = $bindable(), prefix = '', monthsBack = 24, monthsForward = 2 }: Props = $props();

	function formatMonth(date: Date): string {
		const raw = date.toLocaleDateString('ru-RU', { month: 'long', year: 'numeric' });
		return raw.charAt(0).toUpperCase() + raw.slice(1).replace(/\s*г\.?$/, '');
	}

	const options = $derived.by(() => {
		const now = new Date();
		const baseYear = now.getFullYear();
		const baseMonth = now.getMonth();
		const list: { key: string; date: Date; label: string }[] = [];

		for (let offset = monthsForward; offset >= -monthsBack; offset--) {
			const d = new Date(baseYear, baseMonth + offset, 1);
			list.push({
				key: `${d.getFullYear()}-${d.getMonth()}`,
				date: d,
				label: formatMonth(d)
			});
		}
		return list;
	});

	const selectedKey = $derived(`${value.getFullYear()}-${value.getMonth()}`);
	const currentTitle = $derived(formatMonth(value));

	function handleSelect(key: string) {
		const found = options.find((opt) => opt.key === key);
		if (found) {
			value = new Date(found.date.getFullYear(), found.date.getMonth(), 1);
		}
	}
</script>

<Select.Root type="single" bind:value={() => selectedKey, handleSelect}>
	<Select.Trigger
		aria-label={prefix || 'Выбор периода'}
		class="h-11 gap-2.5 rounded-xl border-border bg-card px-4 text-[15px] font-semibold text-foreground hover:bg-muted/40"
	>
		<Calendar class="size-4.5 shrink-0 text-muted-foreground" />
		<span>
			{#if prefix}
				<span class="font-medium text-muted-foreground">{prefix}: </span>
			{/if}
			{currentTitle}
		</span>
	</Select.Trigger>
	<Select.Content class="max-h-72 rounded-xl">
		{#each options as opt (opt.key)}
			<Select.Item value={opt.key} label={opt.label} />
		{/each}
	</Select.Content>
</Select.Root>
